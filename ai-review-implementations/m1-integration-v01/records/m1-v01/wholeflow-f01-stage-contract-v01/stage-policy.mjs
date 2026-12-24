import fs from 'node:fs';import assert from 'node:assert/strict';import crypto from 'node:crypto';import {isDeepStrictEqual} from 'node:util';
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const freeze=v=>{if(v&&typeof v==='object'){Object.values(v).forEach(freeze);Object.freeze(v);}return v;};
const policyBytes=fs.readFileSync(new URL('./stage-policy.json',import.meta.url));
export const STAGE_POLICY=freeze(JSON.parse(policyBytes));
export const STAGE_POLICY_SHA256=digest(policyBytes);
export const STAGE_VALUES=Object.freeze(Object.keys(STAGE_POLICY.stages));
export const stageLabel=value=>STAGE_POLICY.stages[value]?.label??'단계 확인 불가';
export function renderStageRules(){return [`[공통 단계 규칙 — ${STAGE_POLICY.policy_id}]`,...STAGE_VALUES.map(v=>`${v}: ${stageLabel(v)} — ${STAGE_POLICY.stages[v].definition}`),...STAGE_POLICY.rules,`[공통 단계 규칙 끝 — ${STAGE_POLICY.policy_id}]`].join('\n');}
export function unknownStageErrors(unknown,summary){
 const issues=[];
 if(unknown.requirement_stage==='current_result'&&STAGE_POLICY.current_requires_affects&&!unknown.affects.length)issues.push(`${unknown.id}: current_result affects empty`);
 if(unknown.requirement_stage==='later_review'&&!unknown.affects.length){
  if(STAGE_POLICY.detached_later_requires_empty_summary_ids&&unknown.summary_ids.length)issues.push(`${unknown.id}: empty later affects requires empty summary_ids`);
  if(STAGE_POLICY.detached_later_requires_refs&&!unknown.refs.length)issues.push(`${unknown.id}: empty later affects requires actual context refs`);
 }
 for(const id of unknown.summary_ids)if(!unknown.affects.some(field=>summary[field].some(item=>item.id===id)))issues.push(`${unknown.id}: summary ${id} is outside declared affects`);
 return issues;
}
export function c03StageErrors(output){
 const c03=output.completion.find(c=>c.id==='F01-C03');
 return STAGE_POLICY.forbid_later_direct_c03?(c03?.unknown_ids??[]).filter(id=>output.unknowns.some(u=>u.id===id&&u.requirement_stage==='later_review')).map(id=>`F01-C03 cannot directly reference later_review ${id}`):[];
}
export function assertStageReviewRequest(request){
 assert.equal(request.schema_version,'F01-STAGE-MEANING-0.1','Stage meaning request version mismatch');
 assert.equal(request.phase,'semantic');assert.equal(request.user_final_status,'not_run');
 assert.deepEqual(request.stage_policy,{policy_id:STAGE_POLICY.policy_id,sha256:STAGE_POLICY_SHA256},'Stage policy digest mismatch');
 assert.deepEqual(request.current_checkpoint,{mandatory_semantics:[]},'Checker expectations cannot be model-visible');
 for(const kind of ['input','output']){
  const bytes=Buffer.from(request[`${kind}_bytes_base64`]??'','base64');
  assert.equal(bytes.toString('base64'),request[`${kind}_bytes_base64`],'Noncanonical reviewed bytes');
  assert.equal(digest(bytes),request[`${kind}_sha256`],`Exact ${kind} hash mismatch`);
  assert.ok(isDeepStrictEqual(JSON.parse(bytes),request[kind]),`Exact ${kind} object differs`);
  assert.equal(request[kind].contract_version,STAGE_POLICY.contract_version);
 }
 const ruleBytes=fs.readFileSync(new URL('./prompts/meaning.txt',import.meta.url));
 assert.equal(request.review_rules.sha256,digest(ruleBytes),'Stage meaning rules digest mismatch');
 assert.equal(request.review_rules.text,ruleBytes.toString('utf8'),'Stage meaning rules text mismatch');
 assert.ok(request.review_rules.text.includes(renderStageRules()),'Shared stage rules absent');
}
