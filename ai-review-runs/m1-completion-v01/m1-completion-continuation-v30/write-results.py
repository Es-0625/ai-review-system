from pathlib import Path
import json

H = Path(__file__).resolve().parent
W = H.parents[2]
read = lambda p: json.loads(p.read_text(encoding='utf-8'))
version = 'v02'
test = read(H / f'source-verification-{version}.json')
preserved = read(H / 'preservation-result-v01.json')
baseline = read(H / 'baseline-result-v01.json')
spec = read(H / 'review-evidence/spec-rereview-v02.json')
quality = read(H / 'review-evidence/code-quality-static-v01.json')
assert test['status'] == preserved['status'] == 'passed'
assert test['counts']['tests'] == test['counts']['pass'] == 82 and test['counts']['fail'] == 0
assert test['full_scenario_verified'] is True and test['sources_unchanged_during_test'] is True
assert baseline['checks'] == baseline['passed'] == 19
assert spec['verdict'] == 'PASS' and spec['forbidden_attempts'] == []
for key in ['handoff_hashes', 'dependency_hashes', 'frozen_bundle_hashes']:
    assert quality[key]['mismatches'] == []
assert quality['static_relative_import_closure']['outside_connector_pins_missing'] == []
assert (H / 'source-manifest-v01.json').read_bytes() == (H / 'source-manifest-v02.json').read_bytes()
full = test['full_scenario']
result = {
    'schema_version': 'F01-ATTRIBUTION-REGRESSION-LOCAL-RESULT-0.1',
    'status': 'passed_local_connection_only', 'final_test_version': version,
    'local_checks': {'tests': 82, 'passed': 82, 'failed': 0},
    'baseline_checks': {'tests': 19, 'passed': 19},
    'tested_source_files': test['tested_sources'],
    'sources_unchanged_during_final_test': True,
    'synthetic_full_scenario': full,
    'actual_model_calls': 0, 'actual_probe_calls': 0,
    'semantic_accuracy': 'not_evaluated', 'actual_evaluation_status': 'not_run',
    'live_execution_authority': False, 'live_transport_binding_installed': False,
    'real_semantic_assessment_binding_installed': False,
    'preserved_original_records': preserved['original_records_checked'],
    'changed_original_sources': 0,
    'spec_review': 'PASS_after_preservation_fix', 'code_quality_review': 'READY',
    'launcher_failure_preserved': 'source-verification-v01.json',
    'launcher_failure_stage': 'ESM preload before test body; no test result produced',
    'implementation_unchanged_after_launcher_fix': True,
    'old_counts': preserved['old_counts'],
    'R3_B': 'undetermined', 'user_final': 'not_run',
    'approval_expanded': False, 'M1_complete': False, 'closed_trial_resume': False
}

def put(p, text):
    with p.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text)

put(H / 'results-v01.json', json.dumps(result, ensure_ascii=False, indent=2) + '\n')
put(H / 'RESULT.md', '''# 속성 경계 회귀 전용 로컬 연결 결과 0.1

**진행 상태: 이번 구현·로컬 검사 완료 · M1 미완료 · 실제 모델 평가 보류**

별도 폴더에 C29 고정 자료의 전용 로컬 실행 연결을 구현했다. 최종 **82/82 로컬 검사**가 통과했고, 검사 전후 구현·시험·문서 파일 21개의 지문이 일치했다. 기존 규약과 고정 자료 대조도 **19/19** 통과했다. 이 결과는 제어 흐름과 검증 연결의 확인이며 실제 모델의 의미 정확성 검증이 아니다.

## 구현과 확인 범위

| 항목 | 이번 결과 |
|---|---|
| 고정 순서 | 교정 A 30개 관측 뒤 생성 B 27개 관측, 모두 진행 시 84개 역할 위치 |
| 원본 결합 | 실제로 받은 생성 바이트를 기존 F01 검증기에 넣고, 통과한 같은 바이트로 의미 요청 구성 |
| 자료 분리 | 검사 측 기대표·다른 사례·이전 반복 답을 모델 입력에 넣지 않음 |
| 반복 | 사례의 입력·지침·스키마·논리 ID는 고정, 역할 호출 문맥은 새로 생성 |
| 의미 대조 | 라벨·근거 대응·속성·준비 조건·비차단 과제·사용자 최종 상태를 분리 |
| 차단 | 중단·취소·권한 철회·자료 변경·전송/응답/검사 근거 누락·불일치·유보 시 후속 호출 보류 |
| 오류 교정 자료 | 예상된 M06 위반은 시험 일치로 기록하되 출력 채택·실제 인계는 하지 않음 |
| 기록 보존 | 배타적 새 파일 생성, 전체 저장 근거 재검사, 변경 시 추가 무효화 기록과 집계 제외 |

[구현과 API](../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-local-v01/README.md)는 `local_simulation`만 받는다. 실제 모델 권한·환경·전송과 실제 AI 의미 대조 공급은 아직 연결하지 않았다. 새 전용 제어기와 주입 가능한 연결부를 합성 자료로 검증한 범위이며, 운영 경로가 바로 실행 가능한 상태라는 뜻은 아니다. 기존 F01 계약·속성 프롬프트·기대표·156건 제어기는 변경하지 않았다.

## 최종 합성 전체 흐름

| 지표 | 관측 결과 |
|---|---:|
| 전체 관측 단위 | 57/57 |
| 합성 역할 전송 | 84 |
| A 관측·라벨·근거·계획 조건 | 각 30/30 |
| A 오류 탐지 / 정상 보존 | 15/15 · 15/15 |
| B 생성·의미 관측 / 전체 조건 | 27/27 · 27/27 |
| A / B 완전한 반복군 일관성 | 10/10 · 9/9 |
| 같은 입력·다른 출력 및 같은 문구·다른 근거 대비 | 6/6 |
| 실제 평가 모델 / 프로브 / turn_start | 0 · 0 · 0 |

전송 응답과 의미 대조 내용은 명시적으로 작성한 합성 자료다. 위 수치를 실제 AI의 정확도나 일반화 성능으로 해석하지 않는다. 자연어 이유의 타당성은 구조·참조·지문 검사로 증명할 수 없다. 실제 검증에서 대조가 없거나 미확정이면 통과로 바꾸지 않는 연결만 이번에 확인했다.

근거는 [최종 통합 검사](source-verification-v02.json), [기준 자료 대조](baseline-result-v01.json), [기계 판독 결과](results-v01.json)에 있다. 최종 시험은 기존 네트워크·프로세스·인증 읽기 차단 preload를 적용했다.

## 발견한 문제와 보완

독립 요구사항 검토에서 이전에 통과한 응답·의미 대조 파일을 뒤 작업이 바꿔도 다음 호출이 진행되는 결함을 발견했다. 전체 산출물을 원래 지문·바이트 수·소유 관측과 함께 등록하고, 다음 호출 경계 및 최종 보고 전에 대조하도록 수정했다. 변경·삭제된 근거에 의존한 현재 통과·비교·일관성·호출 집계는 무효화하고, 과거 통과 기록은 새 무효화 사건과 함께 남긴다. 재현 6개와 정상 경로가 통과했고 독립 재검토도 PASS였다. 코드 품질 검토는 READY였다. [검토와 수정 근거](REVIEW-v01.md)를 함께 남겼다.

구현 중 고정 일정의 `-generate` 식별자 연결, 검사 fixture의 속성 값, A 비정답 M행을 반복 판정에 섞는 집계, 미확인 turn_start를 0으로 확정하는 문제, 정리 후 근거 재검사, 기대표 의문 표시, 미확정 분모와 의미 대조 객체 변경도 보완했다. 원 기대표나 원 모델 출력을 고쳐 성공시킨 실험은 없다. 이번에는 실제 모델 출력이 없었다.

최종 검사 실행기 첫 시도는 Windows 절대 경로를 ESM preload에 그대로 넘겨 시험 본문 전에 실패했다. [그 실패 요약](source-verification-v01.json)과 원 로그·당시 실행기 사본을 보존했다. 표준 파일 URI로 고친 v02에서 82개를 실행했다. 두 시도의 구현 자료 지문은 동일하며 시험 결과를 덮어쓰지 않았다.

구현자의 v01·v02 인계 기록에는 당시 전체 검사 대기 상태가 그대로 남아 있다. 이 문서와 `source-verification-v02.json`이 이후 수행한 최종 통합 검사 결과다. 인계 기록을 사후 수정하지 않았다.

## 원본과 승인 상태

[보존 검사](preservation-result-v01.json)에서 기존 기록 **882개 변경 0건**을 확인했다. 기존 156건의 valid 108 / invalid 1 / unavailable 0 / not_run 47, 기존 probe·평가 제어의 pause/authorized=false도 유지했다. 기존 실패·원출력·사용자 의미 확인 대기 5항목과 R3-B 미확정을 이번 로컬 통과로 승인하지 않았다.

공개 사본은 코드·설계·결과 요약과 검토 근거를 대상으로 한다. 원시 전송·시험 로그, 중복 실행 사본, 인증 정보는 로컬에 보존하고 개인 경로를 공개 사본에서 치환한다. 공개 기록은 실행 권한이나 독립 재현 환경 전체를 제공하는 패키지가 아니다. 게시 뒤 커밋·선택 파일 대조 영수증은 별도 `PUBLICATION-v01.md`에 남긴다.

## 남은 작업과 재개 조건

1. 새 전용 제어기에 실제 전송 및 실제 AI 의미 대조 기록 공급 경로를 연결해야 한다. 현재 합성 전용 모드를 이름만 바꾸어 실제 실행에 사용하지 않는다.
2. 그 연결본에 맞는 소스·로컬 검사 근거, 좁은 회귀 전용 실제 실행 권한, 현재 환경·전송 근거를 새로 고정해야 한다. 이전 156건의 권한·성공한 probe를 재사용해 실행하지 않는다.
3. 명시적으로 실제 평가를 승인받으면 고정 A 30개 → B 27개 순서를 한 번 수행한다. 실패·미실행·기대표 문제를 보존하고 실제 일관성·정확성 대조 및 필요한 좁은 사용자 의미 확인을 정리한다.

새 독립 자료 검증, N05 전체 경로, 비용 최적화, 기존 의미 대기 항목 해결과 M1 최종 판단은 이번 결과로 완료되지 않았다. 파일 무결성은 검사 시점의 일치 확인이며 운영체제 수준의 영구 쓰기 금지 보장은 아니다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.
''')
put(H.parent / 'START-HERE-v129.md', '''# M1 재개 안내 129

**M1 미완료 · 속성 경계 회귀 전용 로컬 연결·82개 검사 통과 · 실제 모델 평가 보류**

- [이번 구현·검사 결과와 남은 작업](m1-completion-continuation-v30/RESULT.md)
- [독립 검토에서 발견한 결함·수정·재검토](m1-completion-continuation-v30/REVIEW-v01.md)
- [최종 코드 지문과 82개 검사](m1-completion-continuation-v30/source-verification-v02.json)
- [기존 기록 882개 보존 확인](m1-completion-continuation-v30/preservation-result-v01.json)
- [고정 계획·입력·기대표](m1-completion-continuation-v29/PLAN-v01.md)
- [기존 사용자 의미 확인 대기 5항목](m1-completion-continuation-v26/USER-REVIEW-STATUS-v01.md)
- [이전 단계](START-HERE-v128.md)

합성 전송·의미 대조 자료로 57개 관측 단위와 84개 역할 위치를 연결했다. 실제 모델 호출은 0회이며 실제 의미 정확성은 미검증이다. 전용 제어기에는 로컬 연결부와 차단·보존·집계가 구현됐고, 실제 전송·실제 AI 의미 대조 연결과 새 실행 권한·현재 환경 근거는 다음 작업이다.

독립 검토에서 발견한 과거 통과 근거 변경 문제는 전체 산출물 검사와 추가 무효화 기록으로 보완했다. 수정 전 코드, 실패·원시 결과·기대값, 실행기 첫 실패도 보존했다. 이전 156건의 108 valid·1 invalid·0 unavailable·47 not_run과 기존 pause/authorized=false 제어를 유지한다.

이번 통과는 개발용 코드·제어 검증이다. 사용자 최종 의미 확인, R3-B, 독립 자료 일반화와 M1 전체 승인을 뜻하지 않는다.

R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false · closed_trial_resume=false.
''')
print(json.dumps({'written': ['results-v01.json', 'RESULT.md', 'START-HERE-v129.md'], 'tests': 82, 'actual_model_calls': 0, 'M1_complete': False}))
