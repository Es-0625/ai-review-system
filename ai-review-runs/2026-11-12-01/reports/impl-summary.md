# 질문 초점·본문 상태 관찰 구현 보고

이 문서는 1차 구현 기록이다. 독립 검토 R1 후속 수정과 최신 140개 회귀 결과는 `impl-review-fix-summary.md`에 있다.

구현 검증 완료, root 독립 검토 대기. 코드·평가 자료를 동결하지 않았다. 새 holdout 또는 source_authoring.py 등 신규 원문 작성 자료를 열지 않았고, 비교 평가 실행기를 실행하지 않았다.

## 변경 파일

- `service/doc_service/search_focus.py` 신규: NFKC·소문자로 정규화한 질의의 구간을 유지하는 초점 분리. 인용 내부 문장부호, 보고·연락의 선행 배경, 날짜 배경, 뒤따르는 배경, 수량·담당자 후속 질문을 한정된 표면 규칙으로 구분한다.
- `service/doc_service/search_scope.py`: 승인 자료에서 담당자·수량을 찾는 조건을 유지한다. 부착 상태, 보류와 보류 부정, 완료 어미를 좁은 목록으로 처리한다. 본문 절의 실제 문자열과 대상·동작 연결 이유를 보존한다. 같은 절의 같은 동작에 대한 수량 참조만 제한적으로 연결하며 새로 명시한 다른 대상은 연결하지 않는다.
- `service/doc_service/search_intent.py`: `focus_text`, `background_texts`, `state_kind`를 추가하고 초점으로 상태와 대상 범위를 구한다. `target_evidence`는 확인 질문에서도 본문 상태를 관찰한다. 순위 조건의 `state.evidence`는 실제 필터 판정에 사용한 근거를 계속 반환한다.
- `tests/test_focus_evidence.py` 신규: 개발 V063 재현과 대조/경계 시험 30개.
- 본 보고서와 `reports/impl-*` 실행 기록.

시간 추출·시간 판정 함수, 점수 수식, 고유 질의 토큰/어휘 겹침 계산, body/metadata/default 모드, 서비스 계약·권한·버전·쿼터 코드는 수정하지 않았다. 기존 테스트 파일과 이전 09 원본을 수정하지 않았다. 검색 해석·점수 코드는 평가용 업무 ID·정답·근거 주석을 사용하지 않는다. 기존 fixture 전체 행에 포함된 family_id가 서비스 객체에 적재되는 사실과 검색의 평가 정보 사용 여부는 구분한다.

## 확인한 직접 원인과 수정 결과

이전 V063은 배경의 `소식지 배포 완료`를 유일한 상태 표현으로 잡아 `filter / done / deployment / 소식지`를 만들었다. 그 결과 정답으로 허용된 U017 안에서도 실제로는 소식지의 배포 완료 문장이 긍정 상태 근거가 되었다.

수정 후 V063의 초점은 원질문의 `대피 안내판도 전부 벽에 붙어 있었나요?`이고, 배경은 소식지 완료 연락과 날짜 구간이다. 출력은 `question_mode=inquiry`, `state_requirement=null`, `state_kind=done`, `target_terms=[대피, 안내판]`이다. 날짜 추출은 전체 원질문을 계속 사용하므로 5월 12일 제약은 남는다.

확인 질문의 `state`는 긍정 완료 조건으로 승격되지 않는다. U017의 소식지 완료 문장을 그 조건에 쓰지 않으며, U035의 실제 안내판 아홉 장 부착과 세 장 잔여 문장은 `not_done` 관찰로 남는다. 별도 합성 대조 문서에서도 안내판의 명시적 완료와 미완료를 모두 찾는다. 따라서 전부 근거 없음으로 회피하는 시험이 아니다.

관찰의 `clause`는 NFKC·소문자 정규화와 PDF 줄바꿈 공백 접기 이후 원문 부분 문자열이다. 절을 나눌 때 연결 어미를 삭제하거나 다른 문자로 교체하지 않는다. 반복된 PDF 행을 임의로 삭제하여 존재하지 않는 인용을 만들지 않도록 했다. 범위 설명에는 대상 문자열, 동작 문자열, 일치/제외 이유가 있다. 불확실한 상태 표현은 `uncertain`, 다른 대상·동작은 별도 `excluded_evidence`로 남긴다.

## 실제 RED/GREEN 기록

모든 Python 호출은 기존 가상환경의 `python.exe -B -X utf8`이며 `PYTHONDONTWRITEBYTECODE=1`을 설정했다. RED 출력은 덮어쓰지 않았다. unittest의 failures는 하위시험 실패를 포함하므로 시험 메서드 수와 단순 차감해 해석하지 않는다.

| 파일 | 실행 | 실제 결과 |
| --- | --- | --- |
| `impl-red-01.txt` | 신규 초점·근거 1차 | 20 tests, 18 failures, exit 1 |
| `impl-green-02.txt` | 1차 구현 후 같은 시험 | 20 tests, OK, exit 0 |
| `impl-green-03.txt` | 기존 검색 66 + 신규 20 | 86 tests, OK, exit 0 |
| `impl-red-04.txt` | 추가 연결 어미·보류 부정·부착 경계 | 30 tests, 9 failures, exit 1 |
| `impl-green-05.txt` | 추가 경계 수정 후 | 30 tests, OK, exit 0 |
| `impl-full-01/result.json`, `stdout.txt` | 전체 검색·평가검사 회귀 | 127 executed, 127 passed, 0 failures/errors/skipped |

주요 재현 명령:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& '<WORKSPACE>/ai-review-runs/2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 -m unittest discover -s tests -p test_focus_evidence.py -v
```

전체 회귀 명령(실행 위치는 이번 작업 루트):

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& '<WORKSPACE>/ai-review-runs/2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 run_search_tests.py --output reports/impl-full-01
```

전체 127개는 기존 79개, 이번 초점·근거 30개, root가 추가한 근거 검사 18개다. `impl-full-01`은 이미 존재하는 보존 기록이므로 재검증 시 새 출력 이름을 써야 한다.

## 알려진 한계

- 범용 한국어 의미 분석이 아니다. 열거한 상태 어미와 배경 연결 표현 밖의 문장은 분리하지 못할 수 있다.
- 여러 독립 주질문에 대해 하나의 대상을 새로 추론하지 않는다. 복수 확인 질문은 기존 파서로 돌려보내므로 복수 대상 전체의 해석을 보장하지 않는다.
- 모든 질의 대상 단어를 보수적으로 요구한다. `대피 안내판`이 후속 문장에서 `안내판`으로만 축약되거나 주어가 여러 문장에 걸쳐 생략되면 실제 근거를 놓칠 수 있다. 기존 제목-주어생략 연결 및 한 절의 제한된 수량 연결 외에는 대상 상속을 추가하지 않았다.
- 시간 함수는 유지했다. 관찰은 해당 원문에서 읽은 상태이며 날짜별 상태 변화, 예정일과 완료일의 전체 사건 순서를 재구성하는 결과가 아니다.
- 원문 연결과 업무 대상 연결이 맞아도 모든 부분 수행·전체 수행·부정 범위가 의미적으로 정확하다는 보증은 없다. 새 평가와 독립 근거 검사에서 각각 측정해야 한다.

이번 완료는 개발 시험과 회귀 검증까지다. 새 평가 성능·독립 검토·동결은 root 작업으로 남아 있다.
