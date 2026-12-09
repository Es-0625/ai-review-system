# 개발 전환·원인 재현·후보 검증

> 네 작업0/4 완료 중 첫 검색 오류 보완의 일부다. 아래 개발 실행은 새 평가 각1회와 구분한다.

직전03/holdout의 bundle과 annotations를04/dev로 바이트 그대로 복사했다. 이전 dev는 body-approval-dev로 보존했다. 기존853개 ID를 새 폴더에서 실행했고, 기존41개 시험 파일은 선언된 fixture 경로·감사 합성 수치 외 의미 기대값을 유지했다.

AP047의 두 누락은 종결어만의 문제가 아니었다. E008은 ‘허가를 내줬습니다’의 높임 종결과 수신자·날짜·장소 사용 구문이 빠졌고, E012는 날짜가 있는 문서 표제가 첫 문장에 합쳐진 데다 승인 주체를 업무명에 포함했다. 본문 전용 경로에서 이를 분리하고, 질문의 ‘써도’와 본문의 ‘사용’을 대응시키며 수신자와 장소를 각각 확인했다. 짧은 수신자명은 제한된 소속 표기와 전체 단어 일치 조건에서만 허용하고, 같은 문서의 다른 신청자 이름이 겹치면 연결을 보류한다. 허구·가정·계획·전언 수식어는 줄바꿈과 정형 표제 뒤에서도 보존한다. 질문 해석, 점수식, 완료 범위, 공식 의미 검사 정의는 바꾸지 않았다.

수정 전 본문 관찰이 없던 AP047 두 쌍은 실제 개발 서비스 출력에서 모두 같은 업무의 승인 인용으로 확인됐고, 두 요구조건 표시도 supported였다. AP064의 E017은 ‘아직 허가 여부가 정해지지 않았다’는 명시적 uncertain 인용으로 추출했다. 다만 질문의 ‘그 시간’이 어느 업무를 가리키는지 확정하지 않아 제외 근거에 남겼으며, 실제 사용 인용은 없고 질문의 상태·조건 표시는 unknown이다. AP064 전체 답변을 해결했다고 세지 않는다. 같은 개발 자료의 첫 정답/상위3개는 본문37/60·51/60, 기존 메타데이터42/60·55/60, 개선49/60·57/60으로 직전과 같았다. 본문과 기존 메타데이터 원응답도 직전과 동일했다. 이번 직접 개선은 두 승인 근거의 누락 해소이며, 이 자료에서 추가 순위 상승은 관찰되지 않았다. 같은 AO/AP 자료의 전체 정답 상태 근거 회수는 직전1/42에서 이번3/42로 늘었다. 별도로 작성한 AQ/AR의0/36과 분모·원문이 달라 이를 같은 자료의 회귀율로 비교하지 않는다.

### RED/GREEN 및 기존 대조 시험 원기록

| 실행 | 메서드 수 | 통과 메서드 | 실패 단정 | 실행 오류 |
| --- | ---: | ---: | ---: | ---: |
| [approval-detail-green-01](../../PUBLICATION.md#omitted-evidence) | 14 | 14 | 0 | 0 |
| [approval-detail-green-02](../../PUBLICATION.md#omitted-evidence) | 14 | 14 | 0 | 0 |
| [approval-detail-green-03](../../PUBLICATION.md#omitted-evidence) | 16 | 16 | 0 | 0 |
| [approval-detail-green-04](../../PUBLICATION.md#omitted-evidence) | 17 | 17 | 0 | 0 |
| [approval-detail-green-05](../../PUBLICATION.md#omitted-evidence) | 18 | 18 | 0 | 0 |
| [approval-detail-prior-controls-01](../../PUBLICATION.md#omitted-evidence) | 25 | 25 | 0 | 0 |
| [approval-detail-prior-controls-02](../../PUBLICATION.md#omitted-evidence) | 25 | 25 | 0 | 0 |
| [approval-detail-prior-controls-03](../../PUBLICATION.md#omitted-evidence) | 25 | 25 | 0 | 0 |
| [approval-detail-prior-controls-04](../../PUBLICATION.md#omitted-evidence) | 25 | 25 | 0 | 0 |
| [approval-detail-prior-controls-05](../../PUBLICATION.md#omitted-evidence) | 25 | 25 | 0 | 0 |
| [approval-detail-red-01](../../PUBLICATION.md#omitted-evidence) | 14 | 6 | 9 | 0 |
| [approval-detail-red-02](../../PUBLICATION.md#omitted-evidence) | 14 | 13 | 1 | 0 |
| [approval-detail-red-03](../../PUBLICATION.md#omitted-evidence) | 16 | 14 | 49 | 0 |
| [approval-detail-red-04](../../PUBLICATION.md#omitted-evidence) | 17 | 16 | 9 | 0 |
| [approval-detail-red-05](../../PUBLICATION.md#omitted-evidence) | 18 | 17 | 54 | 0 |

한 메서드에 여러 하위 대조 단정이 있으므로 실패 단정 수와 실패 메서드 수는 다를 수 있다. 각 실패 원출력·당시 소스를 보존했다.

### 전체 후보 실행

| 후보 전체 시험 | 실행/통과 | 성공 |
| --- | ---: | --- |
| [full-tests-01](../../PUBLICATION.md#omitted-evidence) | 867/867 | True |
| [full-tests-02](../../PUBLICATION.md#omitted-evidence) | 869/869 | True |
| [full-tests-03](../../PUBLICATION.md#omitted-evidence) | 870/870 | True |
| [full-tests-04](../../PUBLICATION.md#omitted-evidence) | 871/871 | True |

후보01~04의 실제 전체 시험은 각각867/867·869/869·870/870·871/871이고, 각 후보의 서비스 시험은61/61이었다. 그럼에도 독립 명세 검토에서는 승인 문장 밖의 동명 업무, 조사 도/만, 허구·예시 수식어 경계를 발견했다. 후보01·02·03의 보호 코드와 추가 의존성84개씩을 별도 복사하고 실패 보고·RED/GREEN 원출력을 보존했다. 세 번째 검토에서 이미 탐색했던 여섯 표현이 앞선 보고에서 누락됐음이 확인돼 이를 공개하고 한 번에 보완했다. 이전 실패 보고를 탐색 전체 기록으로 취급하지 않는다. 최종 명세 대조43/43과 별도 품질 통제22/22는 통과했다. 품질 검토의 초기 탐색 기대 불일치11개와 추가적인 보수적 누락도 그대로 남겼다. 그중 기존 질문 처리에서의 모임 대상 축약, 지원하지 않는 관형어, 오늘을 이름 일부로 읽는 한계를 통제 사례와 분리했다. 서비스 로그의 시간 초과·파싱 실패 표시는 의도된 실패 처리 대조이며 서비스61개 시험의 최종 통과 여부와 구분한다.

최종 개발 실행은 [reports/dev-04](../../PUBLICATION.md#omitted-evidence), 서비스61개는 [reports/regression-04](../../PUBLICATION.md#omitted-evidence), 실제 전체 시험은 [reports/full-tests-04](../../PUBLICATION.md#omitted-evidence)이다. 선택본 생성은 새 실행이 아니다.

- [수정 전3쌍 진단](../../PUBLICATION.md#omitted-evidence)
- [실제 저장 출력3쌍 비교](../../PUBLICATION.md#omitted-evidence)
- [기준853개 실행 출처](../../PUBLICATION.md#omitted-evidence)
- [기계적 이관 검증](../../PUBLICATION.md#omitted-evidence)
- [추가 테스트 의존성 봉인](../../PUBLICATION.md#omitted-evidence)
- [최종 코드 검토](../../PUBLICATION.md#omitted-evidence)

### 재현 위치와 한계

이 실행 폴더에서 기존 Python ../2026-11-11-06/p1r-service/.venv/Scripts/python.exe를 사용했다. -B -X utf8 및 PYTHONDONTWRITEBYTECODE=1을 지정했다. 서비스61개 시험만 service 폴더에서 실행한다. 이미 사용한 결과 경로를 덮어쓰지 않으며 holdout-attempt.json이 있어 새 평가를 재실행하지 않는다.

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
& '../2026-11-11-06/p1r-service/.venv/Scripts/python.exe' -B -X utf8 run_search_tests.py --output reports/reproduction-tests-01
```

위 명령은 시험 코드 실행이며 새 평가 자료로 검색을 다시 하는 명령이 아니다. 이번 실행 이후 발견한 새 의미 실패는 코드에 소급 반영하지 않고 README의 남은 보완점에 기록했다.
