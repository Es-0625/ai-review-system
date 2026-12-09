from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
def put(name,lines):
 with (ROOT/name).open('x',encoding='utf8',newline='\n') as f:f.write('\n'.join(lines)+'\n')
s=read(ROOT/'analysis/combined-results-v04.json');p=read(ROOT/'records/presentation-handoff-audit-final-v04.json')
integrity=read(ROOT/'records/post-run-integrity-v02.json');protocol=read(ROOT/'records/current-protocol-audit.json');reviews=read(ROOT/'records/final-review-binding-audit.json')
preserve=read(ROOT/'records/originals-after-v04.json')
models=[x for x in s['points'] if x['kind']=='model_checkpoint' and x.get('observed')];controls=[x for x in s['points'] if x['kind']=='control_checkpoint' and x.get('observed')]
control_pass=sum(x['status']=='provisionally_aligned' for x in controls)
new=s['current_run'];auto=s['observed_model_automatic'];new_auto=s['new_model_automatic'];ai=s['observed_model_ai'];new_ai=s['new_model_ai']
new_sem=sum(r['origin']=='current' and r['phase']=='semantic' for r in s['review_records']);new_routes=sum(r['origin']=='current' and r['phase']=='routing' for r in s['review_records'])
observed_new_points=[x for x in s['points'] if x['observation_origin']=='current' and x.get('observed')]
cons=sum(c['combined_judgment_consistency']=='consistent' for c in s['cases'])
banner=f"**진행 상태: 모델 출력 {len(models)}/66 · 실제 제어 {len(controls)}/12 (통과 {control_pass}) · 저장 출력 재생 제어 12/12 (별도).**"
stop=s.get('stop_reason')
remaining_models=66-len(models);remaining_controls=12-len(controls)
conclusion='남은 고정 일정의 모델 출력과 실제 제어 관측을 모두 확보했다.' if remaining_models==remaining_controls==0 else f'고정 일정 중 모델 {remaining_models}개와 제어 {remaining_controls}개는 아직 미관측이다.'
put('README.md',['# F01 실제 연속 대화 평가 이어가기 v04','',banner,'','2026-12-01 · Asia/Seoul. 사용자 요청 “진행하자”에 따라 진행했다.','',conclusion+' 기존 형식 실패와 사용자 의미 미확인을 유지하므로 F01/M1 전체 완료는 아니다.','',
'| 구분 | 실제 결과 |','|---|---|',
f"| 이번 새 모델 출력 | {new['outputs']}개, 자동 통과 {new_auto.get('passed',0)}, AI 잠정 일치 {new_ai.get('provisionally_aligned',0)} |",
f"| 이번 실제 제어 | {control_pass}/{len(controls)} 통과, 계획 12개 |",
f"| 누적 출력 자동 검사 | {auto.get('passed',0)}/{len(models)} 통과, 기존 형식 실패 {auto.get('failed',0)} |",
f"| 세 반복의 핵심 판단 | {cons}/11종 일치 관측. MT03 실제 채택 실패는 별도 |",
f"| 새 표시·인계 검사 | {p['passed']}/{p['events']} 통과 |",
f"| 새 인계 자료 준비 | {p['prepared_packets']}건, 비차단 과제 포함 {p['prepared_packets_with_tasks']}건, 실제 후속 실행 0 |",
f"| 이번 전송 요청 | {new['transport_invocations']}회, 상태 {json.dumps(new['transport_statuses'],ensure_ascii=False)} |",
f"| 누적 전송 실패 기록 | {len(s['failed_attempts'])}회 보존, 자동·기술 재시도 0 |",
f"| 기존 원본 보존 | {preserve['files']:,}개 파일 해시 검사 {preserve['status']} |",'',
'저장 출력 재생 검사를 먼저 분리해 진행했다. 이 과정에서 준비 파일 누락과 검사기 필드 오류가 있었고 모두 보존했다. 수정된 감사는 같은 원본 결과를 읽기만 해 12/12를 확인했다. 실제 모델 평가의 재호출·사후 출력 수정에 해당하지 않는다.','',
'- [결과·남은 보완점](results-and-remaining.md)\n- [일관성·정확성 대조](consistency-accuracy.md)\n- [원판단·실제 채택 표](raw-judgment-comparison.md)\n- [AI 의미 대조 원장](ai-semantic-comparison.md)\n- [사용자 확인할 항목](user-review-status.md)\n- [M1 전체에서의 위치](m1-progress.md)\n- [저장 출력 재생의 원본·실패·수정 감사](../2026-12-01-control-replay-v03/README.md)\n- [재개 및 다음 작업](resume-and-remaining.md)'])
lines=['# 실제 결과와 남은 보완점','',banner,'','## 이번에 확인한 범위','',
f"F01-RESUME-0.2 제품 파일 {integrity['exact_product_copies']}개를 승인된 구현과 동일하게 복사했다. 환경·로컬 성공/실패/도구 차단·원본 4개 실행 복원 검사를 통과한 뒤, 남은 고정 일정을 한 번 실행했다. 실행 고정 {integrity['freeze_files']}개 파일은 유지됐다. 설치나 제품 동작 변경은 하지 않았다.",
f"이번 의미 대조 {new_sem}건과 실제 질문·답 연결 대조 {new_routes}건은 AI가 작성했다. 전체 {s['reviews']['rows']}행은 원판정 표에 보존하며 사용자 최종 확인과 구분한다.",
f"실제 제어 {len(controls)}개 중 {control_pass}개가 사전 기대를 충족했다. 추가 호출·질문 전달·요약 버전 증가가 모두 0이고 인계가 차단되는지 실제 상태와 안내를 대조했다.",
f"새 표시·인계 감사는 {p['events']}개 중 {p['passed']}개 통과다. 준비된 인계 자료 {p['prepared_packets']}건 중 {p['prepared_packets_with_tasks']}건에 등록된 비차단 과제의 ID·설명·영향·확인 방법이 보존됐다. 표시·구조 검사는 자연어에서 빠진 미확인 사항을 자동 발견하는 검사가 아니다.",
f"고정 필드 {s['fixed_fields']['compared']}개 중 {s['fixed_fields']['passed']}개가 기대와 같았다. 불일치 원본 {len(s['fixed_fields']['mismatches'])}개는 통합 기록에 보존했다.",
'','## 실패·한계 유지','',
'- MT03-R1 E002의 `basis: "_explicit"` 형식 오류는 이전 원본 그대로 남아 있다. ready 원판단을 선택했지만 검증기는 채택·인계를 막았다. 이를 정상 출력으로 수정하거나 다시 호출하지 않았다.',
f"- 전체 {len(s['failed_attempts'])}개의 출력 없는 전송 실패도 유지한다. 현재 배치 상태는 `{s['batch_status']}`, 중단 사유는 `{stop}`다. 이 집계는 과거 실패를 포함하므로 새 관측 통과와 구분한다.",
'- 오프라인 재생 v01의 규칙 파일 누락, v02의 제어 안내 필드 오독을 보존했다. v03은 제품 변경이나 재실행 없이 원결과를 올바른 필드로 재검사했다.',
'- 반복 판단의 일치는 같은 문장이나 모든 미확인 과제 표현의 동일성을 뜻하지 않는다. 예를 들어 MT09의 실물·위치 대응 과제는 내용 표현과 연결된 summary 필드가 조금 다르지만 핵심 상태 판단은 같다.',
'- 사용자 의미 최종 확인 N01·N02·N03은 아직 미확인이다. 과거 여섯 대표 권고 승인을 새 결과 전체로 확대하지 않았다.',
'- 독립 신규 자료 검증은 사용자 요청대로 연기했다. 이 개발 자료의 반복 결과를 일반 정확도로 보고하지 않는다.',
'- 실제 사용자에게 질문 전달, 파일 수정·실물 확인·후속 에이전트 실행, M1 전체 검토 보고서 생성은 이번에 수행하지 않았다.',
'','## 다음 작업','',
('1. 이번 고정 일정의 관측은 종료했다. 기존 MT03 형식 오류의 발생 원인과 프롬프트·출력 스키마 경계부터 별도 보완안을 만들고, 원본을 보존한 회귀 검사를 준비한다.' if not remaining_models and not remaining_controls else f'1. 남은 모델 {remaining_models}개·제어 {remaining_controls}개의 안전한 이어가기 범위를 먼저 점검한다. 현재 복원기는 관측된 제어 이력을 읽는 복원을 지원하지 않으므로 기존 재개 명령을 단순 재사용하면 안 된다.'),
'2. [사용자 검토 목록](user-review-status.md)의 미확인 의미 판단을 최종 확인한다. 자동 제어 검사와 별개다.',
'3. 합의한 시점에 독립 신규 자료를 고정해 F01 완료 조건을 확인한 뒤, N05에서 M1 전체 검토·근거 취합·Markdown 보고서 흐름을 연결한다. 비용 최적화는 그 뒤에 판단한다.',
'','검증 근거: [통합 기록](analysis/combined-results-v04.json), [표시·인계](records/presentation-handoff-audit-final-v04.json), [검토 연결](records/final-review-binding-audit.json), [전송](records/current-protocol-audit.json), [구현·고정 자료](records/post-run-integrity-v02.json), [원본 보존](records/originals-after-v04.json).']
put('results-and-remaining.md',lines)
put('resume-and-remaining.md',['# 저장 위치와 다음 작업','',banner,'',
'현재 결과는 이 폴더에 저장했다. 최종 manifest를 만든 이후 이 폴더와 이전 원본은 수정하지 않는다. 새로운 보완이나 평가에는 새 폴더를 만든다.','',
f"실제 관측: 모델 {len(models)}/66, 제어 {len(controls)}/12. 남은 고정 일정 관측: 모델 {remaining_models}, 제어 {remaining_controls}. {conclusion}",
'','읽을 순서: [요약](README.md) → [결과와 다음 작업](results-and-remaining.md) → [M1 위치](m1-progress.md) → [사용자 확인 항목](user-review-status.md). 원입력·출력·제어 안내·전송·AI 대조는 execution과 reviews에 보존했다.',
'','저장 출력 재생은 별도 v01 준비 실패, v02 최초 판정 오류·원관측, v03 읽기 전용 수정 감사로 분리했다. [최종 설명](../2026-12-01-control-replay-v03/README.md)을 먼저 읽고 원본 연결을 따라갈 수 있다.',
'','현재 복원기의 제약: `controller/lineage.mjs`는 관측된 control_checkpoint 이력이 있는 자료의 bounded resume를 지원하지 않는다. 이번 제어 결과가 생긴 폴더를 다음 중단 지점 복원에 그대로 넣는 방식은 지원하지 않으며, 필요하면 별도 구현·시험이 선행돼야 한다. 완료된 평가의 증거를 읽고 분석하는 데는 이 제한이 없다.',
'','새 의미 승인은 없다. 독립 신규 자료는 연기 상태이고, 제품 구현·프롬프트·기존 원출력은 그대로다. 다음 작업의 권고는 결과 MD에 정리했으며 이번 응답에서 추가로 착수하지 않는다.'])
print(json.dumps({'models':len(models),'controls':len(controls),'control_pass':control_pass,'remaining_model':remaining_models,'remaining_control':remaining_controls,'documents':3}))
