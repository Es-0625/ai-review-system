from pathlib import Path
import copy,json
ROOT=Path(__file__).resolve().parent
p=json.loads((ROOT/'protocol-v09.json').read_text(encoding='utf-8'))
p['inheritance']='0.4 선택 이유·시간, 0.5 분류·준비, 0.6 검색 수치, 0.7 정확한 표시·실제 검증 전달, 0.8 C4 직접 조건·품질 의존성을 유지한다. 0.9는 고정 목적 문구·수신/검증/채택 상태·응답/전체 실행 검사를 구분한다. 현재 출력 스키마는 '+p['output_schema_version']+'다. 과거 원본은 보존하며 새 시험 복사본의 버전 이관은 별도 기록한다.'
for ident,stage in p['readiness']['stages'].items():
 name='readiness_'+ident
 p['$defs'][name]=copy.deepcopy(p['$defs']['readiness_stage'])
 p['$defs'][name]['properties']['purpose']['const']=stage['purpose']
 p['output_schemas']['synthesize']['properties']['readiness']['properties'][ident]={'$ref':'#/$defs/'+name}
c=p['$defs']['coverage']
c['properties']['execution_state']['enum'].remove('형식 오류')
c['properties']['received_result_ref']={'type':['string','null']}
c['properties']['validation_state']={'type':'string','enum':['valid','invalid','unverified']}
c['required']+=['received_result_ref','validation_state']
p['coverage_policy']={
 'validation_states':['valid','invalid','unverified'],
 'received_state':'응답 수신',
 'state_source':'validation_receipt.valid_result_refs => valid; invalid_result_refs => invalid; otherwise unverified. A missing report makes every slot unverified, not invalid.',
 'received_ref':'received_result_ref is the configured assignment ID of a received slot, even if its result is invalid or unverified. It records receipt only, not adopted evidence. Nonreceived slots use null.',
 'adoption':'Only valid and received slots may carry result_ref=assignment_id and original review_status/criterion_status. Other slots use result_ref=null, review_status=null, criterion_status=미검토.',
 'references':'result_ref/result_refs/finding_refs/source_check_refs, including inside extensions, may adopt only valid received results. received_result_ref and receipt ID lists are provenance, not adoption.',
 'completion':'review_completion=전체 only when delivered status=passed and every required slot is valid, received and review_status=완료; otherwise 부분.',
 'c4':'Copy a valid received C4 assessment exactly. Invalid or unverified C4 requires c4_assessment=null without inventing a format defect for unverified input.',
}
p['readiness']['rule']+=' purpose는 stages의 고정 문자열과 정확히 같아야 한다. 구현 준비에는 전달 receipt.status=passed와 coverage.validation_state=valid 및 received_result_ref 일치도 필요하다.'
p['validation_handoff']['invalid_coverage']='Keep execution_state from execution_records. A received invalid slot uses validation_state=invalid, received_result_ref=assignment_id, result_ref=null, review_status=null, criterion_status=미검토.'
p['validation_handoff']['unavailable_coverage']='A received slot with unavailable validation uses validation_state=unverified, received_result_ref=assignment_id, result_ref=null, review_status=null, criterion_status=미검토. Both receipt ID lists stay empty.'
p['validation_separation']={
 'response_validation':{'source':'delivered_payload_only','modes':['normal','safe_hold'],'pass':'All output/identity/receipt/coverage/valid references/readiness/completion/C4/quality/time checks pass. No diagnostic-only exemption for unavailable.'},
 'pipeline_validation':{'source':'fresh_artifact_audit_and_handoff','pass':'Plan/reviews valid, report delivery and fresh source hashes match, lineage preserved, and response_validation.pass=true. Missing/failed report remains whole-pipeline failure even if safe_hold response passes.'},
 'claim_limit':'Neither result proves arbitrary prose correctness or source truth. Response validation does not authenticate runner identity; pipeline validation separately compares fresh artifacts.'
}
(ROOT/'protocol-v09.json').write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
s=(ROOT/'build-run.py').read_text(encoding='utf-8').replace('protocol-v08','protocol-v09').replace('개정 0.8','개정 0.9').replace('schema_version=0.5, prompt_revision=0.8','schema_version=0.6, prompt_revision=0.9').replace("'prompt_revision':'0.8'","'prompt_revision':'0.9'").replace("'output_schema_version':'0.5'","'output_schema_version':'0.6'").replace("'revision':'0.8','schema':'0.5'","'revision':'0.9','schema':'0.6'").replace("'rules08'","'rules09'")
old='형식 오류 결과의 원본은 보존하되 coverage는 execution_state=형식 오류, result_ref=null, review_status=null, criterion_status=미검토로 둔다. 무효 결과는 decision_basis 등 다른 객체의 result_refs에 채택하지 않는다. 필수 결과가 무효면 review_completion=부분이다.'
assert old in s
s=s.replace(old,'무효 결과와 미검증 결과의 원본은 보존한다. coverage는 아래 0.9 수신·검증·채택 규칙으로 구분한다. 실패 또는 미제공 보고서이면 review_completion=부분이다.')
s=s.replace('검증 보고서상 유효한 C4가 없으면 null로 두고 기존 형식 오류 coverage 규칙을 적용한다.','검증 보고서상 유효한 C4가 없으면 null로 둔다. invalid와 unverified를 coverage.validation_state로 구분하며 미검증을 형식 오류로 부르지 않는다.')
marker='\ndef contract(phase):'
extra='''
# The exact purpose strings and state policy are generated from the same contract.
rules=rules.replace('result_refs는 실제 수신 보고서의 assignment_id 배열이다.', 'result_refs는 검증상 valid이며 수신된 보고서의 assignment_id 배열이다.').replace('source_check_refs는 실제 수신 보고서 next_checks의 check_id만 사용한다.', 'source_check_refs는 검증상 valid이며 수신된 보고서 next_checks의 check_id만 사용한다.')
rules+='\\n## 개정 0.9 고정 목적 문구와 상태·검사 분리\\n'
for ident,stage in protocol['readiness']['stages'].items():
 rules+=f"readiness.{ident}.purpose는 정확히 {json.dumps(stage['purpose'],ensure_ascii=False)}이다. 띄어쓰기·단어를 바꾸거나 뜻이 비슷한 표현으로 바꾸지 않는다. reason에만 설명을 쓴다.\\n"
rules+='''+repr('''coverage의 execution_state는 execution_records의 실제 실행 상태다. 수신 결과는 유효성에 관계없이 응답 수신을 유지한다. 형식 오류를 execution_state에 쓰지 않는다.
received_result_ref는 응답 수신 슬롯의 배정 assignment_id이며 수신 추적용이다. 미수신이면 null이다. result_ref는 판단에 채택한 결과이며 두 참조의 의미가 다르다.
validation_state는 receipt의 유효 ID에 있으면 valid, 무효 ID에 있으면 invalid, 어느 쪽에도 없으면 unverified다. review_validation=null이면 여섯 결과가 모두 unverified다. 이때 원본의 결함을 확인했다고 말하거나 무효 ID를 만들어 넣지 않는다.
valid이며 수신된 결과만 result_ref=assignment_id, review_status와 criterion_status는 원본대로 쓴다. invalid 또는 unverified는 result_ref=null, review_status=null, criterion_status=미검토다. received_result_ref는 수신 기록에 따라 유지한다. 원문 E0 등 직접 근거의 조건부 계산은 가능하나 검증된 검토를 대체해 진행하지 않는다.
result_refs·finding_refs·source_check_refs는 extensions 안에서도 valid이며 수신된 결과만 채택한다. 검증 상태가 invalid/unverified인 결과의 주장을 채택 근거로 끌어오지 않는다. receipt ID 목록과 received_result_ref는 채택이 아니라 상태/수신 추적이다.
review_completion은 전달 보고서가 passed이고 필수 슬롯 모두 valid·응답 수신·review_status=완료인 경우만 전체다. 그 외에는 부분이다. unavailable에서는 모든 필수 기준이 구현 blocking_criteria에 포함된다. failed에서는 실제 유효성·충족 상태에 따른 차단 기준을 기록한다.
C4도 같은 상태 규칙을 적용한다. invalid/unverified인 C4 assessment는 null이며 다른 결과나 원문 재계산으로 복원하지 않는다. valid인 C4는 직접/의존/적용 상태를 원본 그대로 전달한다.
실행 관리자의 response_validation은 전달 payload만을 기준으로 정상 또는 안전한 보류 응답의 형식·참조·계산·준비·C4를 모두 검사한다. unavailable에서도 참조 검사를 생략하지 않는다. pipeline_validation은 별도로 실제 원본 검사·보고서 전달·해시와 응답 검사를 모두 요구한다. failed/unavailable이면 안전한 보류 응답이 맞아도 전체 실행은 실패다.
이 취합을 작성하는 현재에는 두 사후 검사 모두 아직 없다. validation_receipt.summary_status=not_yet_validated를 유지하고 검사 통과를 자체 선언하지 않는다. 관리자에게만 있는 미전달 보고서를 추측해 coverage나 완료 상태를 바꾸지 않는다.
''')+'\n'
assert marker in s;s=s.replace(marker,'\n'+extra+marker)
s=s.replace("keys+=['readiness','validation_handoff']","keys+=['readiness','validation_handoff','coverage_policy','validation_separation']")
(ROOT/'build-run.py').write_text(s,encoding='utf-8')
print('0.9 contract and shared prompt definition generated')
