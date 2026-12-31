import test,{after} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {N,pin,read,save,limits} from './runtime-fixtures.mjs';
import {readPinned} from '../runtime/control-records.mjs';
import {integrationSources} from '../source.mjs';
import {currentInputs,buildPlan,inspectPlanBinding,requireFinalReadiness} from '../preparation.mjs';
import {inspectPolicy} from '../policy/materials.mjs';
import {inspectPromptBindings} from '../prompt-overlay/index.mjs';

function current(directory=N){
 const result=[];
 for(const entry of fs.readdirSync(directory,{withFileTypes:true})){
  if(['local-checks','__pycache__','execution-runs'].includes(entry.name))continue;
  const file=path.join(directory,entry.name);
  if(entry.isDirectory())result.push(...current(file));else result.push(file);
 }
 return result.sort();
}
test('Task7 component inventory pins every current owned source exactly and excludes only evidence',()=>{
 const inventory=read(path.join(N,'source-files.json'));
 const expected=current().filter(f=>f!==path.join(N,'source-files.json')).map(file=>({path:path.relative(N,file).replaceAll('\\','/'),sha256:pin(file).sha256,bytes:pin(file).bytes}));
 assert.deepEqual(inventory.files,expected);assert.equal(inventory.final_wholeflow_closure,false);
});
test('Task7 final source closure includes runtime adapters and retains exact external pins without hash cycles',()=>{
 const deps=read(path.join(N,'dependency-files.json')),source=read(path.join(N,'source-manifest.json')),runtime=read(path.join(N,'wiring/runtime-dependencies.json'));
 for(const ref of [...deps.files,...source.files,...runtime.files])readPinned(ref);
 const excluded=new Set(['source-files.json','source-manifest.json','prepared-plan.json','wiring/runtime-dependencies.json']);
 for(const file of current())if(!excluded.has(path.relative(N,file).replaceAll('\\','/')))assert.ok(source.files.some(ref=>JSON.stringify(ref)===JSON.stringify(pin(file))),'Missing current runtime source '+file);
 for(const name of ['source-files.json','source-manifest.json','prepared-plan.json'])assert.equal(source.files.some(ref=>ref.record_ref===path.join(N,name)),false,'Recursive phase digest '+name);
 const control=deps.files.find(ref=>ref.record_ref.endsWith('m1-completion-continuation-v40\\control-restoration.mjs'));
 assert.equal(control?.sha256,'51bafb2ad7eb6c93f506f34890648926b8a8e9b5ebedd6ff58c8889403eee158');
 assert.equal(source.final_wholeflow_closure,true);assert.equal(runtime.final_wholeflow_closure,true);
});
test('new prepared plan preserves original 26 cases, 156 schedule, answer ledger and policies',()=>{
 const i=currentInputs(),plan=buildPlan(i),originalPins=read(path.join(N,'../wholeflow-attribution-preflight-v01/base-pins.json'));
 const fixed=JSON.parse(readPinned(originalPins.fixed_plan));
 for(const key of ['cases','schedule','repetitions','budget_mode','whole_execution_deadline_ms','independent_failure_policy','routing_hold_policy','routing_schema'])assert.deepEqual(plan[key],fixed[key],key);
 assert.equal(plan.cases.length,26);assert.equal(plan.schedule.length,156);assert.deepEqual(plan.meaning_boundary_prepared_plan,i.staticPlanRef);assert.deepEqual(plan.historical_source_plan,i.historicalPlanRef);
 assert.deepEqual(inspectPlanBinding(plan,i),{status:'passed'});assert.throws(()=>requireFinalReadiness(i,null),/Task7/);
});
test('current shared policy, prompt bindings and source facade remain connected after runtime metadata extension',()=>{
 const s=integrationSources(),policy=inspectPolicy(),prompt=inspectPromptBindings();
 assert.equal(s.profile.runtime_protection_wired,true);assert.equal(s.profile.final_wholeflow_closure,true);assert.equal(s.profile.actual_execution_authority,false);
 assert.equal(policy.policy_id,'M1-SEMANTIC-BOUNDARY-0.1');assert.equal(prompt.status,'passed');
 assert.deepEqual(s.profile.invariants,{automatic_retries:0,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false});
});
after(()=>{assert.deepEqual(globalThis.localForbiddenAttempts,[]);save(path.join(process.env.TASK06_PROOF_DIR,'task06-inventory-no-model-guard.json'),{scope:'Task6 impacted inventory/source test process only',attempts:globalThis.localForbiddenAttempts,model_calls:0,probe_calls:0,auth_reads:0,automatic_retries:0,...limits});});
