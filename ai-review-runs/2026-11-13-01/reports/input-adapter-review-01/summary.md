# 입력 어댑터 독립 검토

**통과. 알려진 차단 문제 없음.** 실제 입력·정답을 읽거나 어댑터/빌더를 실제 실행하지 않은 소스 및 샌드박스 검토다.

승인 대상: `holdout/authoring/materialize_normalized_inputs.py`
SHA-256: `fd41bf927816dbbbe5c924d4c082e13f1739bc826395011f95d4d76667e5e41b`

- 가짜 빌더와 합성 입력을 사용한 **14개 시나리오가 모두 기대대로 동작**했다.
- 원래 다섯 읽기 경로만 docs/metadata/queries normalized 및 catalog/focus owner-context 파일로 바뀐다. gold-review와 runtime 경로는 그대로다.
- 동결 빌더의 main과 기존 validate·annotation·PDF 코드 경로를 유지한다. 검증 실패와 최종 validation 미통과는 별도 실패 기록을 남기며 성공으로 처리하지 않는다.
- 기존 최초 열람 기록과 첫 실패 기록을 보존한다. 기존 bundle·holdout manifest·검색 시도·두 번째 materialization attempt가 있으면 진행하지 않는다. builder read/write 함수는 실패 시에도 복원한다.
- 발견한 A1 파일집합 누락을 수정해 authoring 파일 추가·변경도 전후 전체 해시 map 대조에서 차단한다. 동결 코드 **40개는 변경되지 않았다**.

정규화와 owner-context 주석 변환의 의미·정답 보존은 별도 입력 QA 범위다. 실제 PDF·실제 annotation 유효성, 입력 동결과 검색은 실행하지 않았다. 승인된 어댑터 및 최종 입력을 첫 검색 전 holdout manifest에 포함해야 한다.

상세 근거는 [summary.json](../../../../PUBLICATION.md#omitted-evidence)과 [최종 샌드박스 결과](../../../../PUBLICATION.md#omitted-evidence)에 있다. 최초 실패·probe를 보존했으며 모든 검토자 쓰기를 중지한다.
