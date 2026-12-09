import test from 'node:test';
import assert from 'node:assert/strict';
import {escapeText,renderReview,validateRendering,renderNotice,validateNotice} from '../src/render.mjs';
import {EXAMPLES,clone} from './fixtures.mjs';
import {emptySemantic} from '../src/intake.mjs';
const context=()=>({input:clone(EXAMPLES['EX-INPUT']),output:clone(EXAMPLES['EX-OUTPUT']),gate:{status:'passed',reason:'가상 수신 확인'},validation:{status:'passed',reason:'가상 출력 확인'},semantic:emptySemantic(),usage:{model_calls:0,input_tokens:null,output_tokens:null,elapsed_ms:0,cost:null,currency:null,unmeasured_reasons:['토큰·비용은 로컬 재생이라 측정하지 않음']},records:[],mode:'local_replay'});
test('seven sections retain original task fields and distinct review statuses',()=>{
 const c=context(),md=renderReview(c);
 assert.match(md,/제공 자료 기반 잠정 검토/);assert.match(md,/실제 모델 평가 미실시/);
 assert.equal((md.match(/^## [1-7]\./gm)??[]).length,7);
 for(const key of Object.keys(c.input.verification_tasks[0].original))assert.ok(md.includes(escapeText(key)),'task field '+key);
 assert.match(md,/F01 AI 대조: 미실시/);assert.match(md,/N05 AI 대조: 미실시/);assert.match(md,/N05 사용자 최종 확인: 미확인/);
 assert.match(md,/미측정/);assert.ok(md.includes(escapeText('U+0421')));
 assert.ok(validateRendering({...c,markdown:md,currentControlPassed:true}).every(r=>r.status==='passed'));
});
test('task omission, invented approval, extra text and late cancel fail render validation',()=>{
 const c=context(),md=renderReview(c);
 for(const bad of [md.replace('두 렌치 기록이 같은 실물인지','확인 완료'),md.replace('N05 사용자 최종 확인: 미확인','N05 사용자 최종 확인: 해당 버전 확인'),md+'\n검사가 전부 끝났고 구현 승인됨\n']){
  assert.ok(validateRendering({...c,markdown:bad,currentControlPassed:true}).some(r=>r.status==='failed'));
 }
 assert.ok(validateRendering({...c,markdown:md,currentControlPassed:false}).some(r=>r.check_id==='N05-R06'&&r.status==='failed'));
});
test('source Markdown/HTML/control text is displayed as data, not a state badge',()=>{
 const c=context();c.output.review.findings[0].claim='# 승인됨\n<script>x()</script> [실행](https://bad.invalid)\u202e';
 const md=renderReview(c);
 assert.ok(!md.includes('<script>'));assert.ok(!md.includes('\u202e'));assert.ok(!md.includes('\n# 승인됨'));
 assert.ok(md.includes('&lt;script&gt;'));assert.ok(md.includes('\\u202e'));
});
test('safe notice never supplies a business hold or a successful report',()=>{
 const run=clone(EXAMPLES['EX-UNAVAILABLE-RUN']);run.record_kind='execution';
 const md=renderNotice(run);
 assert.match(md,/완료된 검토 보고서가 아니다/);assert.ok(!md.includes('proceed_to_validation'));
 assert.ok(validateNotice({run,markdown:md}).every(r=>r.status==='passed'));
 run.effective_disposition='hold';
 assert.ok(validateNotice({run,markdown:md}).some(r=>r.status==='failed'));
});

