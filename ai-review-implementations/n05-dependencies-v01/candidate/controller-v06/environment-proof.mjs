import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from '../observability/phase-observer.mjs';
import {existsSync} from 'node:fs';
import {inspectOperationalProvenance} from './provenance.mjs';
import {join} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact,readPath} from '../src/artifacts.mjs';
import {inspectCurrentEnvironmentProof} from '../controller-v05/preflight.mjs';
import {ROOT,readJSON,requireValue} from './plan.mjs';
export function inspectLive18EnvironmentEnvelope(ref,{plan,codeHash,directory,requestRef,authorizationRef,localCheckRef,batchId,roots=[ROOT],full=true}){
 inspectOperationalProvenance({directory,authorizationRef,requestRef,localCheckRef,environmentEvidenceRef:ref});
 requireValue(ref,'Current outer environment proof missing','unavailable');const outer=readJSON(ref,roots);
 requireValue(outer.schema_version==='N05-M07-LIVE18-ENVIRONMENT-0.6'&&outer.status==='passed'&&outer.source_kind==='fresh_v05_probe_with_outer_binding'&&outer.directory===directory&&outer.batch_id===batchId&&outer.plan_sha256===plan.plan_sha256&&outer.base_plan_sha256===plan.base.plan_sha256&&outer.candidate_sha256===codeHash&&equal(outer.request,requestRef)&&equal(outer.permission,authorizationRef)&&equal(outer.local_check,localCheckRef)&&outer.live_evaluation_authorized===false,'Current outer environment proof binding differs');
 for(const artifact of [outer.request,outer.permission,outer.local_check])readArtifact(artifact,{roots});
 const result=readJSON(outer.component_result,roots);requireValue(result.status==='passed'&&result.actual_model_calls===0&&result.spawn_count===1&&equal(result.environmentEvidenceRef,outer.component_environment),'Fresh component environment result incomplete');
 const observed=inspectCurrentEnvironmentProof(outer.component_environment,{runDirectory:join(directory,'batches',batchId,'probe'),planHash:plan.base.plan_sha256,codeHash,roots,full});
 return {outer,environment:observed.environment,checks:observed.checks};
}

function inspectLive18EnvironmentPhaseBody(ref,options){
 const {directory,batchId,plan,codeHash,requestRef,authorizationRef,localCheckRef,roots=[ROOT]}=options;
 const probeDirectory=join(directory,'batches',batchId,'probe');
 requireValue(!existsSync(join(probeDirectory,'probe-halted.json')),'Probe was durably halted; earlier readiness cannot be reused','unavailable');
 const receipt=readJSON(readPath(join(probeDirectory,'probe-completed.json'),{roots}).descriptor,roots);
 const started=readPath(join(probeDirectory,'probe-started.json'),{roots});
 requireValue(receipt.schema_version==='N05-M07-LIVE18-PROBE-COMPLETION-0.6'&&equal(receipt.started,started.descriptor)&&equal(receipt.environment,ref),'Final probe receipt does not bind this exact accepted environment');
 const start=readJSON(started.descriptor,roots),binding=start.binding;
 requireValue(start.schema_version==='N05-M07-LIVE18-PROBE-START-0.6'&&start.batch_id===batchId&&binding?.execution_mode==='live'&&binding.directory===directory&&binding.plan_sha256===plan.plan_sha256&&binding.base_plan_sha256===plan.base.plan_sha256&&binding.candidate_sha256===codeHash&&equal(binding.request,requestRef)&&equal(binding.permission,authorizationRef)&&equal(binding.local_check,localCheckRef),'Original probe lifecycle binding differs');
 const result=readJSON(receipt.result,roots);
 requireValue(result.schema_version==='N05-M07-LIVE18-PROBE-0.6'&&result.status==='passed'&&result.attempted===true&&result.actual_model_calls===0&&result.spawn_count===1&&equal(result.environmentEvidenceRef,ref),'Final wrapper result is not a successful receipt for this envelope');
 const checked=inspectLive18EnvironmentEnvelope(ref,options);requireValue(equal(result.component_result,checked.outer.component_result),'Wrapper receipt component differs');return {...checked,receipt};
}

export function inspectLive18Environment(...args){return phaseSync('environment.inspect',()=>inspectLive18EnvironmentPhaseBody(...args),{});}
