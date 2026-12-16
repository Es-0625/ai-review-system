import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,writeFileSync,existsSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {ArtifactStore,jsonBytes} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {prepareWholeflowEnvironment} from '../../wholeflow-environment-proposal-v12/environment.mjs';
const root=resolve(import.meta.dirname,'../../../..'),base=join(root,'records/m1-v01/wholeflow-baseline-contract-integration-v01/fixtures/environment');
mkdirSync(base,{recursive:true});const dir=mkdtempSync(join(base,'case-')),store=new ArtifactStore(join(dir,'records')),roots=[dir,root];
// Every test rejects before runtime/authentication access. No actual or fake probe is launched.
test('simulation cannot enter the real environment issuer',async()=>{
 const target=join(dir,'forbidden-simulation');await assert.rejects(prepareWholeflowEnvironment({executionMode:'simulation',environmentDirectory:target}));assert.equal(existsSync(target),false);
});
test('an injected probe runner cannot enter the real environment issuer',async()=>{
 const target=join(dir,'forbidden-injection');await assert.rejects(prepareWholeflowEnvironment({executionMode:'live',probeRunner:()=>{},environmentDirectory:target}));assert.equal(existsSync(target),false);
});
test('missing formal proof blocks before environment directory or authentication access',async()=>{
 const sourceManifestRef=store.append('code',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[store.writeBytes('code-source','synthetic code','txt')]});
 const data=store.append('case',{synthetic:true}),schedule=[];for(let repeat=1;repeat<=3;repeat++)for(const arm of repeat%2?['candidate','baseline']:['baseline','candidate'])schedule.push({case_id:'LOCAL',repeat,arm,slot_id:repeat+'-'+arm});
 const planRef=store.append('plan',{preparation_only:false,execution_authority:true,schema_version:'M1-WHOLEFLOW-EXECUTION-PLAN-0.1',source_manifest:sourceManifestRef,automatic_retries:0,budget_mode:'record_only',whole_execution_deadline_ms:null,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',repetitions:3,cases:[{case_id:'LOCAL',kind:'development',data}],schedule});
 const permissionRef=store.append('permission',{synthetic:true,actual_authority:false});
 const controlFile=join(dir,'control.json');writeFileSync(controlFile,jsonBytes({schema_version:'M1-WHOLEFLOW-CONTROL-0.1',action:'none',authorized:true,plan:planRef,permission:permissionRef,source_manifest:sourceManifestRef}),{flag:'wx'});
 const target=join(dir,'missing-proof-environment');
 await assert.rejects(prepareWholeflowEnvironment({executionMode:'live',environmentDirectory:target,roots,sourceManifestRef,planRef,permissionRef,controlFile,formalCore:{root,planDirectory:join(dir,'missing-plan'),runDirectory:join(dir,'missing-run')},authSource:join(dir,'must-not-read-auth.json')}),error=>{assert.match(error.message,/missing-plan/);assert.equal(error.inspection.exit_observed,true);return true;});
 assert.equal(existsSync(target),false);
});

test('preparation-only plan blocks the real environment issuer before formal proof and authentication access',async()=>{
 const sourceManifestRef=store.append('code',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[store.writeBytes('code-source','synthetic code','txt')]});
 const data=store.append('case',{synthetic:true}),schedule=[];for(let repeat=1;repeat<=3;repeat++)for(const arm of repeat%2?['candidate','baseline']:['baseline','candidate'])schedule.push({case_id:'LOCAL',repeat,arm,slot_id:repeat+'-'+arm});
 const planRef=store.append('plan',{preparation_only:true,execution_authority:false,schema_version:'M1-WHOLEFLOW-EXECUTION-PLAN-0.1',source_manifest:sourceManifestRef,automatic_retries:0,budget_mode:'record_only',whole_execution_deadline_ms:null,user_final:'not_run',approval_expanded:false,R3_B:'undetermined',repetitions:3,cases:[{case_id:'LOCAL',kind:'development',data}],schedule});
 const permissionRef=store.append('permission',{synthetic:true,actual_authority:false});
 const controlFile=join(dir,'preparation-control.json');writeFileSync(controlFile,jsonBytes({schema_version:'M1-WHOLEFLOW-CONTROL-0.1',action:'none',authorized:true,plan:planRef,permission:permissionRef,source_manifest:sourceManifestRef}),{flag:'wx'});
 const target=join(dir,'preparation-only-environment');
 await assert.rejects(prepareWholeflowEnvironment({executionMode:'live',environmentDirectory:target,roots,sourceManifestRef,planRef,permissionRef,controlFile,formalCore:{root,planDirectory:join(dir,'missing-plan'),runDirectory:join(dir,'missing-run')},authSource:join(dir,'must-not-read-auth.json')}),error=>{assert.match(error.message,/WHOLEFLOW_PLAN_PREPARATION_ONLY/);assert.equal(error.inspection.exit_observed,true);return true;});
 assert.equal(existsSync(target),false);
});
