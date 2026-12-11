import {isDeepStrictEqual as equal} from 'node:util';
import {sha256,jsonBytes,EvidenceError} from '../src/artifacts.mjs';
export const VERSION='N05-M07-S06-LIVE-WORKER-0.1';
export const closed=(v,keys)=>v&&typeof v==='object'&&!Array.isArray(v)&&equal(Object.keys(v).sort(),[...keys].sort());
export const tupleHash=tuple=>sha256(jsonBytes(tuple));
export function jobTuple(options,binding){return structuredClone({directory:binding.directory,execution_mode:binding.execution_mode,batch_id:options.batchId,plan_sha256:binding.plan_sha256,base_plan_sha256:binding.base_plan_sha256,candidate_sha256:binding.candidate_sha256,request:binding.request,control:binding.control,permission:binding.permission,local_check:binding.local_check,environment:options.environmentEvidenceRef??null,probe:options.probeOnly===true});}
export function inspectJob(job){
 if(!closed(job,['schema_version','generation','checkpoint','inspection_kind','tuple','tuple_sha256'])||job.schema_version!==VERSION||!Number.isSafeInteger(job.generation)||job.generation<1||typeof job.checkpoint!=='string'||!job.checkpoint||!['required','periodic'].includes(job.inspection_kind)||(job.inspection_kind==='periodic')!==(job.checkpoint==='inflight')||job.tuple_sha256!==tupleHash(job.tuple)||typeof job.tuple.probe!=='boolean'||!closed(job.tuple,['directory','execution_mode','batch_id','plan_sha256','base_plan_sha256','candidate_sha256','request','control','permission','local_check','environment','probe']))throw new EvidenceError('Malformed immutable verification job');
 return job;
}
export function optionsFromTuple(t){return {directory:t.directory,executionMode:t.execution_mode,batchId:t.batch_id,controlFile:t.control.record_ref,requestRef:t.request,authorizationRef:t.permission,localCheckRef:t.local_check,environmentEvidenceRef:t.environment,probeOnly:t.probe};}
