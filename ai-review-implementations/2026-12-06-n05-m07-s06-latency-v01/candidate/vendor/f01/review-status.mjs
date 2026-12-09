import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {sha256} from './artifacts.mjs';
import {validateReview} from './review-record.mjs';

export const REVIEW_STATUS_VERSION='F01-REVIEW-STATUS-0.1';
const parse=b=>JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(b));
const nonempty=v=>typeof v==='string'&&v.trim().length>0;
export function unreviewedStatus(report) {
  return {schema_version:REVIEW_STATUS_VERSION,
    subject:report?.profile==='model_output'?{request_id:report.request_id,turn_id:report.turn_id,input_sha256:report.input_sha256,output_sha256:report.output_sha256}:null,
    ai:{status:'not_run',request_record:null,response_record:null,reason:'No bound AI review records supplied.'},
    user_final:{status:'not_run',record_ref:null,reason:'This evaluator has not collected a user-final confirmation record.'}};
}
async function recorded(descriptor) {
  assert.ok(descriptor&&nonempty(descriptor.record_ref)&&/^[a-f0-9]{64}$/.test(descriptor.sha256??''),'AI review record descriptor missing or invalid');
  const raw=await readFile(descriptor.record_ref);
  assert.equal(sha256(raw),descriptor.sha256,'AI review record SHA-256 mismatch');
  if(descriptor.bytes!==undefined)assert.equal(raw.length,descriptor.bytes,'AI review record byte length mismatch');
  return parse(raw);
}
/** Derive presentation state from persisted review bytes, never from a reviewer label. */
export async function inspectReviewEvidence({report,inputBytes,outputBytes}) {
  const status=unreviewedStatus(report),evidence=report?.review_evidence;
  if(evidence===undefined)return status;
  status.ai.status='unavailable';
  status.ai.request_record=structuredClone(evidence?.request_record??null);
  status.ai.response_record=structuredClone(evidence?.response_record??null);
  try {
    assert.equal(report.profile,'model_output','AI review must bind a model-output report');
    const request=await recorded(evidence?.request_record);
    assert.equal(request.phase,'semantic','Reply routing review is not a model semantic review');
    assert.equal(request.turn_id,report.turn_id,'AI review turn mismatch');
    for(const kind of ['input','output']) {
      const encoded=request[`${kind}_bytes_base64`];
      assert.ok(typeof encoded==='string'&&encoded.length,'Exact reviewed bytes required');
      const raw=Buffer.from(encoded,'base64');
      assert.equal(raw.toString('base64'),encoded,'Noncanonical reviewed bytes encoding');
      assert.equal(sha256(raw),report[`${kind}_sha256`],`Reviewed ${kind} bytes differ from report`);
      assert.equal(request[`${kind}_sha256`],report[`${kind}_sha256`],`AI ${kind} hash mismatch`);
      const supplied=kind==='input'?inputBytes:outputBytes;
      if(supplied!==undefined)assert.deepEqual(raw,Buffer.from(supplied),`Reviewed ${kind} bytes differ from current artifact`);
      assert.deepEqual(parse(raw),request[kind],`AI ${kind} object differs from exact bytes`);
      for(const key of ['request_id','turn_id','base_revision','contract_version'])assert.equal(request[kind][key],report[key],`AI ${kind} ${key} mismatch`);
    }
    const response=await recorded(evidence?.response_record);
    const validated=validateReview(request,response);
    status.ai.status=validated.ai_result;
    status.ai.reason='Persisted request/response hashes, exact input/output bytes and eight review rows checked; AI judgment remains provisional.';
  } catch(error) {
    status.ai.status='unavailable';status.ai.reason=String(error?.message??error);
  }
  return status;
}
export const reviewBlocks=review=>['violation','undetermined','unavailable'].includes(review?.ai?.status);
const AI_LABELS={not_run:'미실시',provisionally_aligned:'잠정 일치',violation:'위반 발견',undetermined:'판단 유보',unavailable:'기록 확인 불가'};
export function reviewDisplayLines(review) {
  const value=review??unreviewedStatus();
  return [`AI 잠정 대조: ${AI_LABELS[value.ai?.status]??AI_LABELS.unavailable}`,
    '사용자 최종 확인: 미실시',
    'AI 대조 결과는 잠정 판단이며, 사용자 최종 확인을 대신하지 않습니다.'];
}
