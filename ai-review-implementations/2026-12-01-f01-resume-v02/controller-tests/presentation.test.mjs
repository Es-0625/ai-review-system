import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import path from 'node:path';
import {root,options,aligned,syntheticOutput,bytes} from './fixtures.mjs';
import {runMultiturn,requiredFrozenFiles} from '../controller/session.mjs';
import {loadPlan} from '../controller/plan.mjs';
import {RULES,renderSharedRules} from '../candidate/src/rules.mjs';

test('current controller forwards actual AI record snapshots through to display and prepared handoff',async()=>{
  const s=await runMultiturn(await options('current-presentation'));
  assert.equal(s.totals.completed_paths,1);assert.equal(s.usage.actual_model_calls,0);
  for(const event of s.results[0].events){
    const r=JSON.parse(await readFile(event.result_ref,'utf8'));
    assert.equal(r.report.review_status.ai.status,'provisionally_aligned');assert.equal(r.report.review_status.user_final.status,'not_run');
    assert.match(r.display,/AI 잠정 대조: 잠정 일치/);assert.doesNotMatch(r.display,/의미 정확성은 별도 검토하지 않았습니다/);
    assert.equal(r.presentation_check.status,'passed');
    assert.equal(r.report.review_status.subject.output_sha256,r.artifacts.output.sha256);
  }
  const last=JSON.parse(await readFile(s.results[0].events.at(-1).result_ref,'utf8'));
  assert.equal(last.handoff_packet.eligible,true);assert.equal(last.handoff_packet.actual_downstream_execution,false);
});
for(const issue of ['violation','undetermined','bad-hash','missing-record'])test('controller retains '+issue+' distinctly and blocks onward work',async()=>{
  const opt=await options('presentation-'+issue,{review:async request=>{
    if(issue==='missing-record')throw new Error('Synthetic unavailable reviewer');
    const response=aligned(request);
    if(issue==='bad-hash')response.input_sha256='0'.repeat(64);
    else response.ai_rows[0].ai_result=issue;
    return response;
  }});
  const s=await runMultiturn(opt),r=JSON.parse(await readFile(s.results[0].events[0].result_ref,'utf8'));
  assert.equal(r.modelReport.review_status.ai.status,['bad-hash','missing-record'].includes(issue)?'unavailable':issue);
  assert.equal(r.state.revision,0);assert.equal(r.state.delivery_records.length,0);assert.equal(r.handoff_packet.eligible,false);
  assert.equal(s.results[0].events[1].status,'not_run');
});
test('controller current-task payload preserves fields and does not create another question',async()=>{
  const opt=await options('presentation-task',{model:async({input,slot})=>{
    const output=JSON.parse(await syntheticOutput(input,slot));
    if(input.previous){
      output.unknowns.push({id:'N990',kind:'fact_check',status:'open',blocking:false,description:'합성 예시: 행 중복 여부 미확인',impact:'목표가 정해져 현재 방향은 유지되며 다음 검토의 중복 처리에 영향',affects:['scope_in'],summary_ids:[],refs:[],depends_on:[],resolution:{method:'research_later',detail:'후속 검토에서 제공된 행만 읽어 대조'},resolved_by:[]});
      output.completion.find(c=>c.id==='F01-C05').unknown_ids=['N990'];
    }
    return {outputBytes:bytes(output),transport:{kind:'local_synthetic_sequence',actual_model_calls:0}};
  }});
  const s=await runMultiturn(opt);assert.equal(s.totals.completed_paths,1);
  const r=JSON.parse(await readFile(s.results[0].events.at(-1).result_ref,'utf8'));
  assert.equal(r.output.questions.length,0);assert.equal(r.handoff_packet.verification_tasks[0].id,'N990');
  assert.deepEqual(r.handoff_packet.verification_tasks[0],r.output.unknowns.find(u=>u.id==='N990'));
  assert.match(r.display,/과제 근거\(맥락\): 제공된 근거 없음/);
});
test('prompt, evaluator, freeze and machine policy use the same current additions',async()=>{
  const evaluation=await loadPlan(root),required=requiredFrozenFiles(evaluation),shared=renderSharedRules();
  assert.equal(RULES.rules_version,'F01-RULES-0.7');assert.equal(evaluation.instructions.split(shared).length,2);
  assert.equal(evaluation.reviewRules.text.split(shared).length,2);
  assert.deepEqual(RULES.nonblocking_task_policy.allowed_resolution_methods,['use_provided','research_later','user_decision_later']);
  for(const name of ['review-record','review-status','handoff','presentation','display-text'])assert.ok(required.includes(`candidate/src/${name}.mjs`));
  assert.ok(required.includes('candidate/basis/f01-rules-v07.json'));assert.ok(required.includes('basis/semantic-review-rules-v05.raw.txt'));
  assert.equal(await readFile(path.join(root,'basis/semantic-review-rules-v05.raw.txt'),'utf8'),await readFile(path.join(root,'docs/semantic-review-rules.md'),'utf8'));
});
