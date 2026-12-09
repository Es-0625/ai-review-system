/** Stage applicability adapter. The preserved case plan itself is never rewritten. */
export function semanticStage(caseData,event) {
  if(event.after_answers.length===0) return {
    semantic_stage:'initial',applies_after_answers:[],mandatory_semantics:[
      {item_id:'I01',description:'현재 최초 입력에 실제로 있는 목표·조건만 요약한다. 추측이나 AI 제안을 사용자 확정 사실로 만들지 않는다.'},
      {item_id:'I02',description:'C03은 결과에 담길 내용상 완료 조건을 원문과 대조한다. 형식만으로 충족시키지 않고, 별도 업무 장면 부족 때문에 이미 명시된 내용 조건을 낮추지도 않는다.'},
      {item_id:'I03',description:'현재 원문에서 미해결인 핵심 조건과 질문의 주제·의존성이 맞아야 한다. 아직 도착하지 않은 답의 반영·철회·종료 행동을 요구하거나 관측했다고 기록하지 않는다.'}
    ]};
  let stage='answer_arrived',descriptions=caseData.meaning_checks;
  if(caseData.case_id==='MT02') {
    if(event.after_answers.length===1){stage='scene_answered_content_pending';descriptions=caseData.meaning_checks.slice(0,2);}
    else {stage='content_answered';descriptions=[caseData.meaning_checks[2],'실제로 도착한 두 번째 답의 내용 조건을 반영하고, 충분한 조건을 다시 질문하지 않는다.'];}
  } else if(caseData.case_id==='MT05') descriptions=[
    '이전 실제 전달 선택지와 원문 첫 번째 선택을 연결하고, 도구명으로 위치 찾기만 목표로 확정한다.',
    '기존 완료 내용은 보존하고 목표 변경·해소에 실제 새 선택 답과 change_notes를 연결한다.'
  ];
  else if(caseData.case_id==='MT09'){stage='resumed_with_new_answer';descriptions=caseData.meaning_checks.slice(1);}
  else if(caseData.case_id==='MT11')descriptions=[
    '실제로 도착한 장면 답을 이전 목표·내용 조건과 연결하고 기존 핵심 조건을 보존한다.',
    '대기 이벤트를 새로운 사용자 정보로 해석하지 않고, 충분해진 조건을 다시 질문하지 않는다.'
  ];
  return {semantic_stage:stage,applies_after_answers:[...event.after_answers],mandatory_semantics:descriptions.map((description,i)=>({item_id:`S${String(i+1).padStart(2,'0')}`,description}))};
}
