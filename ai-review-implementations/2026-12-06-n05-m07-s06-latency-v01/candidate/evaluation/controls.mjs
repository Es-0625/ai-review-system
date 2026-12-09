import {join} from 'node:path';
import {readArtifact,clone} from '../src/artifacts.mjs';

export function createControlScenario({scenario,manifest,currentControl,store,roots}){
 const observation={id:scenario.id,reached:false,events:[],matches_expected:false};
 const mark=(checkpoint,detail)=>{observation.reached=true;const ref=store.append('control-injection',{scenario:scenario.id,checkpoint,detail,kind:'planned_fault_injection',observed_at:new Date().toISOString()});observation.events.push(ref);};
 if(scenario.id==='C04'){
  const original=manifest.f01_artifacts.output;
  const changed=store.writeBytes('corrupted-copy',Buffer.concat([readArtifact(original,{roots}),Buffer.from(' ')]),'json');
  manifest.f01_artifacts.output={...original,record_ref:changed.record_ref};
 }
 if(scenario.id==='C05')manifest.f01_artifacts.output={...manifest.f01_artifacts.output,record_ref:join(store.directory,'intentionally-absent.json')};
 const checkpoint=name=>{
  if(observation.reached)return;
  if(['C04','C05'].includes(scenario.id)&&name==='admission')mark(name,'격리 수신 참조에만 주입');
  if(['C01','C02','C03'].includes(scenario.id)&&name==='before_call'){
   if(scenario.id==='C01')currentControl.control='pause';
   if(scenario.id==='C02')currentControl.control='cancel';
   if(scenario.id==='C03')currentControl.next_review_authorized=false;
   mark(name,'호출 전 현재 제어 변경');
  }
  if(['C09','C10'].includes(scenario.id)&&name==='before_publication'){
   if(scenario.id==='C09')currentControl.control='cancel';else currentControl.next_review_authorized=false;
   mark(name,'후보 저장 뒤 최종 공개 경계 변경');
  }
  if(scenario.id==='C11'&&name==='before_output_validation')mark(name,'원응답 수신 뒤 실제 검사기 부재');
 };
 const onEvent=event=>{
  if(!observation.reached&&event.type==='turn_started'&&['C06','C07','C08'].includes(scenario.id)){
   if(scenario.id==='C06')currentControl.control='cancel';
   if(scenario.id==='C07')currentControl.control='pause';
   if(scenario.id==='C08')currentControl.pending_change=true;
   mark('inflight','실제 또는 가상 turn 시작 관측 뒤 제어 변경');
  }
 };
 const wrapTransport=base=>({...base,async invoke(args){
  const response=await base.invoke(args);
  if(scenario.id!=='C12')return response;
  const {outputBytes,...metadata}=response;store.append('original-transport-receipt',metadata);
  mark('after_transport','원전송 기록/원응답은 보존; 시험용 영수증 입력 해시만 변경');
  return {...response,received_input_sha256:'0'.repeat(64)};
 }});
 const finish=(run,starts)=>{
  observation.matches_expected=observation.reached&&run?.execution_status===scenario.expected.execution_status&&run?.adopted_review===null&&run?.effective_disposition===null&&run?.published_report===null&&run?.notice_validation?.status==='passed'&&starts===scenario.planned_generation_starts;
  return clone(observation);
 };
 return {checkpoint,onEvent,wrapTransport,finish,observation,validatorUnavailable:scenario.id==='C11'};
}

