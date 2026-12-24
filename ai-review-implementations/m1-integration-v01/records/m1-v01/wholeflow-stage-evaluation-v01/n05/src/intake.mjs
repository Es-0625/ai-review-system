import {unknownStageErrors,c03StageErrors} from '../../../wholeflow-f01-stage-contract-v01/stage-policy.mjs';
import {PROFILE,verifyWiringSources} from '../../../wholeflow-f01-n05-stage-wiring-v01/binding.mjs';
import {isDeepStrictEqual as equal} from 'node:util';
import {strictParse,shapeErrors,VERSIONS,CATALOG,SUMMARY_FIELDS} from './contracts.mjs';
import {EvidenceError,clone,row,aggregate,readArtifact,readPath,sha256} from './artifacts.mjs';
import {measureInitialIntake} from '../../../wholeflow-f01-stage-contract-v01/vendor/f01/contract.mjs';
import {inspectReviewEvidence} from '../../../wholeflow-f01-stage-contract-v01/vendor/f01/review-status.mjs';

const admissions=new WeakMap();
const fingerprint=value=>sha256(Buffer.from(JSON.stringify(value)));
const check=(id,errors,refs=[])=>row(id,errors.length?'failed':'passed',errors.join('; ')||'원본 및 해당 필수 관계 확인',refs);
const missing=(id,reason)=>row(id,'not_run',reason,[],true);
const proof=(condition,message)=>{if(!condition)throw new EvidenceError(message);};
export function emptySemantic(reason='해당 N05 결과의 의미 대조/사용자 확인을 수행하지 않았다.'){
 return {ai:{status:'not_run',subject_sha256:null,request_record:null,response_record:null,reason},user_final:{status:'not_run',subject_sha256:null,record:null,reason}};
}
export function inspectControl({manifest,control,roots,executionMode='local_replay'}){
 const refs=[],id='N05-G08';
 const blocked=(reason_code,execution_status,reason,status='failed')=>({row:row(id,status,reason,refs),reason_code,execution_status,control:clone(control??null)});
 if(!control)return blocked('verification_unavailable','on_hold','현재 실행 상태를 관측하지 못함','unavailable');
 const errors=shapeErrors('CurrentControl',control);
 if(errors.length)return blocked('input_invalid','failed',errors.join('; '));
 if(control.control==='cancel')return blocked('user_cancelled','cancelled','현재 취소 요청이 우선한다.');
 if(control.control==='pause')return blocked('user_paused','on_hold','현재 중단 요청이 우선한다.');
 if(control.pending_change||control.revision!==manifest.request_identity.accepted_revision)return blocked('request_changed','on_hold','요청 revision 또는 조건이 변경되었다.');
 if(control.pending_block)return blocked('policy_blocked','on_hold','해소되지 않은 현재 차단이 있다.');
 if(!control.next_review_authorized||!control.authorization_ref)return blocked('authorization_missing','on_hold','현재 revision의 후속 검토 권한 기록이 없다.');
 if(control.input_status!=='complete')return blocked('policy_blocked','on_hold','입력이 완전하지 않거나 접수 범위를 넘는다.');
 try{
  const auth=strictParse(readArtifact(control.authorization_ref,{roots}));refs.push(control.authorization_ref);
  proof(auth.schema_version==='N05-AUTHORIZATION-0.1'&&auth.request_id===manifest.request_identity.request_id&&auth.revision===control.revision&&auth.next_review===true&&auth.mode===executionMode,'권한 기록의 대상/범위가 현재 실행 모드와 일치하지 않음');
  if(executionMode==='live'){
   proof(auth.source==='user_message'&&auth.source_ref,'실제 실행은 현재 사용자 권한 출처가 필요함');
   readArtifact(auth.source_ref,{roots});refs.push(auth.source_ref);
  }
  const b=control.budget;
  if(b.mode==='record_only'){
   proof(b.status==='not_applicable'&&b.policy_ref===null,'record_only는 강제 한도를 발명하지 않는다.');
  }else{
   if(!b.policy_ref)return blocked('policy_blocked','on_hold','강제 정책을 확인할 수 없음','unavailable');
   const policy=strictParse(readArtifact(b.policy_ref,{roots}));refs.push(b.policy_ref);
   proof(policy.request_id===manifest.request_identity.request_id&&policy.revision===control.revision&&policy.mode==='enforced'&&policy.status===b.status,'강제 정책의 실제 관측과 상태 불일치');
   if(b.status!=='available')return blocked('policy_blocked','on_hold','적용 중인 실제 강제 한도가 허용하지 않음');
  }
 }catch(e){return blocked(e.status==='unavailable'?'verification_unavailable':'input_invalid',e.status==='unavailable'?'on_hold':'failed',e.message,e.status??'failed');}
 if(!Number.isFinite(Date.parse(control.observed_at)))return blocked('input_invalid','failed','유효한 관측 시각이 필요함');
 return {row:row(id,'passed','현재 권한·revision·제어·적용 정책 확인',refs),reason_code:null,execution_status:null,control:clone(control)};
}
function reportChecksValid(report,connector){
 const checks=report?.automatic?.checks;
 if(!Array.isArray(checks)||checks.length!==16||new Set(checks.map(x=>x.id)).size!==16)return false;
 const allowed=connector?new Set(['V09','V10']):new Set(['V09','V10','V13','V15','V16']);
 if(report.base_revision===0)allowed.add('V05');
 return report.automatic.status==='passed'&&Array.from({length:16},(_,i)=>'V'+String(i+1).padStart(2,'0')).every(id=>{
  const c=checks.find(x=>x.id===id);return c?.result==='passed'||c?.result==='not_applicable'&&allowed.has(id);
 });
}
function allRefs(v,out=[]){
 if(!v||typeof v!=='object')return out;
 if('source_id' in v&&'line_start' in v)out.push(v);
 else for(const x of Object.values(v))allRefs(x,out);
 return out;
}
function originalRefValid(r,sources){
 const s=sources.find(x=>x.id===r.source_id);
 return s&&Number.isInteger(r.line_start)&&Number.isInteger(r.line_end)&&r.line_start>0&&r.line_end>=r.line_start&&r.line_end-r.line_start+1<=s.lines.length&&Array.from({length:r.line_end-r.line_start+1},(_,i)=>i+r.line_start).every(n=>s.lines.some(l=>l.n===n));
}
export function makeMappings(bundle){
 const {output,input,manifest}=bundle,identity=manifest.request_identity,entries=[];
 const put=(entity,internal_id,original_id,origin_field=null)=>entries.push({entity,internal_id,origin_request_id:identity.request_id,origin_revision:identity.accepted_revision,origin_field,original_id});
 input.sources.forEach((s,i)=>put('source','SRC-'+String(i+1).padStart(4,'0'),s.id));
 let index=0;for(const field of SUMMARY_FIELDS)for(const item of output.summary[field])put('summary','SUM-'+String(++index).padStart(4,'0'),item.id,field);
 output.unknowns.filter(t=>t.status==='open'&&!t.blocking).forEach((t,i)=>put('task','TSK-'+String(i+1).padStart(4,'0'),t.id));
 return entries;
}
export async function receive({manifest,roots,currentControl,executionMode='local_replay'}){
 verifyWiringSources();
 const rows=[],subjects=[],bundle={manifest:clone(manifest)},raw={};
 const initial=shapeErrors('ReceiveInput',manifest);
 rows.push(check('N05-G01',initial));
 if(initial.length){for(let i=2;i<=9;i++)rows.push(missing('N05-G0'+i,'수신 형식 오류로 미실시'));return {rows,subjects,bundle:null,control:null};}
 const control=await inspectControl({manifest,control:currentControl,roots,executionMode});
 try{
  const entries={handoff:manifest.f01_handoff,...manifest.f01_artifacts};
  for(const [k,d] of Object.entries(entries)){raw[k]=readArtifact(d,{roots});bundle[k]=strictParse(raw[k]);subjects.push(d);}
  proof(typeof bundle.acceptance.checker_ref==='string','F01 채택 기록에 실제 checker 연결이 없음');
  const linked=readPath(bundle.acceptance.checker_ref,{roots});bundle.checker=strictParse(linked.bytes);subjects.push(linked.descriptor);bundle.checkerRef=linked.descriptor;
  rows.push(row('N05-G02','passed','F01 원바이트·해시·크기·허용 경로 및 실제 checker 관측을 읽음',subjects));
 }catch(e){
  rows.push(row('N05-G02',e.status??'failed',e.message,subjects));
  for(let i=3;i<=9;i++)rows.push(i===8?control.row:missing('N05-G0'+i,'필수 원본 확보 실패로 미실시'));
  return {rows,subjects,bundle:null,control};
 }
 const {input,output,model_report:report,state,acceptance,handoff,checker}=bundle;
 const ident=manifest.request_identity;
 const g3=[];
 if(input?.contract_version!=='F01-CONTRACT-0.4'||output?.contract_version!=='F01-CONTRACT-0.4'||report?.contract_version!=='F01-CONTRACT-0.4'||handoff?.schema_version!=='F01-HANDOFF-0.2')g3.push('지원 F01 버전 불일치');
 for(const obj of [input,output,report,acceptance])if(obj?.request_id!==ident.request_id||obj?.turn_id!==ident.turn_id)g3.push('요청/turn 불일치');
 if(input?.base_revision!==output?.base_revision||output?.base_revision!==report?.base_revision)g3.push('입력·출력·검사 base_revision 불일치');
 if(state?.request_id!==ident.request_id||state?.revision!==ident.accepted_revision||acceptance?.revision!==ident.accepted_revision||report?.adoption?.accepted_revision!==ident.accepted_revision)g3.push('실제 채택 revision 연결 불일치');
 if(!equal(state?.accepted_output,output))g3.push('상태의 채택 원출력이 다른 자료');
 if(acceptance.input_sha256!==sha256(raw.input)||acceptance.output_sha256!==sha256(raw.output)||report.input_sha256!==sha256(raw.input)||report.output_sha256!==sha256(raw.output))g3.push('원입출력 해시와 검사/채택 불일치');
 if(acceptance.input_ref!==manifest.f01_artifacts.input.record_ref||acceptance.output_ref!==manifest.f01_artifacts.output.record_ref||state.accepted_record_ref!==manifest.f01_artifacts.acceptance.record_ref)g3.push('채택 기록의 정확한 원본 경로 불일치');
 if(!equal(handoff.source,{request_id:ident.request_id,turn_id:ident.turn_id,revision:ident.accepted_revision,input_sha256:report.input_sha256,output_sha256:report.output_sha256,acceptance_record_ref:state.accepted_record_ref}))g3.push('handoff.source 연결 누락 또는 불일치');
 const outputShape=shapeErrors('F01Output',output);g3.push(...outputShape);
 if(handoff.contract_version!==PROFILE.contract_version||handoff.requirement_stage_policy!==PROFILE.policy_id)g3.push('Handoff stage profile mismatch');
 if(!outputShape.length)g3.push(...output.unknowns.flatMap(u=>unknownStageErrors(u,output.summary)),...c03StageErrors(output));
 rows.push(check('N05-G03',g3,subjects));
 const g4=[],returned=checker?.returned_report;
 if(returned?.contract_version!==PROFILE.contract_version)g4.push('Checker contract version mismatch');
 if(report.profile!=='model_output'||!reportChecksValid(report,true)||report.semantic?.status==='failed'||report.adoption?.accepted!==true||report.handoff?.eligible!==true||handoff.eligible!==true||handoff.status!=='prepared')g4.push('실제 F01 검사/채택/인계 조건 미충족');
 if(checker?.checker_ran!==true||!reportChecksValid(returned,false)||returned?.input_sha256!==report.input_sha256||returned?.output_sha256!==report.output_sha256||returned?.request_id!==ident.request_id||returned?.turn_id!==ident.turn_id||returned?.base_revision!==input.base_revision)g4.push('실제 checker 관측의 실행/전체 결과/바이트 결합 불일치');
 rows.push(check('N05-G04',g4,subjects));
 const g5=[];
 const stateNotReady=state.effective_status!=='ready_for_review';
 if(stateNotReady||output.decision?.status!=='ready_for_review')g5.push('F01 상태가 검토 진입 상태가 아님');
 if(output.scope?.status!=='supported'||output.completion?.length!==6||!Array.from({length:6},(_,i)=>'F01-C0'+(i+1)).every(id=>output.completion.filter(c=>c.id===id&&c.result==='met').length===1)||output.unknowns?.some(x=>x.status==='open'&&x.blocking))g5.push('지원 범위·C01–C06·차단 과제 조건 미충족');
 rows.push(check('N05-G05',g5,subjects));
 const tasks=output.unknowns?.filter(t=>t.status==='open'&&!t.blocking)??[];
 const g6=[];
 if(!equal(handoff.summary,output.summary)||!equal(handoff.verification_tasks,tasks))g6.push('인계 요약/비차단 과제 원형 누락 또는 변경');
 if(handoff.actual_downstream_execution!==false)g6.push('F01 준비를 실제 후속 실행으로 잘못 표시');
 if(report.review_status&&!equal(handoff.review_status,report.review_status))g6.push('F01 인계/검사 의미 확인 표시 불일치');
 rows.push(check('N05-G06',g6,subjects));
 try{
  const evidence=report.review_evidence;
  const supplied=manifest.review_evidence;
  if(evidence){
   proof(equal(supplied.ai_request,evidence.request_record)&&equal(supplied.ai_response,evidence.response_record),'F01 AI 확인 자료 연결 불일치');
   for(const d of [evidence.request_record,evidence.response_record]){strictParse(readArtifact(d,{roots}));subjects.push(d);}
  }else proof(supplied.ai_request===null&&supplied.ai_response===null,'선언된 AI 근거가 실제 F01 검사에 연결되지 않음');
  if(supplied.user_final!==null||report.review_status?.user_final?.status&&report.review_status.user_final.status!=='not_run')throw new EvidenceError('현행 F01의 사용자 확인 기록 형식은 별도 호환 확인 필요','unavailable');
  const inspected=await inspectReviewEvidence({report,inputBytes:raw.input,outputBytes:raw.output});
  proof(!report.review_status||equal(inspected,report.review_status),'F01 의미 상태 라벨이 실제 확인 기록과 다름');
  const upstream=emptySemantic('상위 F01 확인 기록 기준이며 N05 확인과 구분한다.');
  upstream.ai={...clone(inspected.ai),subject_sha256:inspected.ai.status==='not_run'?null:report.output_sha256};
  bundle.upstream_review=upstream;
  let status=['not_run','undetermined','unavailable'].includes(inspected.ai.status)?'unavailable':inspected.ai.status==='violation'||report.semantic?.status==='failed'?'failed':'passed';
  rows.push(row('N05-G07',status,inspected.ai.reason,subjects));
 }catch(e){bundle.upstream_review=emptySemantic('상위 의미 확인 불가');rows.push(row('N05-G07',e.status??'failed',e.message,subjects));}
 rows.push(control.row);
 const g9=[];
 try{
  proof(Array.isArray(input.sources)&&input.sources.length>0,'원문 sources 없음');
  for(const s of input.sources){g9.push(...shapeErrors('F01Source',s));if(new Set(s.lines.map(l=>l.n)).size!==s.lines.length)g9.push('원문 행 중복');}
  if(new Set(input.sources.map(s=>s.id)).size!==input.sources.length)g9.push('원문 source ID 중복');
  for(const ref of allRefs(output))if(!originalRefValid(ref,input.sources))g9.push('F01 원문 Ref 연결 불가');
  const summary=SUMMARY_FIELDS.flatMap(f=>output.summary[f]);
  if(new Set(summary.map(s=>s.id)).size!==summary.length)g9.push('요약 원본 ID 중복');
  let initialSources=input.sources;
  if(input.base_revision>0){
   const observed=state.source_observations?.filter(x=>x.event_kind==='new_request');
   if(!observed?.length)throw new EvidenceError('초기 접수 원문 관측이 없어 후속 답변과 분리 재계산 불가','unavailable');
   initialSources=(state.source_history??[]).map(s=>({...s,lines:s.lines.filter(l=>observed.some(o=>o.source_id===s.id&&o.line===l.n))})).filter(s=>s.lines.length);
   if(!initialSources.length)throw new EvidenceError('초기 접수 텍스트 연결 없음','unavailable');
  }
  const measured=measureInitialIntake(initialSources);
  if(measured.documents>5||measured.code_points>12000)g9.push('최초 자료 범위 초과');
  bundle.initial_intake=measured;bundle.mapping=makeMappings(bundle);
  rows.push(check('N05-G09',g9,subjects));
 }catch(e){rows.push(row('N05-G09',e.status??'failed',e.message,subjects));}
 bundle.raw=raw;bundle.subjects=subjects;bundle.control=control;bundle.roots=roots;bundle.execution_mode=executionMode;
 if(stateNotReady)bundle.f01_block={execution_status:state.effective_status==='cancelled'?'cancelled':state.effective_status==='out_of_scope'?'out_of_scope':'on_hold',reason_code:state.effective_status==='cancelled'?'user_cancelled':'f01_not_ready',reason:'현재 F01 상태: '+state.effective_status};
 bundle.gate_rows=clone(rows);
 if(aggregate(rows)==='passed')admissions.set(bundle,fingerprint(bundle));
 return {rows,subjects,bundle,control};
}
export function buildModelInput(bundle,admissionRef){
 verifyWiringSources();
 proof(admissions.has(bundle)&&admissions.get(bundle)===fingerprint(bundle),'An unchanged passed receive bundle is required');
 for(const descriptor of bundle.subjects)readArtifact(descriptor,{roots:bundle.roots});
 const admission=strictParse(readArtifact(admissionRef,{roots:bundle.roots}));
 proof(shapeErrors('CheckRecord',admission).length===0&&admission.schema_version==='N05-CHECK-0.2'&&admission.checks_version===VERSIONS.checks&&admission.status==='passed'&&aggregate(admission.rows)==='passed'&&equal(admission.rows,bundle.gate_rows)&&equal(admission.request_identity,bundle.manifest.request_identity),'Exact passed admission record is required');
 if(admission.phase==='receive'&&admission.checkpoint==='after_receive'){
  proof(equal(admission.subjects,bundle.subjects),'Exact component receive subjects are required');
 }else{
  proof(admission.record_kind==='execution'&&admission.phase==='gate'&&admission.checkpoint==='admission','Whole-flow admission checkpoint is required');
  proof(admission.subjects.length===bundle.subjects.length+2&&equal(admission.subjects.slice(1,-1),bundle.subjects),'Exact whole-flow admission subjects are required');
  const manifest=strictParse(readArtifact(admission.subjects[0],{roots:bundle.roots}));
  const observed=strictParse(readArtifact(admission.subjects.at(-1),{roots:bundle.roots}));
  proof(equal(manifest,bundle.manifest),'Admission manifest differs from received input');
  proof(observed.schema_version==='N05-CONTROL-OBSERVATION-0.1'&&observed.checkpoint==='admission'&&observed.error===null&&observed.mode===bundle.execution_mode&&equal(observed.request_identity,bundle.manifest.request_identity),'Admission control observation binding is invalid');
  const control=inspectControl({manifest,control:observed.control,roots:bundle.roots,executionMode:bundle.execution_mode});
  proof(control.row.status==='passed'&&equal(control.row,admission.rows[7]),'Admission control must match its passed gate row');
 }
 const {manifest,input,output}=bundle,mapping=bundle.mapping??makeMappings(bundle);
 const result={schema_version:'N05-INPUT-0.2',f01_profile:clone(PROFILE),request_identity:clone(manifest.request_identity),versions:clone(VERSIONS),source_binding:{f01_input_sha256:sha256(bundle.raw.input),f01_output_sha256:sha256(bundle.raw.output),gate_record:clone(admissionRef)},upstream_review:clone(bundle.upstream_review),sources:clone(input.sources),source_metadata:mapping.filter(x=>x.entity==='source').map(x=>({internal_source_id:x.internal_id,document_version:null})),accepted_request:clone(output),verification_tasks:output.unknowns.filter(x=>x.status==='open'&&!x.blocking).map((x,i)=>({id:'TSK-'+String(i+1).padStart(4,'0'),original:clone(x)})),source_id_map:clone(mapping),review_catalog:clone(CATALOG)};
 proof(shapeErrors('ModelInput',result).length===0,'Prepared N05 input fails the stage profile schema');return result;
}

