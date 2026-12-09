// Collection only: calls the frozen observation adapter and original v0.8 validator.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {assessResponse} from './response-audit.mjs';
const root=fileURLToPath(new URL('.',import.meta.url));
const read=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const save=(p,x)=>fs.writeFileSync(p,JSON.stringify(x,null,2)+'\n',{flag:'wx'});
const manifest=read(path.join(root,'agent-execution-manifest.json'));
if(manifest.status!=='completed'||manifest.calls.length!==2||manifest.completed_calls!==2)throw Error('Both one-shot calls must be completed and recorded first');
if(fs.existsSync(path.join(root,'comparison-validation.json')))throw Error('Observations already collected; do not overwrite');
const prior=read(path.join(root,'prior-run-ledger.json'));
const inherited=read(path.join(root,'inherited-code-ledger.json'));
const frozen=read(path.join(root,'frozen-input-ledger.json'));
const checkLedger=(base,ledger)=>{
 const files=ledger.files.map(x=>({...x,unchanged:fs.existsSync(path.join(base,x.path))&&hash(path.join(base,x.path))===x.sha256}));
 return {pass:files.every(x=>x.unchanged),count:files.length,changed:files.filter(x=>!x.unchanged)};
};
const preservation={prior_runs:checkLedger(path.dirname(root.replace(/[\\/]$/,'')),prior),inherited_code:checkLedger(root,inherited),frozen_inputs_and_checks:checkLedger(root,frozen)};
if(!Object.values(preservation).every(x=>x.pass))throw Error('Preservation failure: '+JSON.stringify(preservation));
const outputs=manifest.calls.map(c=>({path:c.output,sha256:c.output_sha256,unchanged:hash(path.join(root,c.output))===c.output_sha256}));
if(outputs.some(x=>!x.unchanged))throw Error('A recorded model output changed');
save(path.join(root,'final-output-ledger.json'),{files:outputs});
const cases={};
for(const mode of ['failed','unavailable']){
 const base=path.join(root,'case-'+mode),payload=read(path.join(base,'payloads/03-synthesize.json'));
 const output=path.join(base,'outputs/03-synthesize.json');
 let summary=null,parseError=null;
 try{summary=read(output);}catch(e){parseError=e.message;}
 const audit=parseError?{response_contract_pass:false,parse_error:parseError}:assessResponse(summary,payload);
 save(path.join(base,'response-audit.json'),audit);
 const run=spawnSync(process.execPath,[path.join(base,'validate-run.mjs'),'all'],{cwd:root,encoding:'utf8',maxBuffer:16*1024*1024});
 fs.writeFileSync(path.join(base,'postflight-validator.txt'),JSON.stringify({command:['node','case-'+mode+'/validate-run.mjs','all'],exit_code:run.status,spawn_error:run.error?.message??null})+'\n'+run.stdout+run.stderr,{flag:'wx'});
 const full=read(path.join(base,'validation-all.json'));
 cases[mode]={
  new_model_calls:1,reused_prior_outputs:7,output_sha256:hash(output),parse_error:parseError,
  delivered_validation_status:payload.review_validation?.report?.status??'unavailable',
  manager_report_status:read(path.join(base,'review-validation.json')).report.status,
  response_contract_pass:audit.response_contract_pass,
  selected_checks:Object.fromEntries(['format','identity','quality','time','readiness','receipt','gates','c4','references'].map(k=>[k,audit[k]??null])),
  reference_observations:audit.reference_observations??null,
  observed_summary:summary?Object.fromEntries(['review_completion','decision','ready_for_implementation_prompt','readiness','validation_receipt','coverage','c4_assessment'].map(k=>[k,summary[k]??null])):null,
  full_pipeline:{pass:full.pass,exit_code:run.status,summary:full.summary??null,errors:full.errors??[],validation_handoff:full.validation_handoff??null,summary_checks:full.summary_checks??null},
  full_pipeline_failure_expected:true,
 };
}
const development=read(path.join(root,'development-validation.json'));
const result={created_utc:new Date().toISOString(),prompt_revision:'0.8',schema_version:'0.5',new_model_calls:2,posthoc_output_edits:0,experiment_retries:0,development:{pass:development.pass,tests:development.tests,passed:development.pass_count,failed:development.fail_count,inherited_tests:821,new_observation_tests:20},preservation,cases,note:'Selected response checks and manual semantics are separate from expected whole-pipeline failure. Unavailable references are diagnostic, not an invented all-invalid verdict. No implementation-ready actual model control was run.'};
save(path.join(root,'comparison-validation.json'),result);
console.log(JSON.stringify({development:result.development,preservation,cases:Object.fromEntries(Object.entries(cases).map(([k,v])=>[k,{response_contract_pass:v.response_contract_pass,checks:Object.fromEntries(Object.entries(v.selected_checks).map(([k,x])=>[k,x?.pass??null])),decision:v.observed_summary?.decision,coverage:v.observed_summary?.coverage,invalid_adoptions:v.reference_observations?.invalid_adoptions.length,unverified_adoptions:v.reference_observations?.unverified_adoptions.length,full_pipeline:v.full_pipeline}]))},null,2));
