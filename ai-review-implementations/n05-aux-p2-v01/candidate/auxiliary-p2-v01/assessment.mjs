import {isDeepStrictEqual as same} from 'node:util';

// Pure external expectation check. It never overwrites collection/native states.
export function assessCase(c,expected,collected,caseResult){
 const errors=[],need=(ok,code)=>{if(!ok)errors.push(code);};
 const settled=collected.job?.owned_tree_observation_complete===true&&collected.job.quiescent===true&&collected.job.active_processes===0;
 need(collected.status===expected.expected_collection_status,'P2_COLLECTION_EXPECTATION');
 need(same(collected.counts,expected.expected_native),'P2_NATIVE_EXPECTATION');
 need(settled&&collected.job?.root_exit_code===0&&collected.job?.interventions?.length===0&&collected.job?.total_processes===expected.expected_job_processes,'P2_OWNED_JOB_EXPECTATION');
 const codes=[...new Set(collected.errors?.map(e=>e.code)??[])];
 need(codes.every(code=>expected.allowed_collection_errors.includes(code))&&expected.required_collection_errors.every(code=>codes.includes(code)),'P2_UNEXPECTED_COLLECTION_ERROR');
 need(caseResult?.case_id===c.id&&caseResult.run_id===collected.bindings?.run_id&&caseResult.shard_id===collected.shard_id&&caseResult.owner_pid===collected.files?.[0]?.host_pid&&caseResult.host_assertions==='passed'&&caseResult.actual_model_calls===0,'P2_HOST_RESULT_BINDING');
 if(c.id==='R05')need(caseResult?.child_pid===null&&caseResult?.spawn_error==='ENOENT','P2_SPAWN_FAILURE_EXPECTATION');
 else need(Number.isSafeInteger(caseResult?.child_pid)&&collected.job?.processes?.some(p=>p.pid===caseResult.child_pid),'P2_CHILD_JOB_LINK');
 need(collected.auxiliary_evidence?.length===expected.expected_auxiliary_assessments,'P2_AUXILIARY_COUNT');
 if(c.registered){
  const a=collected.auxiliary_evidence?.[0];
  need(a?.case_id===c.id&&a.evidence_status===expected.expected_collection_status,'P2_AUXILIARY_STATUS');
  if(c.id!=='R07')need(a?.fixture_expectation==='matched','P2_AUXILIARY_FIXTURE_EXPECTATION');
  else need(a?.fixture_expectation==='unverified'&&a?.functional.status==='unverified','P2_INCOMPLETE_NOT_PROMOTED');
 }
 if(expected.expected_fake_dispatches!==undefined){
  need(caseResult?.transport?.turn_start_dispatch_count===expected.expected_fake_dispatches&&caseResult?.transport?.status===expected.expected_transport_status,'P2_DISPATCH_OR_TRANSPORT_EXPECTATION');
  if(c.id==='R04')need(caseResult?.fake_dispatch_receipt?.pid===caseResult.child_pid&&caseResult.fake_dispatch_receipt.dispatches===1&&caseResult.fake_dispatch_receipt.actual_model_calls===0,'P2_FAKE_RECEIPT_LINK');
 }
 return {case_id:c.id,status:errors.length?'failed':'passed',outer_expectation:errors.length?'mismatched':'matched',collection_status:collected.status,native_counts:collected.counts??null,safety:settled?'settled':'unverified',errors,collection_errors:codes,actual_model_calls:0,full_proof_issued:false};
}
