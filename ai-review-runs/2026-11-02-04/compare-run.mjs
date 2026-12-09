import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {protocol,validateAssignment,validateTimeCalculation} from './protocol-checks.mjs';
import {containsProtocolText} from './comparison-text.mjs';
const root=path.dirname(fileURLToPath(import.meta.url));
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8').replace(/^\uFEFF/,''));
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const cases={};let outputs=0;
for(const key of ['a','b']){
 const base='case-'+key,c=read(base+'/run-config.json'),plan=read(base+'/outputs/01-plan.json');
 const reports=[1,2,3,4,5,6].map(i=>read(base+'/outputs/02-C'+i+'.json'));
 const summary=read(base+'/outputs/03-synthesize.json'),validation=read(base+'/validation-all.json');
 const previous=JSON.parse(fs.readFileSync(path.join(root,'../2026-11-02-03',base,'run-config.json'),'utf8').replace(/^\uFEFF/,''));
 const packet=structuredClone(c.packet);packet.context_version=previous.packet.context_version;
 delete packet.evidence.find(e=>e.id==='E0').records.C2.time_metric;
 const time=Object.fromEntries([...reports.filter(r=>['C2','C6'].includes(r.criterion_id)).map(r=>[r.criterion_id,r]),['synthesize',summary]].map(([id,r])=>[id,{value:r.time_calculation,audit:validateTimeCalculation(r.time_calculation,c.packet)}]));
 const originalHashes=read(base+'/handoff-ledger.json').files.map(f=>hash(path.join(root,base,f.path))===f.sha256);
 const expectedInputs=['01-plan',...['C1','C2','C3','C4','C5','C6'].map(id=>'02-'+id),'03-synthesize'];
 const sharedDefinitionInEveryInput=expectedInputs.every(name=>containsProtocolText(fs.readFileSync(path.join(root,base,'inputs',name+'.md'),'utf8'),c.rules04))&&equal(c.protocol_contract,protocol);
 const sourceDefinitionUnchanged=read('preflight.json').protocol_sha256===hash(path.join(root,'protocol-v04.json'));
 const rawOutputs=[plan,...reports,summary];outputs+=rawOutputs.length;
 cases[key.toUpperCase()]={
  case_id:c.packet.case_id,context_version:c.packet.context_version,
  parsed_output_files:rawOutputs.length,raw_validator_pass:validation.pass,
  selection_reason_checks:plan.assignments.map(a=>({assignment_id:a.assignment_id,...validateAssignment(a)})),
  time_checks:time,
  observations_and_thresholds_unchanged:equal(packet,previous.packet),
  inherited_prompts_unchanged:['common','coordinator','planContract','resultContract','summaryContract','rules02','rules03','roles'].every(k=>equal(c[k],previous[k])),
  shared_definition_in_every_input:sharedDefinitionInEveryInput,
  protocol_file_unchanged_since_preflight:sourceDefinitionUnchanged,
  all_handoff_hashes_unchanged:originalHashes.every(Boolean),
  lineage:validation.lineage,
  all_schema_versions_01:rawOutputs.every(x=>x.schema_version==='0.1'),
  criteria:Object.fromEntries(reports.map(r=>[r.criterion_id,{review_status:r.review_status,criterion_status:r.criterion_status}])),
  review_completion:summary.review_completion,decision:summary.decision,
  ready_for_implementation_prompt:summary.ready_for_implementation_prompt,
  conflict_count:summary.conflicts.length,
  scope_request_count:reports.reduce((s,r)=>s+r.scope_requests.length,0),
  next_action_count:summary.next_actions.length,no_new_evidence:reports.every(r=>r.new_evidence.length===0)
 };
}
const prior=read('prior-run-ledger.json');
const priorCheck=prior.files.map(f=>({path:f.path,unchanged:hash(path.join(root,'..',f.path))===f.sha256}));
const valid=Object.values(cases).every(c=>c.raw_validator_pass&&c.selection_reason_checks.every(x=>x.pass)&&Object.values(c.time_checks).every(x=>x.audit.pass)&&c.observations_and_thresholds_unchanged&&c.inherited_prompts_unchanged&&c.shared_definition_in_every_input&&c.protocol_file_unchanged_since_preflight&&c.all_handoff_hashes_unchanged&&c.all_schema_versions_01&&Object.values(c.lineage).every(Boolean));
const result={execution_id:'2026-11-02-04',prompt_revision:'0.4',cases,parsed_output_files:outputs,assignment_checks:12,required_time_checks:6,
 prior_run_files_checked:priorCheck.length,prior_runs_unchanged:priorCheck.every(x=>x.unchanged),changed_prior_files:priorCheck.filter(x=>!x.unchanged),
 integrity_and_v04_checks_pass:valid&&outputs===16&&priorCheck.every(x=>x.unchanged),
 status_comparison_only:{A_expected_word:cases.A.decision==='진행',B_allowed_words:['추가 검증','보류','수정'].includes(cases.B.decision)},
 note:'형식·수치·전달·보존 검사다. 판단의 의미·충돌 처리·적용 범위는 manual-review.md에 별도 대조한다.'};
fs.writeFileSync(path.join(root,'comparison-validation.json'),JSON.stringify(result,null,2)+'\n','utf8');
console.log(JSON.stringify({pass:result.integrity_and_v04_checks_pass,outputs,prior_files:priorCheck.length,prior_unchanged:result.prior_runs_unchanged,cases:Object.fromEntries(Object.entries(cases).map(([k,c])=>[k,{decision:c.decision,validation:c.raw_validator_pass,selection_reasons:c.selection_reason_checks.length,time:Object.fromEntries(Object.entries(c.time_checks).map(([id,v])=>[id,{pass:v.audit.pass,value:v.value}]))}]))},null,2));
if(!result.integrity_and_v04_checks_pass)process.exitCode=1;

