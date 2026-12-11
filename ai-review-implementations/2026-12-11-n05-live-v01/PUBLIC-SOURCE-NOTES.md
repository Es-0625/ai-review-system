# 새 연결 소스와 공개 범위

이번 공개는 새 연결 34개 소스/계획/테스트, 계획·시작 안내·결과·선별 검사 요약을 다룬다. 원시 출력·실패 로그·중복 사본·비공개 기대표·인증 자료는 로컬에 보존한다. 공개 저장소는 독립 실행 패키지가 아니다.

새 코드의 상위 원본은 [S06 지연 연결 적용본](../2026-12-06-n05-m07-s06-latency-v01/START-HERE-latency-v01.md)의 candidate와 계획/자료 묶음이다. 기존 `v06`, `controller-v06`, `controller-latency-v01`, `controller-s06-latency-v01`, `transport`, `evaluation`, `preparation`, `src`, `plan-v06` 등을 상대 경로로 재사용한다. 새 폴더의 공개 사본에 이 상위 전체를 중복 복제하지 않았다. 로컬에는 선택된 사본과 의존 자료가 존재하지만 일부 외부 정답표 12개는 외부 의존으로 남는다.

합성 검사는 테스트 소유 사본의 provenance·appserver·runtime-operations 3개를 대체한다. 테스트 파일에 그 대체와 실제 외부 호출 0을 명시한다. 합성 결과의 live 분기 카운터·가상 권한·작성된 로컬 증거를 운영 준비나 실제 모델 정확성으로 사용하면 안 된다.

로컬 원본 지문은 공개 사본의 실행 보증이 아니다. 공개 시 개인 경로를 치환하는 경우 공개 바이트 지문은 이번 publication-update 명세를 따른다. 원시 근거 위치는 선별 요약의 경로/지문으로 남기며 [공개 정책](https://github.com/Es-0625/ai-review-system/blob/main/PUBLICATION.md#omitted-evidence)을 적용한다.
