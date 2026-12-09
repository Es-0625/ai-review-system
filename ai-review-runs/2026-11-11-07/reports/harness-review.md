# 검색 비교 하네스 실행 전 검토

검토일: 2026-11-11 (Asia/Seoul). 대상 루트: `ai-review-runs/2026-11-11-07`.

판정: **주요 비교 통제와 지표 계산은 코드 검토상 통과. 비차단 보완점 2건.** 실제 새 코퍼스 검색은 실행하지 않았다. 검색 성능, metadata·질의·정답의 의미 품질, manifest의 최종 포함 파일 목록은 이 판정의 범위가 아니다.

## 보완점

### 1. [P3] 입력 검증 보고서의 48/12는 검사한 값이 아니라 고정값

- 위치: `build_bundle.py:29–50`, `build_bundle.py:79`; 실행 단계의 보완 방어는 `run_experiment.py:76–77`.
- 빌드 검증은 각 묶음의 `kind` 개수와 `accepted_document_ids`의 유무가 `answerability == 'answerable'`인지 확인한다. 그러나 `answerability`의 전체 분포와 허용 값 집합은 확인하지 않는다. 그 상태로 보고서에 `passed: true`, `answerable: 48`, `unanswerable: 12`를 고정 기록한다.
- 재현: 실제 입력 파일을 읽거나 수정하지 않고, `build_bundle.py`의 AST에서 29–50행의 검증 문장만 추출하여 메모리의 가상 구조 자료에 적용했다. 문서 36개, 묶음 6개, kind 비율·소유자 비율·task ID·정답 소유권은 맞추되 60개 모두를 `answerable`로 둔 경우 모든 해당 검증이 통과했다. 출력은 `actual_answerability_counts: {"answerable": 60}`, `all_builder_structural_guards_passed: true`였다. 서비스 인스턴스 생성, 가짜 검색 응답 생성, 검색 호출은 하지 않았다.
- 영향: `input-validation.json`만 보면 실제 검사하지 않은 분모가 검증된 것처럼 보인다. 다만 `run_experiment.py:77`에서 정확히 48/12를 요구하므로 이 사례가 최종 `completed` 검색 결과로 통과하는 경로는 없다.
- 제안: 빌드에도 `Counter(t['answerability'] for t in tasks) == {'answerable': 48, 'unanswerable': 12}` 검사를 두고, 보고서의 개수는 해당 Counter에서 기록한다. kind와 answerability의 일치도 설계 조건이라면 별도 검사한다.

### 2. [P3] 지연 시간 측정 경계에 요청 복사가 포함됨

- 위치: `run_experiment.py:44–49`, `run_experiment.py:143`.
- 타이머를 시작한 뒤 `dispatch(deepcopy(request))`를 호출하므로 함수 인자를 준비하는 요청 복사도 경과 시간에 포함된다. 기록 문구는 `actual Service.dispatch only`라고 되어 있어 실제 경계와 조금 다르다.
- 재현 근거: 44행에서 시작 시각을 얻고, 45행의 중첩 `deepcopy(request)`가 평가된 뒤 dispatcher에 진입하며, 49행에서 종료 시각을 얻는다. 실제 지연 시간이나 차이의 크기는 측정하지 않았다.
- 제안: 복사본을 타이머 시작 전에 만들거나 경계 문구를 `request deepcopy + Service.dispatch`로 고친다. 두 조건에 동일하게 적용되며 검색 효용 계산에는 영향을 주지 않는다.

## 통과 근거

| 검토 항목 | 확인한 코드와 판단 |
|---|---|
| 동일 원본 서비스 | 원본 `2026-11-11-06/p1r-service/doc_service`와 사본 `service/doc_service`의 Python 파일을 SHA-256으로 비교했다. 각각 13개이며 누락 0, 추가 0, byte 차이 0이었다. |
| 같은 PDF·본문·metadata·문서·버전 | `run_experiment.py:79–95`는 같은 bundle을 두 별도 저장소에 같은 순서로 ingest/process하고, 추출 본문·metadata·원본 blob 해시·provider 호출을 검사한다. 투영 전 문서 전체와 색인이 양쪽에서 같아야 한다. |
| 색인 필드만 분리 | `comparison.py:10–19`는 ready 문서의 소유자·ID·버전을 유지하고 `search_index.tokens`만 본문 토큰 Counter로 교체한다. `run_experiment.py:97–105`는 나머지 관찰 상태가 변하지 않았는지와 각 조건의 정확한 토큰 구성을 검사한다. 문서 metadata 자체는 양쪽에 그대로 있다. |
| 같은 소유권·ready/v1·시계 | `Service` 생성은 양쪽 모두 같은 기본 주입 시계 `2026-11-11T00:00:00Z`를 사용한다(`dispatcher.py:60,75`). 실험은 tick을 호출하지 않는다. 검색은 owner로 색인을 한정하고 ready 상태 및 문서/색인 버전 일치를 확인한다(`search.py:40–42`). 하네스도 반환 ID의 소유자와 v1을 검사한다(`comparison.py:25–28`). |
| 같은 질의·limit·점수·동점순서 | `run_experiment.py:113–125`는 질의별 동일 요청을 두 조건에 전달하고 AB/BA 순서를 번갈아 사용한다. limit은 20이다. 실제 검색기는 NFKC·소문자·공백 토큰화와 `문서` 토큰 제외, 출현수 점수, 양수 결과만, 점수 내림차순/doc_id 오름차순을 동일하게 적용한다(`search.py:6–15,43–50`). 계정당 12개 후보 조건에서는 limit으로 동점군이 잘리지 않는다. |
| 정답·의도 누출 방지 | `run_experiment.py:115–118`의 설명용 기록과 119행의 요청을 분리한다. dispatcher에 전달되는 검색 args는 query와 limit뿐이며 actor는 인증 토큰 선택에만 쓰인다. accepted IDs·intent·gold rationale은 요청에 들어가지 않는다. provider도 tasks 파일을 읽지 않는다. |
| 48 positive / 12 negative 분모 | `run_experiment.py:76–77`에서 60개 및 정확한 48/12를 요구한다. 성공적인 완료 경로는 모든 task에 양쪽 평가를 붙인 뒤 기록한다. `comparison.py:48–67`은 answerable과 unanswerable을 분리하고 실패 사례도 각 분모에 남긴다. 유형·계정 집계도 동일 함수를 사용한다. |
| Hit/MRR/동점 | `comparison.py:31–46`은 허용 정답 집합 중 첫 등장 순위를 사용한다. Hit@1·Hit@3·역순위는 실제 doc_id 동점 순서에 따르며 동점 정답을 임의로 1위로 올리지 않는다. 무결과·실패는 positive 역순위 0이다. top tie ID·크기·정답 포함 여부를 별도 보존한다. |
| negative 실패 처리 | 성공하면서 비어 있을 때만 correct_empty이고, 성공하면서 결과가 있을 때만 false_positive이다. 오류는 어느 성공 범주에도 넣지 않고 execution_failures로 따로 세므로 오류를 올바른 무결과로 오인하지 않는다. 실패가 있으면 두 비율의 합이 1보다 작을 수 있다는 정의도 일관된다. |
| paired 비교와 원자료 | `comparison.py:68–76`은 같은 task의 Hit@1 개선·악화·동일과 역순위 개선·악화를 비교한다. `run_experiment.py:115–126`은 각 조건의 원본 응답, 첫 정답 순위, 점수, 동점, 필드별 점수·일치 토큰을 보존한다. 응답 내 전체 순위와 허용 정답 목록으로 재계산할 수 있다. |
| 오류·중단의 false pass 방지 | 요청은 호출 전에, 응답은 검증 전에 JSONL에 기록된다(`run_experiment.py:41–51`). 정상 오류 응답도 paired 기록에 남고, 실행 실패가 있으면 최종 completed 요약을 쓰지 않는다(`:145–152`). 예외나 검증 중단은 run-failure와 완료된 task 수·실패 상태를 남긴다(`:164–167`). 중간 중단 시 미완료 task가 분모인 정상 완료 결과로 보고되는 경로는 발견하지 못했다. |
| 원본 입력 보존 | 빌드는 기존 bundle 덮어쓰기를 거부한다(`build_bundle.py:23–24`). 원본 06 runtime은 읽기와 해시에만 사용한다. 실행은 새 output 디렉터리와 양쪽 별도 state에 쓰며, 시작·정상 종료에 frozen 파일의 해시를 검사한다. 최종 manifest가 필요한 입력·코드를 모두 포함하는지는 별도 동결 검증 대상이다. |

## 수행한 검증과 제한

- 지정된 PLAN, 하네스 3개, 테스트 파일, 실제 search/dispatcher 및 소유권·저장 상태·입력 복사 확인에 필요한 서비스 원본 코드를 읽었다.
- Python 파일 13개 대조 결과: `original_files=13`, `copied_files=13`, `missing=[]`, `extra=[]`, `changed=[]`, `all_byte_identical=true`.
- 하네스·테스트 4개 파일은 AST 구문 분석이 모두 성공했다.
- 위 60/0 메모리 구조 probe를 실행했다. 실제 authoring metadata·queries 내용은 읽지 않았다. bundle 생성, 새 코퍼스 ingest/process/search, 성능 측정은 하지 않았다.
- 전달받은 기존 unit 7/7 통과 상태는 독립 재실행 결과로 주장하지 않는다. 테스트 코드는 검토했고, 위 소규모 구조 probe 외 테스트를 추가하거나 실행하지 않았다.
- 이번 검토자는 이 보고서 외 파일을 수정하지 않았다. 두 P3 보완점을 반영하더라도 입력·정답·점수 가중치를 조정할 이유는 없다.
