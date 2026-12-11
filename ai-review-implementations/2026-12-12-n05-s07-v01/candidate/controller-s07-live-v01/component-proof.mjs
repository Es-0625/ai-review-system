import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {inspectEnvironmentBundle} from '../evaluation/environment.mjs';
import {inspectPreparationHelpers} from '../controller-v05/preparation-helpers.mjs';
import {inspectObservedProbe} from '../controller-v05/observed-probe.mjs';
import {statusOf} from '../v07/diagnostics.mjs';
import {ROOT,loadControllerPlan,requireValue,readJSON,instructionsFor,payloadBytes} from './base-plan.mjs';
import {inspectLive18LocalProof as inspectLocalProof} from './local-proof.mjs';
export function inspectCurrentEnvironmentProof(ref,{runDirectory,planHash,codeHash,roots=[ROOT],full=true,requestRef}){
 requireValue(ref,'Current environment proof missing','unavailable');
 const environment=readJSON(ref,roots),observed={},readProblems=[];
 for(const name of ['probe','runtime','transport','thread_params','instructions','staged_input','sent_messages','diagnostics','control']){
  try{requireValue(environment.observations?.[name],'Missing environment observation: '+name,'unavailable');observed[name]=readArtifact(environment.observations[name],{roots});}catch(error){readProblems.push({name,status:statusOf(error),reason:error.message});}
 }
 const parse=name=>{if(!observed[name])return null;try{const value=strictParse(observed[name]);requireValue(value&&typeof value==='object'&&!Array.isArray(value),'Environment observation must be an object: '+name);return value;}catch(error){readProblems.push({name,status:statusOf(error),reason:error.message});return null;}};
 const control=parse('control'),probe=parse('probe'),transport=parse('transport');
 const facts=inspectObservedProbe({observations:environment.observations,roots,returnedTransport:probe?.accounting_evidence?.returned_transport,returnedRuntime:probe?.accounting_evidence?.returned_runtime,probe});
 const knownFailures=[...readProblems.filter(p=>p.status==='failed').map(p=>p.name+': '+p.reason),...facts.checks.filter(c=>c.status==='failed').map(c=>c.id+': '+c.reason)];requireValue(!knownFailures.length,'Observed probe contradiction: '+knownFailures.join(' | '));requireValue(!readProblems.length&&facts.status==='passed','Observed probe evidence is incomplete: '+readProblems.map(p=>p.name+': '+p.reason).join(' | '),'unavailable');
 requireValue(control.raw_test_record,'Environment control raw proof missing','unavailable');readArtifact(control.raw_test_record,{roots});
 requireValue(probe.plan_sha256===planHash&&environment.live_evaluation_authorized===false,'Current environment plan/readiness scope differs');
 inspectLocalProof(probe.local_check,codeHash,roots);
 inspectPreparationHelpers();
 const counts=[transport.spawn_count,probe.spawn_count,transport.turn_start_dispatch_count,probe.evaluation_model_calls];requireValue(!counts.some((n,i)=>n!=null&&(!Number.isSafeInteger(n)||n<0||(i<2?n>1:n>0))),'Environment probe has invalid or contrary observed accounting');requireValue(counts.every(n=>Number.isSafeInteger(n)&&n>=0),'Environment probe accounting is unavailable','unavailable');requireValue(equal(counts,[1,1,0,0]),'Environment probe requires one observed spawn and zero inference dispatches');
 requireValue(requestRef&&probe.request&&equal(probe.request,requestRef),'Environment request is not the current bound probe request');readArtifact(probe.request,{roots});
 const currentPlan=loadControllerPlan();requireValue(currentPlan.plan_sha256===planHash&&observed.instructions.equals(Buffer.from(instructionsFor(currentPlan))),'Environment instructions differ from exact current public prompt/schema');
 requireValue(observed.staged_input.equals(payloadBytes(currentPlan.sources[0])),'Environment staged input differs from exact current public payload; staged bytes do not establish model transmission');
 const checks=full?inspectEnvironmentBundle({environment,runDirectory,planHash,codeHash,roots}):[];
 if(full)requireValue(checks.length>0&&checks.every(r=>r.status==='passed'),'Current environment is not ready: '+checks.filter(r=>r.status!=='passed').map(r=>r.id+': '+r.reason).join(' | '),'unavailable');
 return {environment,checks};
}
