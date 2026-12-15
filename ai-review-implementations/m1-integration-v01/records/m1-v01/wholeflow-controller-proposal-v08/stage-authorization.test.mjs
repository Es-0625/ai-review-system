import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdirSync,mkdtempSync,readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {ArtifactStore,readArtifact,sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectControl} from '../general-m07-candidate-proposal-v02/candidate/src/intake.mjs';
import {createStageAuthorization} from './stage-authorization.mjs';

const r=resolve(import.meta.dirname,'..'),workspace=resolve(r,'../../../..'),roots=[workspace];
const attempt=join(r,'wholeflow-actual-v02');
const coordinates=JSON.parse(readFileSync(join(attempt,'coordinates.json')));
const originalControlPath=join(attempt,'execution/D01-R1-candidate/conversation/n05-1.control/000001-control.json');
const originalControlBytes=readFileSync(originalControlPath),originalControl=JSON.parse(originalControlBytes);
const originalAuthorization=JSON.parse(readArtifact(originalControl.value.authorization_ref,{roots}));
const originalPermission=JSON.parse(readArtifact(coordinates.args.permissionRef,{roots}));
const base=join(r,'wholeflow-controller-local-v08/stage-authorization-fixtures');mkdirSync(base,{recursive:true});
function setup(){
 const directory=mkdtempSync(join(base,'case-')),store=new ArtifactStore(join(directory,'records'));
 const args={...coordinates.args,roots,requestIdentity:{request_id:'M1-WF-D01',accepted_revision:1}};
 const control=authorization=>({...structuredClone(originalControl.value),authorization_ref:store.append('stage-authorization',authorization)});
 const inspect=(authorization,patch={},identity=args.requestIdentity)=>inspectControl({manifest:{request_identity:identity},control:{...control(authorization),...patch},roots,executionMode:'live'});
 return {store,args,inspect};
}
test('reproduce the preserved real failure without changing raw evidence or calling a model',()=>{
 const actual=inspectControl({manifest:{request_identity:{request_id:'M1-WF-D01',accepted_revision:1}},control:originalControl.value,roots,executionMode:'live'});
 assert.equal(actual.row.status,'failed');assert.match(actual.row.reason,/사용자 권한 출처/);
 assert.equal(sha256(readFileSync(originalControlPath)),sha256(originalControlBytes));
 assert.equal(originalAuthorization.source_ref,undefined);
});
test('live stage authorization binds the exact existing user instruction and passes the unchanged checker',()=>{
 const f=setup(),auth=createStageAuthorization(f.args);
 assert.equal(auth.source,'user_message');assert.deepEqual(auth.source_ref,originalPermission.user_message);
 assert.deepEqual(auth.upstream_permission,coordinates.args.permissionRef);assert.equal(auth.user_final,'not_run');
 assert.equal(auth.approval_expanded,false);assert.equal(auth.R3_B,'undetermined');
 assert.equal(f.inspect(auth).row.status,'passed');
});
test('simulation authorization cannot masquerade as live user permission',()=>{
 const f=setup(),auth=createStageAuthorization({...f.args,executionMode:'simulation'});
 assert.equal(auth.source,'authored_simulation');assert.equal(auth.source_ref,undefined);
 assert.notEqual(f.inspect(auth).row.status,'passed');
});
test('missing or altered source reference and quote are rejected before stage authorization is created',()=>{
 const f=setup();
 for(const patch of [{user_message:null},{user_message:{...originalPermission.user_message,sha256:'0'.repeat(64)}},{authorization_quote:'unrelated nonexistent instruction'},{authorization_quote:''}]){
  const permissionRef=f.store.append('invalid-permission',{...originalPermission,...patch});
  assert.throws(()=>createStageAuthorization({...f.args,permissionRef}));
 }
});
test('denied permission, wrong scope, expanded approval and changed bindings remain blocked',()=>{
 const f=setup();
 for(const patch of [{live_evaluation:false},{scope:'other'},{user_final:'approved'},{approval_expanded:true},{R3_B:'approved'},
  {plan:{...originalPermission.plan,sha256:'0'.repeat(64)}},{source_manifest:null},{local_proof:null}]){
  const permissionRef=f.store.append('invalid-permission',{...originalPermission,...patch});
  assert.throws(()=>createStageAuthorization({...f.args,permissionRef}));
 }
});
test('request and revision cannot extend the captured plan or hide stale control',()=>{
 const f=setup();
 assert.throws(()=>createStageAuthorization({...f.args,requestIdentity:{request_id:'M1-WF-NOT-IN-PLAN',accepted_revision:1}}));
 assert.throws(()=>createStageAuthorization({...f.args,requestIdentity:{request_id:'M1-WF-D01',accepted_revision:0}}));
 const auth=createStageAuthorization({...f.args,requestIdentity:{request_id:'M1-WF-D01',accepted_revision:2}});
 assert.equal(f.inspect(auth,{revision:2},{request_id:'M1-WF-D01',accepted_revision:2}).row.status,'passed');
 assert.notEqual(f.inspect(auth).row.status,'passed');
});
test('pause cancellation revoked permission pending change and pending block still dominate valid source binding',()=>{
 const f=setup(),auth=createStageAuthorization(f.args);
 for(const patch of [{control:'pause'},{control:'cancel'},{next_review_authorized:false},{pending_change:true},{pending_block:true}]){
  assert.notEqual(f.inspect(auth,patch).row.status,'passed');
 }
});
test('preparation-only and denied plans cannot be promoted through a stage authorization',()=>{
 const f=setup(),originalPlan=JSON.parse(readArtifact(f.args.planRef,{roots}));
 for(const patch of [{preparation_only:true},{execution_authority:false}]){
  const planRef=f.store.append('invalid-plan',{...originalPlan,...patch});
  const permissionRef=f.store.append('matching-permission',{...originalPermission,plan:planRef});
  assert.throws(()=>createStageAuthorization({...f.args,planRef,permissionRef}));
 }
 assert.equal(sha256(readFileSync(originalControlPath)),sha256(originalControlBytes));
});
