# 개발 전환과 본문 승인 근거 보완

> 네 작업 0/4 완료: 검색 오류 보완 진행 중. 아래는 개발 검증 기록이며 새 평가 결과와 구별한다.

직전 2026-11-18-02의 holdout/bundle 및 annotations를 dev로 복사했다. 이전 dev는 permission-query-dev로 옮겨 보존했고 나머지 기존 fixture와 원본 40개 시험 파일의 의미 기대값도 유지했다. 허용된 경로·합성 개수 변경은 바이트 단위로 검사한다.

## 고정 대상과 결과

직전 저장 출력에서 미관찰 승인 참조와 질문 형식·요구 상태 검사를 통과한 행을 결합해 12쌍을 사전 고정했다. 이는 질문 9개, 문서 9개, 고유 근거 10개다. 상태 질문 형식이 맞는다는 사실은 실제 업무명을 완전히 이해했다는 뜻이 아니다.

| 개발 대상 | 수정 전 | 최종 후보 04 실제 실행 |
| --- | ---: | ---: |
| 본문 승인·거절 사실 추출 | 0/12 | 12/12 |
| 같은 업무·인용 상태까지 일치 | 0/12 | 10/12 |
| 업무 연결된 고유 근거 | 0/10 | 10/10 |
| 공개 질문 제약 출력 보존 | 기준 72개 | 72/72 |

AN003의 AM005/EV007, AM026/EV040 두 쌍은 잔교등과 수변잔교 야간 안전등의 동등성을 뒷받침하는 본문 단서가 없어 제외 근거로 남았다. 같은 두 근거는 명시적 업무명을 쓴 다른 질문에서 회수됐다. 조건 판정이 참조와 일치하는 것에는 unknown·contradicted도 포함되므로 전체 질문에 답했다는 지표로 해석하지 않는다.

본문 전용 승인 문법과 source-only 검색 연결만 변경했다. 이유·조건·보고자 문맥을 확인하고, 접수·계획·가정·풍문·부정된 보고·다른 업무·의문문을 확정 승인으로 승격하지 않는 대조를 추가했다. 문장 발생 위치와 종결 부호를 보존해 같은 질문 문장과 평서문이 반복돼도 사실성을 각각 검사한다. 질문 상태 문법·순위 점수식·완료 범위·무정답 정책·공식 의미 검사 정의는 유지했다.

## 실제 개발 실행

| 후보 | 검색 시험 | 서비스 시험 | 개선 검색 첫 정답 | 명세 검토 |
| --- | ---: | ---: | ---: | --- |
| 01 | 843/843 | regression-02: 61/61 | 48/60 | 실패: 다른 업무 연결·풍문·의문/중복·보조 fixture 기록 |
| 02 | 847/847 | regression-03: 61/61 | 48/60 | 실패: 연결 술어와 뒤 업무를 이유 설명으로 흡수 |
| 03 | 850/850 | regression-04: 61/61 | 48/60 | 명세 통과·품질 실패: 첫 줄을 버리며 불확실 문맥 손실 |
| 04 | 853/853 | regression-05: 61/61 | 48/60 | 명세 대조37개·품질 대조16개 통과 |

직전 같은 자료의 개선 검색은 첫 정답 47/60, 상위3개 54/60이었다. 최종 후보04는 48/60·54/60이다. 본문 30/60·45/60과 기존 메타데이터 33/60·47/60의 원응답은 직전과 동일했다. 첫 정답 개선은 AN044 한 건이며 이 개발 비교가 이번 코드 변경의 직접 대조다. 새 자료에서 개선 검색과 기존 메타데이터의 차이는 누적 개선 전체의 차이다.

regression-01은 root가 서비스 시험을 잘못된 작업 폴더에서 실행해 검색 시험 825개를 발견하고 2개 가져오기 오류가 발생한 기록이다. 실제 서비스 61개 실행으로 간주하지 않는다. 코드 변경 없이 service 폴더에서 실행한 결과를 별도로 보존했다. 정상 서비스 시험의 timeout 출력은 의도된 실패 처리 시험이며 최종 결과 61/61과 구별한다.

## 실패부터 확인한 신규 시험

| 기록 | 실행 메서드 | 통과 | 실패 단정 | 가져오기 등 오류 |
| --- | ---: | ---: | ---: | ---: |
| [body-approval-red-01](../../PUBLICATION.md#omitted-evidence) | 11 | 1 | 21 | 0 |
| [body-approval-green-01](../../PUBLICATION.md#omitted-evidence) | 11 | 6 | 16 | 0 |
| [body-approval-green-02](../../PUBLICATION.md#omitted-evidence) | 11 | 10 | 2 | 0 |
| [body-approval-green-03](../../PUBLICATION.md#omitted-evidence) | 11 | 10 | 1 | 0 |
| [body-approval-green-04](../../PUBLICATION.md#omitted-evidence) | 11 | 11 | 0 | 0 |
| [body-approval-red-02](../../PUBLICATION.md#omitted-evidence) | 15 | 11 | 4 | 0 |
| [body-approval-green-05](../../PUBLICATION.md#omitted-evidence) | 15 | 15 | 0 | 0 |
| [body-approval-red-03](../../PUBLICATION.md#omitted-evidence) | 19 | 16 | 9 | 0 |
| [body-approval-green-06](../../PUBLICATION.md#omitted-evidence) | 19 | 19 | 0 | 0 |
| [body-approval-red-04](../../PUBLICATION.md#omitted-evidence) | 22 | 20 | 8 | 0 |
| [body-approval-red-05](../../PUBLICATION.md#omitted-evidence) | 22 | 19 | 9 | 0 |
| [body-approval-green-07](../../PUBLICATION.md#omitted-evidence) | 22 | 22 | 0 | 0 |
| [body-approval-red-06](../../PUBLICATION.md#omitted-evidence) | 25 | 22 | 14 | 0 |
| [body-approval-green-08](../../PUBLICATION.md#omitted-evidence) | 25 | 25 | 0 | 0 |

한 시험 메서드에 여러 하위 단정이 있어 실패 단정 수가 실패 메서드 수와 다를 수 있다. 독립 검토에서 실패한 후보 01·02·03의 보호 파일·보조 의존성은 candidate-01-archive와 candidate-02-archive 및 candidate-03-archive에 원본 해시와 함께 보존했다. 개별 RED/GREEN 실패의 코드·시험 스냅샷도 해당 source 폴더에 남아 있다.

## 재현 위치와 자료

실행 위치는 이 실행 폴더다. Python은 ../2026-11-11-06/p1r-service/.venv/Scripts/python.exe를 사용하고 모든 실행에 -B -X utf8 및 PYTHONDONTWRITEBYTECODE=1을 적용했다. 서비스 회귀만 service 폴더에서 수행한다. 이미 사용한 결과 경로를 다시 쓰지 않는다. 기존 holdout-attempt.json이 있으면 새 평가를 재실행하지 않는다.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 run_search_tests.py --output reports/reproduction-tests-01
```

이 명령은 검색 검증 코드의 단위/통합 시험이며 새 평가 검색 3방식의 재실행이 아니다. 결과 원본은 아래 링크로 확인한다.

- [사전 고정 12쌍](../../PUBLICATION.md#omitted-evidence)
- [후보04 로컬 진단](../../PUBLICATION.md#omitted-evidence)
- [후보04 실제 서비스 출력 대조](../../PUBLICATION.md#omitted-evidence)
- [기존 시험·보호 의미 경계 검사](../../PUBLICATION.md#omitted-evidence)
- [개발 원응답](../../PUBLICATION.md#omitted-evidence)
- [개발 전체 후보 설명](../../PUBLICATION.md#omitted-evidence)
- [실제 853개 시험](../../PUBLICATION.md#omitted-evidence)
- [실제 61개 서비스 시험](../../PUBLICATION.md#omitted-evidence)
- [초기 실행 위치 오류](../../PUBLICATION.md#omitted-evidence)
- [실패 후보01 보존](../../PUBLICATION.md#omitted-evidence)
- [실패 후보02 보존](../../PUBLICATION.md#omitted-evidence)
- [최종 명세 검토](reports/spec-review-04/review.md)

추가 품질 보완에서는 첫 줄을 일괄 제거하지 않고 정규화된 원문 전체에서 승인 문장과 위치를 읽었다. 미확인 수식어의 줄바꿈 대조와 실제 문장의 줄바꿈 대조를 분리했다. 경계를 판별할 수 없는 설명형 제목은 보류할 수 있다.

- [실패 후보03 보존](../../PUBLICATION.md#omitted-evidence)
- [최종 품질 검토](reports/quality-review-02/review.md)
- [보조 진단 모듈과 사전 JSON의 실행 전후 보존](../../PUBLICATION.md#omitted-evidence)
- [독립 사후 의미 검토](reports/post-evaluation-semantic-review.md)
