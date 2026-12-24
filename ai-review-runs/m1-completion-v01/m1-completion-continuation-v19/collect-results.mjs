import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {getContract,prepareLocalBundle,verifyLocalBundle} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-stage-contract-v01/index.mjs';
import {original,development,syntheticReady,check,jsonBytes,hash} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-f01-stage-contract-v01/tests/support.mjs';
const H=import.meta.dirname,read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const expected=read(path.join(H,'checker-expectations-v01.json'));assert.equal(expected.model_visible,false);
const checks=[];
for(const [name,exit,total,pass,fail]of [['red-v01',1,1,0,1],['green-v01',0,54,54,0],['red-alignment-v01',1,56,54,2],['green-v02',0,56,56,0]]){
 const dir=path.join(H,'local-checks',name),record=read(path.join(dir,'exit.json')),text=fs.readFileSync(path.join(dir,'stdout.txt'),'utf8');
 assert.equal(record.exit_code,exit);for(const [key,value]of [['tests',total],['pass',pass],['fail',fail]])assert.equal(Number(text.match(new RegExp('^\\S+ '+key+' (\\d+)$','m'))?.[1]),value);
 checks.push({name,exit_code:exit,tests:total,passed:pass,failed:fail,actual_model_calls:0,source_snapshot:'local-checks/'+name+'/sources'});
}
const old=original(),dev=development(),ready=syntheticReady();
const oldReport=check(getContract('F01-CONTRACT-0.3').validateModelOutput,old),devReport=check(getContract('F01-CONTRACT-0.4').validateModelOutput,dev);
assert.equal(oldReport.automatic.status,'passed');assert.equal(devReport.automatic.status,'passed');assert.equal(devReport.semantic.status,'not_run');
const value={contract_version:dev.output.contract_version,N001_requirement_stage:dev.output.unknowns[0].requirement_stage,N002_requirement_stage:dev.output.unknowns[1].requirement_stage,
 N002_affects:dev.output.unknowns[1].affects,N002_summary_ids:dev.output.unknowns[1].summary_ids,N002_status:dev.output.unknowns[1].status,N002_blocking:dev.output.unknowns[1].blocking,N002_depends_on:dev.output.unknowns[1].depends_on,
 C03:dev.output.completion[2].result,C03_unknown_ids:dev.output.completion[2].unknown_ids,C04:dev.output.completion[3].result,decision:dev.output.decision.status,reason_code:dev.output.decision.reason_code,questions:dev.output.questions,automatic:devReport.automatic.status,semantic:devReport.semantic.status};
assert.deepEqual(value,expected.cases[0].expected);
const changes=[];
function diff(before,after,pointer=''){
 if(JSON.stringify(before)===JSON.stringify(after))return;
 if(before&&after&&typeof before==='object'&&typeof after==='object'&&!Array.isArray(before)&&!Array.isArray(after)){for(const key of new Set([...Object.keys(before),...Object.keys(after)]))diff(before[key],after[key],pointer+'/'+key);return;}
 if(Array.isArray(before)&&Array.isArray(after)&&before.length===after.length&&before.every(x=>x&&typeof x==='object')){before.forEach((x,i)=>diff(x,after[i],pointer+'/'+i));return;}
 changes.push({pointer,before:before===undefined?{absent:true}:before,after:after===undefined?{absent:true}:after});
}
diff(old.output,dev.output);
const proof=path.join(H,'local-checks/green-v02/proof');const receipts=fs.readdirSync(proof,{withFileTypes:true}).filter(x=>x.isDirectory()).map(x=>read(path.join(proof,x.name,'local-receipt.json')));
assert.ok(receipts.length>0);for(const r of receipts){assert.equal(r.actual_model_calls,0);assert.equal(r.synthetic_model_and_meaning_responses,true);assert.equal(r.user_final,'not_run');assert.equal(r.M1_complete,false);}
const bundle=prepareLocalBundle({contractVersion:'F01-CONTRACT-0.4',executionMode:'local_replay'});assert.equal(verifyLocalBundle(bundle),true);
const results={status:'local_implemented_and_checked_not_live_connected',contract_version:'F01-CONTRACT-0.4',handoff_version:'F01-HANDOFF-0.2',checks,
 local_fixture_conversations:receipts.length,local_fixture_adapter_invocations:receipts.reduce((n,r)=>n+r.fixture_adapter_invocations,0),
 actual_model_calls:0,actual_semantic_accuracy_evaluation:'not_run',original_trial_regraded:false,prior_trial_counts:{valid:24,invalid:1,unavailable:0,not_run:131},
 old_original_automatic_status:oldReport.automatic.status,old_original_meaning_failure:'preserved_M03_M05_not_regraded',development_observation:value,
 development_output_sha256:hash(jsonBytes(dev.output)),development_input_sha256:hash(jsonBytes(dev.input)),
 synthetic_ready_automatic_status:check(getContract('F01-CONTRACT-0.4').validateModelOutput,ready).automatic.status,
 source_bundle_manifest:bundle.source_manifest,N001_stage_user_final:'not_run',whole_development_example_user_final:'not_run',
 live_controller_connected:false,N05_live_intake_updated:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
for(const [name,value]of [['local-results-v01.json',results],['development-patch-v01.json',{synthetic_development_variant:true,not_frozen_live_gold:true,source_input:old.context.source_input,source_output:old.context.source_output,changes,whole_example_user_confirmed:false}],['local-bundle-v01.json',bundle]])fs.writeFileSync(path.join(H,name),JSON.stringify(value,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:results.status,tests:56,passed:56,local_fixture_conversations:receipts.length,actual_model_calls:0}));
