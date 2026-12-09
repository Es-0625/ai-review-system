# 업무 근거 결합 수정 및 검증

서비스 소스 6개와 신규 시험 1개를 고정했다. 파일별 SHA256과 실행 시점 복사본 비교 결과는 source-sha256.json에 있다. 목록 SHA256은 5fb92335ece94313b560363f341c6e24e2d7ce4ef8cb204d474c73625df8fd3e 이다.

독립 사전 검토의 정상 서비스 14개를 이전 구현으로 재현하자 7개가 오지원이었다. 같은 변경 전의 신규 17개 시험에서 하위 대조 실패 9개가 나타났다. implementation-11에 둘 다 보존했다. 첫 편집에서 생긴 Python 구문 오류 원문도 같은 폴더에 남겼다. implementation-12는 14개를 복구했지만 업무에 속한 양식·항목까지 다른 업무로 분리하여 BD 5문항이 추가로 누락됐다. 원문의 동일 업무와 반복 동작을 연결해 복구했다. implementation-14에서는 소유격 대신 처소격으로 업무를 밝힌 입회자 오지원을 보존했다.

- 명시한 다른 업무의 완료 사실이나 입회자를 문서 첫 업무에 붙이지 않는다. 새 업무의 명칭만 등장해도 해당 사실의 목적어 또는 역할 소유자로 쓰였으면 문서의 이전 업무 연결을 종료한다. 해당 업무의 양식과 항목을 더 좁히면서 실제 행위가 같은 경우에는 그 원문 연결을 유지한다.
- 한 요청에 병렬로 요구한 항목 중 해석되지 않은 항목이 남으면 부분 응답을 채택하지 않는다. 속성 질문의 승인·전체 완료 조건도 같은 업무의 일치 사실을 요구한다. 긍정 답변에 해당 조건 원문을 condition_evidence로 넣는다.
- 두 품목의 비용은 각각 실제 값으로 단정된 서술 또는 합산·지출 증빙이 있을 때만 답변한다. 항목별 값 앞뒤를 검사하고 미확인 전언과 명시 부정은 금액 근거에서 제외한다.

## 실행 결과

| 개발 묶음 | 공개 H1 | 공개 H3 | 후보 H1 | 후보 H3 | 무답 빈 결과 |
|---|---:|---:|---:|---:|---:|
| AX | 59/60 | 59/60 | 60/60 | 60/60 | 12/12 |
| AZ | 58/60 | 58/60 | 59/60 | 60/60 | 12/12 |
| BB | 60/60 | 60/60 | 53/60 | 60/60 | 12/12 |
| BD | 59/60 | 59/60 | 59/60 | 59/60 | 12/12 |

네 묶음의 stage10 응답 data 288개가 동일하다(stage10-comparison.json). 직접·중첩 원문 오프셋 688개가 모두 맞는다. 독립 사전 검토 14개와 이전 25개는 모두 정상 API에서 통과했고 이전 25개 인용도 그대로다(boundary-cases.json). 신규 17메서드에 대응하는 API 45회와 관련 272메서드가 통과했다. 관련 272에는 신규 17개가 포함된다. 과거 세 집합 328/882/233에는 중복이 있으며, 각각의 공개 판정·근거 변경은 없었다. 이전 독립 평가의 양성 누락 50개 중 49개를 현재 개발에서 회수했다. BD021은 문서 BC035의 전달 날짜를 연결하지 못해 공개 결과에서 누락됐다. 후보 순위는 1이다. 원래 AV013·AV049 양성 증거를 재확인했다. 추적 스크립트 첫 호출에서 개발 파일 생성이 끝나지 않아 일부 산출물만 남았고, trace-retry에서 독립 경로로 다시 완료했다.

## 재현

작업 위치는 2026-11-19-02이다. 다음 명령의 출력 경로는 아직 존재하지 않는 reports 하위 폴더여야 한다. 정식 평가 입력은 사용하지 않는다.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONPATH='service;tests'
$pythonSearch='../2026-11-11-06/p1r-service/.venv/Scripts/python.exe'
& $pythonSearch -B -X utf8 reports/implementation-tools-01/check.py implementation-repeat current-dev promoted-dev expanded-dev recovery-dev
& $pythonSearch -B -X utf8 reports/implementation-tools-01/boundaries.py reports/implementation-repeat
& $pythonSearch -B -X utf8 reports/implementation-tools-01/public_checks.py reports/implementation-repeat
& $pythonSearch -B -X utf8 reports/implementation-tools-01/diagnose.py reports/implementation-repeat
```

새 입력의 독립 성능은 아직 측정하지 않았다. 이 결과는 구현 담당 개발 점검이며 공식 전수 의미 판정과 전체 상속 시험은 총괄이 연결한다.
