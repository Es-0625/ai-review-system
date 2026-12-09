# 정식명과 품목별 업무 소유자 수정

후보 21의 서비스 6파일과 신규 회귀 시험 1파일을 고정했다. source-sha256.json의 SHA256은 6eec25a8fea380c76b080a037eec34e8acf8213ac332123fcf7033d9d7b1120f 이며 각 파일은 시험 복사본과 일치한다. 후보 15 이후 변경한 파일은 declared_work.py, document_values.py, named_search.py, test_successor_named_search.py 네 개다.

이름을 선언한 문장에서 원문의 정식명과 약칭을 함께 추출한다. 완료·승인과 속성 질문을 대조할 때 명시한 기관 수식어가 실제 업무와 일치해야 한다. 두 가격을 적은 문장에서는 각 품목의 가격을 서술하는 절에서 그 업무 소유자를 읽는다. 명시한 다른 업무의 가격을 이전 문단의 주 업무에 귀속시키지 않는다.

## 검증 결과

| 검증 | 결과 |
|---|---|
| 독립 원 14개 및 추가 4개 정상 검색 API | 18/18 일치 |
| 이전 명세 19개 및 품질 6개 정상 검색 API | 25/25 일치, 모든 공개 인용 동일 |
| 이번 구현 회귀 | 20개 메서드 통과, 정상 API 대조 66회 |
| 관련 시험 | 275/275 통과. 신규 20개 포함 |
| stage15 대비 네 개발 묶음 응답 | 288/288의 전체 data 필드 동일 |
| 직접·중첩 원문 오프셋 | 688/688 정확 |
| 세 과거 저장 묶음 재대조 | 328회, 882회, 233회 각각 공개 여부·인용 변화 0. 묶음 간 중복 포함 |

각각 60개 양성에서 공개 상위 1개 및 3개 적중 수는 AX 59·59, AZ 58·58, BB 60·60, BD 59·59다. 무정답 48개 모두 공개 결과가 비었다. 공개 결과와 충돌 목록에서 정답 밖 문서는 없었다. 이전 평가 양성 누락 50개 가운데 현재 49개를 회수했다. BD021의 정답 문서는 후보 1위고 전달 날짜 연결이 해결되지 않아 공개 미회수다. AV013/049의 공개 근거를 재확인했다.

수정 전 18회 중 2개 오지원은 implementation-16의 boundary-cases.json에 있다. 같은 본문에서 다른 기관의 승인 목적어와 양식 전체를 잘못 연결하는 추가 사례도 implementation-18에 남겼다. implementation-19와 20에서 날짜·범위 수식어의 분리 문제를 관찰한 뒤 기관명과의 경계를 조정했다. 21의 결과는 boundary-cases.json, synthetic-api-cases.json, direct-diagnostics.json, stage15-comparison.json, related.log, historical-compare.json에 보존했다.

재현 시 작업 폴더는 2026-11-19-02이며 결과 경로로 새 이름을 쓴다.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH='service;tests'
$pySearch='../2026-11-11-06/p1r-service/.venv/Scripts/python.exe'
& $pySearch -B -X utf8 reports/implementation-tools-01/check.py implementation-repeat21 current-dev promoted-dev expanded-dev recovery-dev
& $pySearch -B -X utf8 reports/implementation-tools-01/boundaries18.py reports/implementation-repeat21
& $pySearch -B -X utf8 reports/implementation-tools-01/diagnose.py reports/implementation-repeat21
```

공식 전체 시험·독립 의미 판정·새 평가의 성능 판정은 총괄 절차에서 수행한다. 이번 회차에 새 독립 입력은 열람하지 않았다.
