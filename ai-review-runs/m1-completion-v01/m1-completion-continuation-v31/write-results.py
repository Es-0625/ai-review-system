"""Write a bounded result from verified local evidence; never infer real AI accuracy."""
from pathlib import Path
import json, re, sys

H = Path(__file__).resolve().parent
assert len(sys.argv) == 2 and re.fullmatch('v[0-9]{2}', sys.argv[1])
version = sys.argv[1]
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
tests = read(H / ('source-verification-' + version + '.json'))
preserved = read(H / 'preservation-result-v01.json')
prepared = read(H / 'preparation-verification-v01.json')
review = read(H / 'review-summary-v01.json')
assert tests['status'] == preserved['status'] == 'passed'
assert tests['full_scenario_verified'] and tests['guard_verified_no_attempts']
assert prepared['status'] == 'passed_inactive_preparation'
assert prepared['evaluation_authorized'] is prepared['probe_authorized'] is False
assert review['spec_status'] == 'PASS' and review['quality_status'] == 'READY'
result = {
    'status': 'passed_local_connection_only', 'final_test_version': version,
    'local_checks': tests['counts'], 'tested_sources': tests['tested_sources'],
    'dependency_closure_files': tests['dependency_closure_files'],
    'source_identity_verified': tests['sources_unchanged_during_test'] and tests['dependency_closure_unchanged_during_test'],
    'full_synthetic_scenario': tests['full_scenario'],
    'live_transport_binding': 'installed_not_live_verified',
    'host_AI_assessment_binding': 'installed_not_live_verified',
    'live_execution_authority': False, 'fresh_preparation': 'inactive',
    'environment_status': 'unavailable', 'probe_status': 'not_run',
    'actual_model_calls': 0, 'actual_probe_calls': 0, 'semantic_accuracy': 'not_evaluated',
    'preserved_original_records': preserved['original_records_checked'], 'changed_original_sources': 0,
    'spec_review': review['spec_status'], 'code_quality_review': review['quality_status'],
    'old_counts': preserved['old_counts'],
    'additional_public_evidence': ['review-summary-v01.json', *review['evidence_files']],
    'R3_B': 'undetermined', 'user_final': 'not_run', 'approval_expanded': False,
    'M1_complete': False, 'closed_trial_resume': False
}

def put(p, body):
    with p.open('x', encoding='utf-8', newline='\n') as f:
        f.write(body)

put(H / 'results-v01.json', json.dumps(result, ensure_ascii=False, indent=2) + '\n')
n = tests['counts']['tests']
doc = f'''# 실제 전송·AI 대조 연결 준비 결과 0.1

**진행 상태: 이번 연결 구현·로컬 검사·비활성 실행 근거 준비 완료 · M1 미완료 · 실제 평가 보류**

별도 버전에 실제 전송기와 호스트 AI(현재 작업 환경의 AI)가 작성하는 대조 기록 공급을 연결했다. 확정 소스에서 최종 로컬 검사 **{n}/{n}개**가 통과했다. 이번 실제 평가 모델 호출과 전송 프로브는 각각 **0회**다. 실제 환경·전송 성공과 AI 의미 정확성은 아직 검증하지 않았다.

## 구현한 연결

| 영역 | 결과 |
|---|---|
| 실제 전송 | 기존 앱 서버 전송기를 직접 연결하고 입력·지침·스키마·출력·전송 영수증·런타임 종료 및 격리 근거를 대조 |
| AI 의미 대조 | 관측별 요청 파일과 원본 지문에 연결된 제출 경로, 공개 이유·참조·관측 속성 검사, 누락 시 대기·오류 시 보류 |
| 실행 조건 | 고정 C29 자료, 해당 소스의 로컬 검사, 새 실행 ID, 런타임 선택, 별도 환경·평가 승인을 결합 |
| 새 근거 상태 | 평가·프로브 모두 pause/authorized=false, 환경 unavailable, 프로브 not_run, 승인 없음 |
| 보존·차단 | 이전 관측의 외부 전송·대조 근거도 재검사하고, 변경 시 원기록과 별도로 무효화 기록 추가 |

[구현 API와 사용 순서](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01/README.md), [호스트 AI 대조 작성 규약](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v01/HOST-ASSESSMENT.md), [실행 근거와 재개 순서](EXECUTION-ORDER-v01.md)에 연결 절차를 남겼다. 준비만 하는 작업에서 승인 문구를 생성하거나 평가 권한을 켜지 않는다.

## 실제 확인한 로컬 결과

새 전송 저장기와 검사기를 합성 응답으로 구동했다. **A 30개 + B 27개 = 57개 관측**, **84개 합성 역할 전송**, **57개 합성 호스트 대조 기록**이 모두 연결됐다. A 오류 탐지와 정상 보존은 각각 15/15, B 전체 조건은 27/27, 완전한 반복군은 A 10/10·B 9/9, 대비쌍은 6/6이었다. 이 수치는 연결 검사용 합성 결과이며 실제 AI 성능 측정이 아니다.

최종 시험 전후 새 소스·시험·문서 {tests['tested_sources']}개와 실행 의존 자료 {tests['dependency_closure_files']}개의 지문을 대조했다. 네트워크·프로세스 실행·인증 파일 읽기를 막는 검사 장치에서 금지된 시도 0개도 확인했다. [최종 검사 근거](source-verification-{version}.json)와 [새 비활성 준비 확인](preparation-verification-v01.json)을 분리해 저장했다.

실행 파일은 읽기 검사에서 이전 선택값과 같은 지문이었다. CLI 버전 재실행, 로그인·환경 확인, 실제 전송 확인은 하지 않았다. 파일 지문 일치를 환경 검증 통과로 바꾸지 않았다. [파일 확인 기록](runtime-file-observation-v01.json)에 이 한계를 명시했다.

## 발견·보완한 문제와 검토

[검토와 수정 기록](REVIEW-v01.md)에 실제 발견, 수정, 재검사 결과를 남겼다. 로컬 시험 중 실패와 오류 기록은 별도 원본으로 보존했다. 요구사항 검토는 PASS, 코드 품질 검토는 READY였으며 최종 통합 검사는 그 이후의 확정 소스에서 수행했다.

AI 대조 파일은 신뢰하는 로컬 호스트의 잠정 기록이다. 자동 검사는 구조·참조·지문의 연결과 명시적 판정을 검사하며 자연어 이유의 참이나 작성자의 진위를 증명하지 않는다. 사용자 최종 의미 확인은 별도다. 고정 84개 역할 호출과 외부 호스트 AI 작업은 따로 집계하며, 측정하지 않은 호스트 사용량은 미확인으로 둔다.

## 원본과 남은 작업

[보존 검사](preservation-result-v01.json)에서 기존 기록 **{preserved['original_records_checked']}개 변경 0건**을 확인했다. 이전 156건의 valid 108 / invalid 1 / unavailable 0 / not_run 47, 기존 중지 제어, 실패 기록, 사용자 의미 확인 대기 5항목과 R3-B 미확정을 유지한다.

다음 권고는 이 연결본에 맞는 **새 환경·전송 사전검사**다. 그 근거가 통과한 뒤 별도 실제 평가 요청에 따라 A 30개→B 27개를 진행한다. 이번에는 환경·프로브·실제 평가를 실행하지 않았다. 독립 자료 검증, 기존 의미 확인 대기 해소, N05 전체 결과와 M1 최종 판단도 남아 있다.

비차단 표시 보완도 남아 있다. 실제 경로의 중지·취소·권한 철회는 현재 일반 코드 `CONTROL_INVALID`로, 합성 경로는 `CONTROL_HOLD`로 보고된다. 둘 다 후속 호출을 막으며 이를 모델 품질 실패로 해석하면 안 된다. 실행 보고서의 `actual_execution_authority`도 실행 모드를 나타내므로 현재 권한 유지 여부는 최신 제어·승인 근거로 따로 확인해야 한다. 이번 비활성 준비의 권한은 실제로 false다.

공개 범위는 새 코드·규약·결과 요약이다. 원시 로그·실행 근거 원본·인증 자료는 공개하지 않으며, 공개 사본은 실행 권한이 아니다. 게시 후 정확한 커밋과 파일 대조 결과는 별도 `PUBLICATION-v01.md`에 기록한다.

부분 로그 오인 방지 시험은 로컬에 보존한 실제 대상 검사 로그를 입력으로 사용한다. 이 원시 로그는 공개 제외 범위를 유지하므로 공개 사본만으로 모든 로컬 검사를 독립 재현하는 패키지는 아니다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.
'''
put(H / 'RESULT.md', doc)
put(H.parent / 'START-HERE-v130.md', f'''# M1 재개 안내 130

**M1 미완료 · 실제 전송·AI 대조 연결 준비 · 로컬 {n}개 검사 통과 · 실제 평가 보류**

- [이번 결과와 남은 작업](m1-completion-continuation-v31/RESULT.md)
- [새 실행 근거와 재개 순서](m1-completion-continuation-v31/EXECUTION-ORDER-v01.md)
- [검토·수정·검사 기록](m1-completion-continuation-v31/REVIEW-v01.md)
- [최종 통합 검사](m1-completion-continuation-v31/source-verification-{version}.json)
- [비활성 실행 준비 상태](m1-completion-continuation-v31/preparation-verification-v01.json)
- [기존 사용자 의미 확인 대기](m1-completion-continuation-v26/USER-REVIEW-STATUS-v01.md)
- [이전 단계](START-HERE-v129.md)

실제 연결 코드는 설치했지만 실행 승인은 꺼져 있다. 합성 자료로 57개 관측·84개 역할 위치와 57개 호스트 대조 기록을 확인했다. 실제 모델·프로브는 0회이며 실제 의미 정확성은 미검증이다. 다음은 새 환경·전송 사전검사이고, 실제 평가는 별도 요청과 그 근거 확인 후 진행한다.

기존 기록 {preserved['original_records_checked']}개 변경 0건, 이전 156건의 108 valid·1 invalid·0 unavailable·47 not_run을 보존했다. 기존 의미 확인 범위와 실패를 이번 검사로 승인하거나 해소하지 않는다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.
''')
print(json.dumps({'status': result['status'], 'local_tests': n, 'original_records': preserved['original_records_checked'],
                  'actual_model_calls': 0, 'actual_probe_calls': 0, 'live_execution_authority': False}))
