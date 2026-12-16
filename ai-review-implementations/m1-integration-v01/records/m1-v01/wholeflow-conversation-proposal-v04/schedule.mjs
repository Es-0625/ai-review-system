import assert from 'node:assert/strict';
import {checkLedger} from '../wholeflow-proposal-v01/reply-ledger.mjs';
import {readArtifact,jsonBytes,sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
const clone=structuredClone;

// Evaluation events are frozen before an attempt. Product inputs never include
// a future event or evaluator expectation. No event retries a failed output.
export function freezeSchedule({plan,ledger,store,roots}){
 const saved=clone(plan??{schema_version:'M1-CONVERSATION-SCHEDULE-0.1',events:[],checkpoints:[]});
 assert.equal(saved.schema_version,'M1-CONVERSATION-SCHEDULE-0.1');
 assert.ok(Array.isArray(saved.events)&&Array.isArray(saved.checkpoints));
 const ids=new Set(),sources=new Set([...ledger.initial_sources,...ledger.answer_ledger.map(a=>a.source)].map(s=>s.id));
 const validCheckpoints=new Set(['initial',...ledger.answer_ledger.map(a=>'after-'+a.answer_id)]);
 for(const e of saved.events){
  assert.ok(e&&typeof e.event_id==='string'&&e.event_id&&!ids.has(e.event_id));ids.add(e.event_id);
  assert.ok(validCheckpoints.has(e.after_checkpoint),'Event must follow an earlier existing checkpoint');
  assert.ok(['user_change','resume'].includes(e.kind));assert.equal(e.requires_previous_accepted,true);
  const s=e.source;assert.ok(s&&s.kind==='user_message'&&s.synthetic===true&&typeof s.locator==='string'&&s.locator);
  assert.ok(typeof s.id==='string'&&s.id&&!sources.has(s.id));sources.add(s.id);
  assert.ok(Array.isArray(s.lines)&&s.lines.length&&new Set(s.lines.map(l=>l.n)).size===s.lines.length);
  assert.ok(s.lines.every(l=>Number.isSafeInteger(l.n)&&l.n>0&&typeof l.text==='string'&&l.text.trim()));
  validCheckpoints.add('after-'+e.event_id);
 }
 assert.equal(new Set(saved.events.map(e=>e.after_checkpoint)).size,saved.events.length,'Ambiguous simultaneous scripted events');
 assert.equal(new Set(saved.checkpoints.map(c=>c.id)).size,saved.checkpoints.length);
 for(const c of saved.checkpoints){assert.ok(validCheckpoints.has(c.id));assert.ok(Array.isArray(c.mandatory_semantics)&&Array.isArray(c.baseline_expectations));assert.ok(c.n05_expectations&&typeof c.n05_expectations==='object'&&!Array.isArray(c.n05_expectations));}
 const ref=store.append('conversation-schedule',saved),consumed=[];
 const verify=()=>assert.deepEqual(JSON.parse(readArtifact(ref,{roots})),saved);
 return {ref,verify,getConsumed:()=>[...consumed],
  context(checkpointIds,fallback){verify();const found=checkpointIds.map(id=>saved.checkpoints.find(c=>c.id===id)).filter(Boolean);
   if(!saved.checkpoints.length)return clone(fallback);
   assert.equal(found.length,checkpointIds.length,'Every arrived checkpoint needs frozen evaluator criteria');
   return {mandatorySemantics:found.flatMap(c=>c.mandatory_semantics),baselineExpectations:found.flatMap(c=>c.baseline_expectations),
    n05Expectations:found.at(-1).n05_expectations};},
  next(checkpointIds,{accepted,cancelled=false}){verify();if(!accepted||cancelled)return null;
   const next=saved.events.filter(e=>!consumed.includes(e.event_id)&&checkpointIds.includes(e.after_checkpoint));
   assert.ok(next.length<=1,'Multiple event triggers cannot be silently reordered');return clone(next[0]??null);},
  consume(event){verify();assert.ok(saved.events.some(e=>JSON.stringify(e)===JSON.stringify(event)));assert.ok(!consumed.includes(event.event_id));consumed.push(event.event_id);},
  pending:()=>saved.events.filter(e=>!consumed.includes(e.event_id)).map(e=>e.event_id)};
}

export function phaseLedger(original,sources,previouslySupplied){
 checkLedger(original);assert.equal(new Set(previouslySupplied).size,previouslySupplied.length);
 const seen=[];
 for(const id of previouslySupplied){const a=original.answer_ledger.find(a=>a.answer_id===id);assert.ok(a&&a.requires_answers.every(p=>seen.includes(p)));assert.deepEqual(sources.find(s=>s.id===a.source.id),a.source);seen.push(id);}
 assert.deepEqual(sources.slice(0,original.initial_sources.length),original.initial_sources);
 const result={schema_version:original.schema_version,case_id:original.case_id,
  initial_sources:clone(sources),answer_ledger:original.answer_ledger.filter(a=>!seen.includes(a.answer_id)).map(a=>({...clone(a),requires_answers:a.requires_answers.filter(id=>!seen.includes(id))}))};
 checkLedger(result);return result;
}

export function f01ScriptedInput({outcomeRef,event,nextTurnId,runtime,roots,store}){
 const past=JSON.parse(readArtifact(outcomeRef,{roots}));assert.equal(past.kind,'model_output');
 assert.equal(past.report.adoption.accepted,true);assert.equal(past.report.automatic.status,'passed');
 for(const [field,key] of [['input','input'],['output','output'],['state','state'],['report','modelReport']])assert.deepEqual(past[field],JSON.parse(readArtifact(past.artifacts[key],{roots})));
 assert.notEqual(past.state.effective_status,'cancelled');assert.ok(['user_change','resume'].includes(event.kind));
 if(event.kind==='resume')assert.equal(past.state.effective_status,'on_hold');
 assert.ok(!past.state.used_turn_ids.includes(nextTurnId));assert.ok(!past.input.sources.some(s=>s.id===event.source.id));
 assert.ok(runtime&&typeof runtime==='object');
 const input={contract_version:past.input.contract_version,request_id:past.input.request_id,turn_id:nextTurnId,base_revision:past.state.revision,
  event:{kind:event.kind,source_ids:[event.source.id],reply_to:[]},sources:[...clone(past.input.sources),clone(event.source)],
  previous:{revision:past.state.revision,effective_status:past.state.effective_status,accepted_output:clone(past.state.accepted_output)},
  question_log:clone(past.state.question_log),runtime:clone(runtime)};
 return {input,record:store.append('f01-scripted-input',{schema_version:'M1-F01-SCRIPTED-INPUT-0.1',outcome_ref:outcomeRef,event:clone(event),input_sha256:sha256(jsonBytes(input)),new_model_call_allowed:false,user_final:'not_run',approval_expanded:false})};
}
