import {mkdirSync,readFileSync,writeFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {ArtifactStore,readArtifact,jsonBytes,sha256} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
export const W=resolve(import.meta.dirname,'../../../../../..');
export const read=(ref,roots)=>JSON.parse(readArtifact(ref,{roots}));
export function actualD13(){
 const h=join(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v17');
 const result=JSON.parse(readFileSync(join(h,'terminal-result-v01.json'),'utf8'));
 return {validationRef:result.actual_slots.find(s=>s.slot==='D13-R1-candidate').validation,roots:[W]};
}
export function fixture(name,options={}){
 const base=process.env.M1_DIAGNOSTIC_TEST_DIR;
 if(!base)throw new Error('Explicit new test directory required');
 const directory=join(base,name);mkdirSync(directory);
 const store=new ArtifactStore(directory),roots=[directory];
 const input={sources:[{id:'S1',lines:[{n:1,text:'가상 상태 판단 요청'}]}]};
 const output={summary:{expected_result:[{text:'현재 상태 판단'}]},unknowns:[{id:'N2',impact:'후속 검토 기준'}],decision:{status:'on_hold'},questions:[]};
 const inputRef=store.append('input',input),outputRef=store.append('output',output);
 const request={slot_id:'SYNTHETIC-R1-candidate',turn_id:'T001',event_number:1,input_sha256:inputRef.sha256,output_sha256:outputRef.sha256,input,output,phase:'initial',current_checkpoint:{mandatory_semantics:[]}};
 const aiRows=Array.from({length:8},(_,i)=>({criterion_id:'M0'+(i+1),expected_item_ids:[],source_refs:[{source_id:'S1',line_start:1,line_end:1}],output_refs:['/unknowns/0/impact'],ai_result:[2,4].includes(i)?'violation':'provisionally_aligned',reason:'합성 검사 이유 '+(i+1),user_final_status:'not_run'}));
 if(options.aiApproved)aiRows[0].user_final_status='approved';
 if(options.allAligned)aiRows.forEach(r=>r.ai_result='provisionally_aligned');
 if(options.requestMismatch)request.output={...output,questions:[{text:'다른 원출력'}]};
 const requestRef=store.append('meaning-request',request);
 const response={slot_id:request.slot_id,turn_id:request.turn_id,event_number:1,input_sha256:request.input_sha256,output_sha256:request.output_sha256,ai_rows:aiRows};
 const responseRef=store.append('meaning-response',response);
 const findings=aiRows.filter(r=>r.ai_result==='violation').map(r=>({id:r.criterion_id,result:'failed',refs:r.source_refs,detail:r.reason}));
 if(options.findingMismatch)findings[0].detail='다르게 바뀐 이유';
 const automatic={status:options.structural?'failed':'passed',checks:Array.from({length:16},(_,i)=>({id:'V'+String(i+1).padStart(2,'0'),result:options.structural&&i===0?'failed':[12,14,15].includes(i)?'not_applicable':'passed',detail:'합성 구조 검사 '+(i+1)}))};
 const modelReport={profile:'model_output',input_sha256:inputRef.sha256,output_sha256:outputRef.sha256,automatic,semantic:{status:options.structural?'not_run':'failed',findings:options.structural?[]:findings},adoption:{accepted:options.adopted??false}};
 const checkerRef=store.append('checker',{checker_ran:true,returned_report:modelReport,error:null});
 if(options.runtimeEnriched){modelReport.automatic=structuredClone(modelReport.automatic);for(let i=12;i<16;i++)modelReport.automatic.checks[i]={...modelReport.automatic.checks[i],result:'passed',detail:'합성 실행 연결 검사 '+(i+1)};}
 if(options.coreChanged){modelReport.automatic=structuredClone(modelReport.automatic);modelReport.automatic.checks[0].detail='허용하지 않은 핵심 검사 변경';}
 const modelReportRef=store.append('model-report',modelReport);
 const meaning={schema_version:'M1-F01-MEANING-RESULT-0.1',status:options.meaningFailed?'failed':'passed',ai_status:'violation',automatic_status:automatic.status,response_evidence_adopted:true,input_ref:inputRef,output_ref:outputRef,request_ref:requestRef,raw_ref:responseRef,user_final:'not_run',approval_expanded:false};
 const meaningRef=store.append('meaning',meaning);
 const notice={reason_code:options.cancelled?'user_cancelled':'validation_failed',handoff_eligible:options.handoff??false,new_model_call:false};
 const noticeRef=store.append('notice',notice);
 const outcome={kind:'control_notice',input,output,notice,modelReport,artifacts:{input:inputRef,output:outputRef,checkerObservation:checkerRef,modelReport:modelReportRef,notice:noticeRef}};
 if(options.missingChecker)delete outcome.artifacts.checkerObservation;
 const outcomeRef=store.append('outcome',outcome);
 const monitorRef=store.append('monitor',{schema_version:'M1-MONITORED-F01-TURN-0.1',outcome_ref:outcomeRef,meaning_artifact:options.missingMeaning||options.structural?null:meaningRef,monitor_disposed:true,monitor_interrupted:options.interrupted??false,user_final:'not_run',approval_expanded:false});
 const conversation={schema_version:'M1-CONVERSATION-0.2',arm:'candidate',terminal_reason:'validation_failed',turns:[{outcome_ref:outcomeRef,monitor_ref:monitorRef}],routes:[],reviews:[],protocol_error:null,user_final:'not_run',approval_expanded:false};
 const conversationRef=store.append('conversation',conversation);
 const observation={observation_status:'invalid',quality_status:'not_run',product_adoption:'not_run',next_independent_case:{allowed:false,reason:'Observation/control/policy evidence incomplete or invalid'},errors:[{code:'ERR_ASSERTION',message:'control_notice != model_output'}],audit:{status:'passed'},user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false};
 if(options.boundary==='normal_hold'){observation.observation_status='valid';observation.next_independent_case.allowed=true;observation.errors=[];}
 if(options.boundary==='final_quality'){observation.observation_status='valid';observation.quality_status='violation';observation.next_independent_case.allowed=true;observation.errors=[];}
 if(options.boundary==='routing_hold'){observation.observation_status='unavailable';observation.next_independent_case.allowed=true;observation.errors=[];}
 const validationRef=store.append('slot-validation',{slot:{slot_id:request.slot_id,arm:'candidate'},conversation:conversationRef,validity:{status:observation.observation_status,observation}});
 if(options.tamper)writeFileSync(outputRef.record_ref,'changed',{encoding:'utf8'});
 return {validationRef,roots,directory,observation,refs:{inputRef,outputRef,requestRef,responseRef,checkerRef,meaningRef,noticeRef,outcomeRef,monitorRef,conversationRef},store};
}
