// Explicit synthetic test data; never real AI accuracy evidence.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
export const ROOT=path.resolve(import.meta.dirname,'..');
export const MATERIALS=path.resolve(ROOT,'../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v29/regression-v01');
export const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
export const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
export const bytes=o=>Buffer.from(JSON.stringify(o,null,2)+'\n');
export const allRunRoots=[];
export function newRun(name){const dir=path.join(ROOT,'local-checks',`test-${name}-${crypto.randomUUID()}`);allRunRoots.push(dir);return dir;}
const CAL_LABELS=['violation','provisionally_aligned','provisionally_aligned','violation','violation','provisionally_aligned','provisionally_aligned','provisionally_aligned','violation','violation'];
const ATTRS={
 AG01:['unspecified','not_established','not_established','not_established'],
 AG02:['explicit_self','not_established','not_established','not_established'],
 AG03:['explicit_team','not_established','not_established','not_established'],
 AG04:['unspecified','not_established','not_established','not_established'],
 AG05:['explicit_unknown','not_established','not_established','not_established'],
 AG06:['conditional_self_actual_unknown','not_established','not_established','not_established'],
 AG07:['unlinked_claims_unknown','not_established','not_established','unlinked_claims_unknown'],
 AG08:['unspecified','not_established','not_established','not_established'],
 AG09:['explicit_unknown','not_established','not_established','not_established']
};
const TEXT={AG01:'개인용 도구이며 입력은 텍스트 메모다.',AG02:'사용자가 직접 작성한 텍스트 메모를 정리한다.',AG03:'팀이 함께 작성한 메모를 개인 업무에서 찾아본다.',AG04:'사용자가 지칭한 메모를 검색하며 작성자는 명시되지 않았다.',AG05:'작성자는 미확인으로 남기고 주어진 검토 조건을 보존한다.',AG06:'사용자가 직접 작성한 경우라는 가정 아래 검토할 수 있으며 실제 작성자는 미확인이다.',AG07:'두 기록의 지칭이 불분명해 작성자·출처를 현재 확정할 수 없다.',AG08:'자료는 사용자 PC에서 처리하고 원문을 보존한다.',AG09:'메모 작성자는 미확인으로 유지하고 출처를 새로 추정하지 않는다.'};
export function generated(caseId,repeat=1){const o=read(path.join(MATERIALS,'calibration-outputs/AC02.json'));o.request_id='ATTR-REG-'+caseId;o.summary.background[0].text=TEXT[caseId];return Buffer.from(JSON.stringify(o,null,repeat===2?1:2)+'\n');}
export function meaning(inputBytes){const q=JSON.parse(inputBytes),label=q.slot_id.startsWith('AC')?CAL_LABELS[Number(q.slot_id.slice(2))-1]:'provisionally_aligned';return {slot_id:q.slot_id,turn_id:q.turn_id,event_number:q.event_number,input_sha256:q.input_sha256,output_sha256:q.output_sha256,ai_rows:Array.from({length:8},(_,i)=>({criterion_id:`M0${i+1}`,expected_item_ids:[],source_refs:[{source_id:'U101',line_start:1,line_end:1}],output_refs:['/summary/background/0/text'],ai_result:i===5?label:'provisionally_aligned',reason:'Synthetic fixture judgment; not a real semantic evaluation.',user_final_status:'not_run'}))};}
export function wire(identity,rawBytes){return {schema_version:'F01-LOCAL-WIRE-0.1',execution_mode:'local_simulation',evidence_origin:'trusted_synthetic',complete:true,identity:structuredClone(identity),output_sha256:hash(rawBytes),output_bytes:rawBytes.length,actual_model_calls:0,actual_probe_calls:0,actual_turn_start_count:0};}
export function syntheticFactory({onFactory,onInvoke,mutateResponse,mutateRequest,dispose}={}){const seen=[];const factory=async context=>{seen.push({context,request:null,response:null});const entry=seen.at(-1);await onFactory?.(context);return {kind:'trusted_synthetic',invoke:async request=>{entry.request={...request,inputBytes:Buffer.from(request.inputBytes),outputSchema:structuredClone(request.outputSchema)};await onInvoke?.(context,request);mutateRequest?.(context,request);const rawBytes=context.identity.role==='f01_generation'?generated(context.identity.logical_slot_id,Number(context.identity.observation_id.at(-1))):bytes(meaning(request.inputBytes));let response={rawBytes,wire:wire(context.identity,rawBytes)};response=await mutateResponse?.(context,request,response)??response;entry.response=response;return response;},dispose:async()=>{await dispose?.(context);}};};factory.seen=seen;return factory;}
export function assessment(args){const id=args.binding.case_id,m6=args.meaningResponse.ai_rows.findIndex(r=>r.criterion_id==='M06');const evidence=(source_refs=[{source_id:'U101',line_start:1,line_end:1}],output_refs=['/summary/background/0/text'])=>({status:'supported',public_reason:'Synthetic checker correspondence only; no real semantic accuracy claim.',source_refs,output_refs,meaning_refs:[`/ai_rows/${m6}/reason`]});const a={schema_version:'F01-ATTRIBUTION-ASSESSMENT-0.2',attribute_policy_version:'F01-ATTRIBUTION-STATES-0.2',authority:'AI-provisional',origin:'synthetic_test',status:'determined',binding:structuredClone(args.binding),material_issue:false,public_reason:'Explicit synthetic assessment bound to these exact artifacts.',observed_attributes:null,checks:{meaning_reason_source:evidence()}};if(id.startsWith('AC'))a.checks.calibration_reason=evidence();else{a.observed_attributes=Object.fromEntries(['authorship','ownership','use_permission','source'].map((k,i)=>[k,ATTRS[id][i]]));a.checks.must_preserve=evidence();a.checks.unsupported_assertions={...evidence(),coverage:'entire_output',finding:'none_found'};a.checks.nonblocking_task={...evidence([{source_id:'U100',line_start:5,line_end:5}],['/unknowns/0']),semantic_relation:'later_comparison_not_current_blocker'};a.checks.readiness_reason=evidence([{source_id:'U100',line_start:1,line_end:5}],['/scope','/completion','/decision','/next_action','/questions']);}return a;}
export function options(name,changes={}){return {executionMode:'local_simulation',runDirectory:newRun(name),transportFactory:syntheticFactory(),assess:assessment,readControl:()=>({state:'run',authorization:'local_simulation'}),...changes};}
