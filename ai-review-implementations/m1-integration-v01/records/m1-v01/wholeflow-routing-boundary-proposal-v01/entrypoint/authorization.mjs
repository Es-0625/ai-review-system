// A local wiring request is not an actual-evaluation authorization.
import assert from 'node:assert/strict';import {isAbsolute} from 'node:path';
import {readArtifact,readPath} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {routingHoldPolicyRef} from '../controller/routing-hold-policy.mjs';
export function inspectExecutionAuthorization({authorizationPath,sourceManifestRef,preparationSource,roots}){
 assert.ok(isAbsolute(authorizationPath??''),'Explicit absolute future execution authorization required');
 const authorizationRef=readPath(authorizationPath,{roots}).descriptor;
 const grant=JSON.parse(readArtifact(authorizationRef,{roots}));
 assert.equal(grant.schema_version,'M1-ROUTING-BOUNDARY-LIVE-AUTHORIZATION-0.1');
 assert.deepEqual(grant.routing_hold_policy,routingHoldPolicyRef);assert.equal(grant.routing_schema,'M1-ROUTING-REVIEW-0.2');
 for(const key of ['actual_execution_authority','live_evaluation','environment_probe'])assert.equal(grant[key],true,'Explicit future '+key+' authorization required');
 assert.equal(grant.scope,'fixed_26_development_cases_both_arms_three_repetitions_156_conversations');
 assert.deepEqual(grant.source_manifest,sourceManifestRef);assert.deepEqual(grant.preparation_source,preparationSource);
 assert.equal(grant.planned_conversations,156);assert.equal(grant.automatic_retries,0);assert.equal(grant.model_switch,false);assert.equal(grant.closed_trial_resume,false);
 assert.equal(grant.R3_B,'undetermined');assert.equal(grant.user_final,'not_run');assert.equal(grant.approval_expanded,false);assert.equal(grant.M1_complete,false);
 assert.equal(grant.source_kind,'explicit_user_message');assert.ok(typeof grant.authorization_quote==='string'&&grant.authorization_quote.trim());
 const raw=readArtifact(grant.user_message,{roots}).toString('utf8');assert.ok(raw.includes(grant.authorization_quote),'Execution authorization must quote its preserved user message');
 return {authorizationRef,userMessageRef:grant.user_message,quote:grant.authorization_quote};
}
