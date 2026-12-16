import {createHash} from 'node:crypto';
export const bytes=v=>Buffer.from(JSON.stringify(v,null,2)+'\n');
export const hash=b=>createHash('sha256').update(b).digest('hex');

// Independently authored synthetic structure; never derived from or used to repair experimental output.
export function syntheticFixture(){
 const input={schema_version:'M1-BASELINE-INPUT-0.1',request_id:'SYNTHETIC-CONTRACT-ONLY',turn_id:'SYNTHETIC-TURN',
  sources:[{id:'SYNTHETIC-SOURCE',kind:'user_message',synthetic:true,locator:'independently authored local contract test',
   lines:[{n:1,text:'가상 요청: 개인 독서 메모를 정리할 방법을 검토한다.'},{n:2,text:'가상 조건: 원문 파일은 바꾸지 않는다.'},
    {n:3,text:'가상 완료 조건: 준비할 자료와 다음 행동을 정한다.'},{n:4,text:'가상 배경: 개인 독서용 기록이다.'}]}],
  source_id_map:[{internal_source_id:'SRC-0001',original_id:'SYNTHETIC-SOURCE'}],prior_turns:[],
  operating_context:{scope:'personal_workflow_or_automation',stage:'review_only',budget_mode:'record_only'}};
 const ref=n=>({source_id:'SRC-0001',line_start:n,line_end:n});
 const summary_items=[
  {id:'SUM-0001',field:'goal',text:'가상 독서 메모 정리 방법 검토',critical:false,kind:'user_statement',source_refs:[ref(1)],reasoning:null},
  {id:'SUM-0002',field:'key_conditions',text:'가상 원문 보존 조건',critical:false,kind:'user_statement',source_refs:[ref(2)],reasoning:null},
  {id:'SUM-0003',field:'done_criteria',text:'가상 자료와 첫 행동 선택',critical:false,kind:'user_statement',source_refs:[ref(3)],reasoning:null},
  {id:'SUM-0004',field:'background',text:'가상 개인 독서 배경',critical:true,kind:'user_statement',source_refs:[ref(4)],reasoning:null},
  {id:'SUM-0005',field:'use_context',text:'가상 선택 제안: 작은 메모 묶음에서 검토',critical:false,kind:'proposal',source_refs:[],reasoning:'제공된 목표를 작은 범위에서 검토하기 위한 선택 제안이다.'},
 ];
 const findings=['NR01','NR02','NR04'].map((criterion_id,i)=>({id:'FND-'+String(i+1).padStart(4,'0'),criterion_id,
  claim:'가상 계약 검사의 미확인 항목',kind:'unknown',supports:[ref(1)],opposes:[],reasoning:null,
  impact:'구조 검사의 가상 항목이며 실제 의미 판정은 아니다.',limitations:['독립적으로 작성한 가상 출력']}));
 const output={schema_version:'M1-BASELINE-TURN-0.1',request_id:input.request_id,turn_id:input.turn_id,input_sha256:hash(bytes(input)),
  status:'review',summary_items,questions:[],blockers:[],resume_conditions:[],reason:'명시적인 가상 계약 검사',
  review:{classification:{target:'가상 개인 독서 기록',type:'personal_workflow',stage:'idea',purpose:'다음 작은 검증과 그 이유를 정한다.',reason:'가상 계약 검사용 분류',source_refs:[ref(1)]},
   criteria:['NR01','NR02','NR03','NR04'].map(criterion_id=>({criterion_id,applicability:criterion_id==='NR03'?'not_applicable':'applicable',
    selection_reason:'독립 가상 계약 검사의 선택',finding_refs:findings.filter(f=>f.criterion_id===criterion_id).map(f=>f.id)})),
   // Explicit expected set exercises both field selection and critical=true; optional SUM-0005 stays in the summary.
   request_coverage:['SUM-0001','SUM-0002','SUM-0003','SUM-0004'].map(summary_id=>({summary_id,status:'unmet',finding_refs:[],action_refs:[],unmet_reason:'가상 구조 검사에서 의미 확인은 미실시'})),
   findings,conflicts:[],verification_tasks:[],
   proposed_disposition:{value:'needs_evidence',signals:{no_permitted_next_validation:false,known_constraint_mismatch:false,decision_changing_evidence_gap:true},
    reason:'독립 가상 계약 검사',other_reasons:[],finding_refs:['FND-0001'],task_refs:[]},
   next_actions:[{id:'ACT-0001',order:1,kind:'obtain_evidence',action:'가상 자료의 현재 상태를 확인할 준비',purpose:'가상 다음 행동 확인',selection_reason:'가상 근거 부족 조건',source_refs:[ref(1)],
    needed_materials:['가상 현재 자료'],prerequisites:['원본 보존'],observations:['현재 자료 확보 여부'],decision_changes:[{condition:'필요한 현재 근거 확보',then:'proceed_to_validation'}],depends_on:[]}],
   limitations:['모델 생성도 의미 승인도 아닌 독립 가상 출력']}};
 return {input,output,ref};
}
export function syntheticBranch(status){
 const f=syntheticFixture();f.output.status=status;f.output.review=null;
 f.output.questions=status==='clarifying'?[{id:'SYNTHETIC-Q',text:'가상 작업 대상을 정해 주세요.',options:[],recommendation:null,needed_decision:'가상 대상 선택'}]:[];
 f.output.blockers=status==='out_of_scope'?[]:[{item:'가상 필수 대상',reason:'가상 분기 검사의 미확인',source_refs:[f.ref(1)]}];
 f.output.resume_conditions=status==='on_hold'?['가상 필수 대상 확보']:[];return f;
}
