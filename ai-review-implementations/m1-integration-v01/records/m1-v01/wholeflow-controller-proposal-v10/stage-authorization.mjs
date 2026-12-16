import assert from 'node:assert/strict';
import {readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';

// Execution permission is not semantic approval. The unchanged downstream checker
// requires a current user-message reference for live mode, including routing.
export function createStageAuthorization({executionMode,requestIdentity,permissionRef,planRef,sourceManifestRef,localProofRef,roots}){
 assert.ok(['live','simulation'].includes(executionMode));
 assert.ok(typeof requestIdentity.request_id==='string'&&requestIdentity.request_id.length>0);
 assert.ok(Number.isSafeInteger(requestIdentity.accepted_revision)&&requestIdentity.accepted_revision>0);
 const base={schema_version:'N05-AUTHORIZATION-0.1',request_id:requestIdentity.request_id,
  revision:requestIdentity.accepted_revision,next_review:true,mode:executionMode,
  source:'authored_simulation',upstream_permission:permissionRef,
  authorization_scope:'evaluation_only_no_semantic_approval',user_final:'not_run',approval_expanded:false,R3_B:'undetermined'};
 if(executionMode==='simulation')return base;
 const p=JSON.parse(readArtifact(permissionRef,{roots}));
 assert.equal(p.schema_version,'M1-WHOLEFLOW-LIVE-PERMISSION-0.1');
 assert.equal(p.live_evaluation,true);assert.equal(p.scope,'whole_conversation_evaluation');
 assert.deepEqual(p.plan,planRef);assert.deepEqual(p.source_manifest,sourceManifestRef);assert.deepEqual(p.local_proof,localProofRef);
 assert.equal(p.user_final,'not_run');assert.equal(p.approval_expanded,false);assert.equal(p.R3_B,'undetermined');
 const plan=JSON.parse(readArtifact(planRef,{roots}));
 assert.equal(plan.schema_version,'M1-WHOLEFLOW-EXECUTION-PLAN-0.1');
 assert.equal(plan.preparation_only,false);assert.equal(plan.execution_authority,true);
 assert.deepEqual(plan.source_manifest,sourceManifestRef);
 assert.ok(plan.cases.some(c=>requestIdentity.request_id==='M1-WF-'+c.case_id),'Stage request is outside the fixed evaluation plan');
 assert.ok(typeof p.authorization_quote==='string'&&p.authorization_quote.trim());
 const message=readArtifact(p.user_message,{roots}).toString('utf8');
 assert.ok(message.includes(p.authorization_quote),'Captured execution instruction does not contain the bound authorization quote');
 return {...base,source:'user_message',source_ref:p.user_message,authorization_quote:p.authorization_quote};
}
