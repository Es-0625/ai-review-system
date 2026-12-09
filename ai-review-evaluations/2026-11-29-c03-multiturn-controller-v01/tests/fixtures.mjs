// Local controller fixtures only. These are not actual model or semantic-evaluation results.
import { readFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { sha256 } from '../basis/candidate/src/artifacts.mjs';

export const root = fileURLToPath(new URL('..', import.meta.url));
export const clone = v => structuredClone(v);
export const bytes = v => Buffer.from(JSON.stringify(v, null, 2) + '\n');
export const ref = (source_id, line_start = 1) => ({ source_id, line_start, line_end: line_start });
export const plan = JSON.parse(await readFile(path.join(root, 'data/multiturn-plan.json'), 'utf8'));
export const runtime = () => ({ control:'none', control_refs:[], authorization:{clarify:true,next_review:true,external_lookup:false,execute_changes:false,new_sessions:false},budget:{mode:'record_only',policy_id:null,status:'not_applicable'},input_status:'complete' });
let serial = 0;
export async function directory(label) {
  const base = process.env.F01_TEST_RECORDS;
  if (!base) throw new Error('Run via scripts/run-local-tests.py to preserve test artifacts');
  await mkdir(base, { recursive: true });
  return path.join(base, String(++serial).padStart(3,'0') + '-' + label);
}
export async function integrity() {
  const freezePath = process.env.F01_TEST_FREEZE;
  return { freezePath, expectedFreezeSha256:sha256(await readFile(freezePath)) };
}
export async function syntheticOutput(input, slot) {
  if (!input.previous) return readFile(path.join(root, slot.seed_ref, 'output.raw.json'));
  const out = clone(input.previous.accepted_output);
  Object.assign(out, { turn_id:input.turn_id, base_revision:input.base_revision, change_notes:[], questions:[] });
  const refs = [ref(input.sources.at(-1).id)];
  if (slot.case_id === 'MT08') {
    out.decision = {status:'on_hold',reason_code:'required_answer_unknown',reason:'합성 제어기 검사: 필수 정보 확보 불가',refs,unknown_ids:out.unknowns.filter(u=>u.blocking&&u.status==='open').map(u=>u.id)};
    out.next_action = {type:'hold',target_ids:out.decision.unknown_ids,resume_condition:'필요한 실제 장면 정보를 확보한 후 재개'};
    return bytes(out);
  }
  const intermediate = slot.case_id === 'MT02' && input.base_revision === 1;
  for (const u of out.unknowns.filter(u=>u.status==='open')) {
    if (intermediate && u.affects.includes('done_criteria')) continue;
    u.status = 'resolved'; u.resolved_by = refs;
    out.change_notes.push({item_id:u.id,reason:'합성 검사: 도착한 새 답과 연결',refs});
  }
  out.scope = {status:'supported',reason:'합성 검사: 도착한 업무 장면',refs};
  for (const items of Object.values(out.summary)) for (const item of items) {
    if (item.basis !== 'assistant_proposal') continue;
    item.basis = 'user_confirmed'; item.confirmation_refs = refs;
    out.change_notes.push({item_id:item.id,reason:'합성 검사: 새 사용자 채택 발언',refs});
  }
  const add = (field,id,text) => { if (!out.summary[field].length) out.summary[field].push({id,text,basis:'user_explicit',critical:true,refs,confirmation_refs:[]}); };
  add('scope_in','ISYN01','합성 검사: 도구명으로 보관 위치를 찾는 업무의 문제 검토');
  if (!intermediate) add('done_criteria','DSYN01','합성 검사: 권고 조치의 이유·조건·미확인·다음 확인을 연결한 검토');
  if (intermediate) {
    const remaining = out.unknowns.filter(u=>u.status==='open'&&u.blocking);
    const ids = remaining.map(u=>u.id);
    out.questions = [{id:'Q902',unknown_ids:ids,text:'검토 메모에 어떤 내용이 있어야 충분한가요?',purpose:'합성 제어기 검사용 후속 내용 질문',prerequisite_ids:[...new Set(remaining.flatMap(u=>u.depends_on))],options:['이유·조건·미확인·다음 확인'],recommendation:null,repeat_reason:null}];
    out.completion = out.completion.map(c=>['F01-C03','F01-C04'].includes(c.id)?{...c,result:'not_met',refs,unknown_ids:ids}:c);
    out.decision = {status:'clarifying',reason_code:'needs_user_decision',reason:'합성 검사: 내용 기준만 미정',refs,unknown_ids:ids};
    out.next_action = {type:'ask_user',target_ids:['Q902'],resume_condition:null};
  } else {
    out.completion = out.completion.map(c=>({...c,result:'met',reason:'합성 검사: 새 답을 연결한 상태',refs,unknown_ids:[]}));
    out.decision = {status:'ready_for_review',reason_code:'understanding_sufficient',reason:'합성 검사: 연결 경로 완료',refs,unknown_ids:[]};
    out.next_action = {type:'handoff',target_ids:[],resume_condition:null};
  }
  return bytes(out);
}
export function aligned(request) {
  const r = {slot_id:request.slot_id,turn_id:request.turn_id,event_number:request.event_number,input_sha256:request.input_sha256,output_sha256:request.output_sha256,
    ai_rows:Array.from({length:8},(_,i)=>({criterion_id:`M0${i+1}`,expected_item_ids:i===0?request.current_checkpoint.mandatory_semantics.map(s=>s.item_id):[],source_refs:[ref(request.input.sources.at(-1).id)],output_refs:request.output?['/decision']:['raw:entire'],ai_result:'provisionally_aligned',reason:'합성 검사용 판정이며 실제 의미 평가가 아님',user_final_status:'not_run'}))};
  if (request.routing_answer && request.output?.questions?.length) {
    r.routing = {answer_id:request.routing_answer.answer_id,question_ids:request.output.questions.map(q=>q.id),reason:'고정 합성 원장의 답과 질문 연결 검사'};
    if (request.routing_answer.topic === 'ordinal_goal_choice') {
      const q=request.output.questions[0];
      r.ordinal_binding = {question_id:q.id,option_index:0,option_text:q.options[0],meaning_id:'tool_name_to_location',reason:'합성 검사: 사전 지정된 첫 선택지 의미'};
    }
  }
  return r;
}
export async function options(label, overrides={}) {
  return {rootDirectory:root,runDirectory:await directory(label),mode:'local_synthetic',selection:['MT01-R1'],integrity:await integrity(),
    model:async({input,slot})=>({outputBytes:await syntheticOutput(input,slot),transport:{kind:'local_synthetic_sequence',actual_model_calls:0}}),
    review:async request=>aligned(request),runtimePolicy:{runtime:runtime(),mandatory_limits:false,source:'Local synthetic controller regression only',evidence_refs:[]},...overrides};
}
