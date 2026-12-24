import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import crypto from 'node:crypto';
export const W=path.resolve(import.meta.dirname,'../../../../../..');
export const H=path.join(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v19');
export const jsonBytes=v=>Buffer.from(JSON.stringify(v,null,2)+'\n');
export const hash=v=>crypto.createHash('sha256').update(v).digest('hex');
export const readRef=r=>{const b=fs.readFileSync(r.record_ref);assert.equal(b.length,r.bytes);assert.equal(hash(b),r.sha256);return JSON.parse(b);};
export function original(){
 const c=JSON.parse(fs.readFileSync(path.join(H,'development-context-v01.json'),'utf8'));
 return {input:readRef(c.source_input),output:readRef(c.source_output),runtimeSnapshot:readRef(c.runtime_before).observed,state:readRef(c.meaning_request).state,context:c};
}
export function development(){
 const p=original();p.output=readRef(p.context.prior_example);p.input.contract_version=p.output.contract_version='F01-CONTRACT-0.4';
 // N001's stage is a development assumption, not an extension of the scoped confirmation.
 p.output.unknowns[0].requirement_stage='current_result';p.output.unknowns[1].requirement_stage='later_review';return p;
}
export function check(validator,p){return validator({inputBytes:jsonBytes(p.input),outputBytes:jsonBytes(p.output),runtimeSnapshot:p.runtimeSnapshot,state:p.state});}
export function syntheticReady(){
 const p=development(),r={source_id:'TEST-U01',line_start:1,line_end:1};
 p.input.request_id=p.output.request_id='LOCAL-STAGE-READY';p.input.sources=[{id:r.source_id,kind:'user_message',synthetic:true,locator:'fixture://stage-local',lines:[{n:1,text:'Classify synthetic notes, explain the selection and limits; later verify an external example. This is test data.'}]}];p.input.event.source_ids=[r.source_id];
 p.output.scope={status:'supported',reason:'Authored local fixture.',refs:[r]};
 p.output.summary=Object.fromEntries(Object.keys(p.output.summary).map(k=>[k,[]]));
 for(const [i,k]of ['goal','expected_result','scope_in','done_criteria'].entries())p.output.summary[k]=[{id:'S'+i,text:'Synthetic '+k,basis:'user_explicit',critical:true,refs:[r],confirmation_refs:[]}];
 p.output.unknowns=[{id:'N001',kind:'fact_check',description:'Later external example check.',status:'open',blocking:false,requirement_stage:'later_review',affects:[],summary_ids:[],impact:'The later review will verify the example; current note classification remains defined.',refs:[r],depends_on:[],resolution:{method:'research_later',detail:'Verify when the later review begins.'},resolved_by:[]}];
 p.output.completion=Array.from({length:6},(_,i)=>({id:'F01-C0'+(i+1),result:'met',reason:'Synthetic satisfied criterion.',refs:[r],unknown_ids:i===4?['N001']:[]}));
 p.output.decision={status:'ready_for_review',reason_code:'understanding_sufficient',reason:'Synthetic ready boundary.',refs:[r],unknown_ids:[]};p.output.questions=[];
 p.output.next_action={type:'handoff',target_ids:[],resume_condition:null};p.output.change_notes=[];
 p.state={...p.state,request_id:p.input.request_id};return p;
}
export function following(p){
 const next=structuredClone(p);next.input.turn_id=next.output.turn_id='T002';next.input.base_revision=next.output.base_revision=1;
 next.input.previous={revision:1,effective_status:p.output.decision.status,accepted_output:structuredClone(p.output)};
 next.input.event={kind:'user_change',source_ids:['NEW-USER'],reply_to:[]};next.input.sources.push({id:'NEW-USER',kind:'user_message',synthetic:true,locator:'fixture://new-stage',lines:[{n:1,text:'New explicit evidence for the changed requirement.'}]});
 next.state={...p.state,revision:1,effective_status:p.output.decision.status,accepted_output:structuredClone(p.output),question_log:[],delivery_records:[],used_turn_ids:['T001']};return next;
}
export function meaningRows(request,violation=null){
 return {slot_id:request.slot_id,turn_id:request.turn_id,event_number:request.event_number,input_sha256:request.input_sha256,output_sha256:request.output_sha256,
  ai_rows:Array.from({length:8},(_,i)=>({criterion_id:'M0'+(i+1),expected_item_ids:[],source_refs:[{source_id:request.input.sources[0].id,line_start:1,line_end:1}],output_refs:[i===2?'/unknowns/0/requirement_stage':'/decision/status'],ai_result:violation==='M0'+(i+1)?'violation':'provisionally_aligned',reason:'Hand-authored local plumbing response; not an actual AI meaning judgment.',user_final_status:'not_run'}))};
}
