# Task 4 공개 준비 도구의 중복 생성 오류

Task 4 보고서 공개 준비 도구는 공개 사본 21개와 전송할 Git tree, 준비 manifest를 만든 뒤 종료 코드 1을 반환했다. 선택 목록 생성기가 이미 만든 `stage-publication-expectation-boundary-checkpoint-v01.py`를 준비 도구가 다시 배타적으로 생성하려다 `FileExistsError`가 발생했다. 제품 코드·모델 평가 실패나 GitHub 전송 실패가 아니다.

원래 도구와 생성한 자료를 덮어쓰거나 전체 준비를 재실행하지 않았다. 별도 확인 도구 `records/verify-publication-preparation-expectation-boundary-checkpoint-v01.py`로 16개 로컬 원문의 해시, 공개 사본과 tree의 정확한 바이트, 21개 변경 경로, 기존 검증된 실행 도구와의 일치, 원격 게시 전 상태를 검사한다. 그 결과와 링크 검사를 통과한 경우에만 해당 준비물을 게시한다. 이 문서는 오류 원인을 보존하며, 실제 공개 완료는 별도 영수증으로 확인한다.

R3-B 미확정, 사용자 확인의 한정 범위, M1 미완료 상태는 바뀌지 않는다.
