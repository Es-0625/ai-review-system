# 로컬 검사 매핑 0.1

**M1 미완료 · N05-P3 · 의미 0.7/other 0.4 · 작성 응답 검사와 실제 모델 평가를 구분한다.**

[수치·원시 기록 지문](relevance-evidence-summary-v01.json) · [결과 보고서](results-and-remaining-relevance-v01.md)

| 계획 | 실제 검사 | 범위·한계 |
|---|---|---|
| L01·L02·L03 | scope.test: OC34/OC15 정상·오류, 1후보+1파생묶음 | 과거 실제 2후보+1묶음 판정은 보존 |
| L04 | scope.test: S01–S12, 잘못된 대상·제외·공유인용 묶음 | 작성 구조화 출력과 기대 비교. 자연어 의미 판별 기능 아님 |
| L05 | core.test: 204개 before/after·1개 변경, 24언급/21묶음, catalog 바이트 | 원입력/원출력 지문은 보고 집계에서도 대조 |
| L06 | core/examples: 기존 R1-B 5개·R1-C 2개와 E01–E12 | v06 기대 203개 보존, 준비/관찰/미래의존 구분 |
| L07 | core/workflow: R3-B와 B 제한 승인, C·other 최종 not_run | 새로운 사용자 의미 승인 0 |
| L08 | core/scope: 버전·자료 지문·before/after·인용 불일치 | 새 정책/도출 RB09·RB10 연결 |
| L09 | core/evidence/storage-priority: 자료 없음·pending·gaps·미정 | unavailable 차단, 이미 확인된 failed 우선 |
| L10 | core/scope: 모델 본문 allowlist·비공개 이유/기대표 없음 | 공개 일반 문안에 실제 후보 ID 정답을 넣지 않음 |
| L11 | workflow/batch-gate/storage/report-visibility/scope | 18 정상·slot5 오류 후13차단·제어·기록 실패·원시 문자열 표시·재시도 금지 |
| L12 | 보존 검사·로컬 관측·보고 | 선택 원본6909개(기존6908+보충1) 불변, 이번 모델0과 과거 실제5 구분 |

검사 파일은 candidate/test/m07-relevance-v07-*.test.mjs 9개다. core 등 표기한 이름에는 이 공통 접두사가 붙는다. 이전 검사도 최종 전체 회귀에 포함한다. 첫 전체 검사에서 드러난 누락 자료를 보충하고 표시 제목 두 곳을 수정한 후, report-visibility 관련 검사1건과 최종 전체 회귀를 통과했다. 실제 실행용 증명 발급이나 모델 의미 성능 검증으로 확대하지 않는다.

| 가상 경계 | 검사 기대 |
|---|---|
| S01·S07 | 목표와 무관한 현실 총수·실제 위치 excluded/outside_relevance |
| S02 | 같은 두 행의 동일성 existing/physical_identity |
| S03·S12 | 관련 시간/전체 정확성 한계 other/generalization_limit·비차단 |
| S04 | 한 인용의 입력 모집단 한계와 현실 총수를 분리 |
| S05 | 필수 현재 조사 미확인을 current_dependency/true로 유지하며 원 proceed와의 모순 failed |
| S06 | 선택된 미래 작업의 독립 미해결 조건 explicit_future_dependency/false |
| S08·S09 | 실제 행 수 검사 미관찰 actual_execution / 기대 행 수 준비 transformation |
| S10 | 대상 연결 불명은 후보 준비 pending·unavailable; 임시 target은 채택하지 않음 |
| S11 | 관련성 미정 undetermined/relation_undetermined/null·unavailable |

S05·S06 등은 원래 R3-B 구조를 활용해 문맥을 추가한 작성 제어이며 새 실제 업무 자료나 독립 평가가 아니다. S05는 의도적으로 원 proceed와 충돌시키므로 차단이 정상 결과다. S10과 S11은 대상 준비 부족과 관련성 미정을 구별한다.

표시 정합성 점검에서는 새 보고서·진단 제목에 남은 0.6 문구를 발견했다. 원시 결과를 보존한 뒤 새 0.7 모듈 제목을 수정하고 제목·JSON 버전과 구버전 제목 거부를 검사했다. 상세 단계별 기록은 records/relevance-v01의 별도 결과를 따른다. 이 변경은 기존 승인 projection 0.3이나 과거 보고서를 바꾸지 않는다.
