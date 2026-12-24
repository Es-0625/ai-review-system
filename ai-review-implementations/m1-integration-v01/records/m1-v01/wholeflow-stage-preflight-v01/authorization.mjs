import assert from 'node:assert/strict';
import {read,scope,limits,inspectPrepared} from './preparation.mjs';
export function inspectProbeGrant(authorizationRef,prepared){
 assert.ok(authorizationRef?.record_ref,'Explicit new preflight authorization required');const g=read(authorizationRef);
 assert.equal(g.schema_version,'M1-STAGE-PREFLIGHT-AUTHORIZATION-0.1','New probe-only authorization schema required; TEMPLATE is disabled');
 assert.equal(g.status,'APPROVED_FOR_NEW_PREFLIGHT','Explicit authorization status required');assert.equal(g.scope,scope);
 assert.equal(g.environment_probe,true);assert.equal(g.actual_execution_authority,true);assert.equal(g.live_evaluation,false);assert.equal(g.model_turn_permitted,false);assert.equal(g.planned_probe_model_turns,0);assert.equal(g.automatic_retries,0);assert.equal(g.model_switch,false);
 for(const [k,v]of Object.entries(limits))assert.equal(g[k],v);assert.equal(g.source_kind,'explicit_user_message');assert.ok(typeof g.authorization_quote==='string'&&g.authorization_quote.trim(),'Authorization quote required');
 const raw=readText(g.user_message);assert.ok(raw.includes(g.authorization_quote),'Authorization quote must match the saved user message');
 prepared??=inspectPrepared();const c=prepared.coordinates;
 assert.deepEqual(g.preparation_coordinates,prepared.coordinates_ref);assert.deepEqual(g.plan,c.plan);assert.deepEqual(g.source_manifest,c.source_manifest);assert.deepEqual(g.local_proof,c.local_proof);
 return {authorization_ref:authorizationRef,grant:g,user_message:g.user_message,scope,model_turn_permitted:false};
}
import {readArtifact} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';import {roots} from './preparation.mjs';
const readText=d=>readArtifact(d,{roots}).toString('utf8');
export function inspectControl(control,{authorizationRef,coordinates}={}){
 assert.equal(control?.action,'none','Current control is paused or cancelled');assert.equal(control?.authorized,true,'Current control authorization revoked');
 assert.equal(control.schema_version,'M1-STAGE-PREFLIGHT-CONTROL-0.1');assert.equal(control.scope,scope);assert.deepEqual(control.authorization_ref,authorizationRef);assert.deepEqual(control.plan,coordinates.plan);assert.deepEqual(control.source_manifest,coordinates.source_manifest);
 for(const [k,v]of Object.entries(limits))assert.equal(control[k],v);return {status:'passed',scope,model_turn_permitted:false};
}
