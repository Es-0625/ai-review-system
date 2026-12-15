// Real-result read-only regression. Invalid variants are in memory only.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join,resolve,relative} from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
import {inspectCollectedScope} from './s08-reader-scope-v01.mjs';
const report=resolve(import.meta.dirname,'..'),workspace=resolve(report,'../..'),root=join(workspace,'ai-review-implementations/m1-integration-v01');
const {loadLive18Plan}=await import(pathToFileURL(join(root,'candidate/controller-s08-live-v01/plan.mjs')));
const scope=loadLive18Plan().manifest.approval_scope;
const read=p=>JSON.parse(fs.readFileSync(p)),sha=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const coords=read(join(root,'records/m1-v01/s08-actual-coordinates-v02.json')),rows=[],sources=[];
for(const source of ['D11-R1-B','D11-R1-C','D11-R2-B','D11-R2-C']){
 const finish=join(coords.directory,'batches/EP01/slots/EP01-'+source+'-M07-S08/finished.json'),t=read(finish),row=read(t.result.record_ref);
 assert.equal(sha(t.result.record_ref),t.result.sha256);assert.equal(row.validity,'passed');assert.equal(row.source_id,source);
 const result=inspectCollectedScope(row,scope[source]??[]);rows.push({row,result});sources.push({path:relative(workspace,t.result.record_ref).replaceAll('\\','/'),sha256:t.result.sha256});
}
const b=rows[0].row,c=rows[1].row,mutate=(source,change)=>{const row=structuredClone(source);change(row);return row;};
const invalid=[
 ['missing_required_B_approval',mutate(b,r=>r.scoped_decisions=null)],
 ['unknown_approval',mutate(b,r=>r.scoped_decisions.applied_decision_ids[0]='M07-DEC-99')],
 ['short_alias_approval',mutate(b,r=>r.scoped_decisions.applied_decision_ids[0]='DEC01')],
 ['expanded_whole_approval',mutate(b,r=>r.scoped_decisions.whole_output_user_final='approved')],
 ['invented_C_approval',mutate(c,r=>r.scoped_decisions=structuredClone(b.scoped_decisions))],
];
for(const [name,row] of invalid)assert.throws(()=>inspectCollectedScope(row,scope[row.source_id]??[]),undefined,name);
for(const source of sources)assert.equal(sha(join(workspace,source.path)),source.sha256);
const value={schema_version:'M1-S08-READER-SCOPE-CHECK-0.1',status:'passed',checks:9,real_rows:rows.map(({row,result})=>({source:row.source_id,...result})),
 rejected_in_memory_cases:invalid.map(([name])=>name),actual_model_calls_added:0,raw_results_unchanged:true,candidate_modified:false,approval_expanded:false,R3_B:'undetermined',user_final:'not_run',M1_complete:false,
 sources:[...sources,{path:relative(workspace,join(import.meta.dirname,'s08-reader-scope-v01.mjs')).replaceAll('\\','/'),sha256:sha(join(import.meta.dirname,'s08-reader-scope-v01.mjs'))}]};
fs.writeFileSync(join(import.meta.dirname,'s08-reader-scope-v02.json'),JSON.stringify(value,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:'passed',real_rows:4,invalid_variants_rejected:5,raw_results_unchanged:true,model_calls_added:0}));
