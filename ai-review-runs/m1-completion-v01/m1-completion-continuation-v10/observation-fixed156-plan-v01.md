# 새 관측 평가 156개 고정 계획 0.1

**검토를 통과한 진입점 v02로 별도의 첫 실제 시험을 실행한다. 고정26종×3회×후보·기준선=156개이며 과거 시험을 이어 붙이지 않는다.** 사용자의 기존 ‘1차목표까지 진행하자’ 실행 요청을 적용한다. D10/D11 한정 의미 확인과 A안 선택을 전체 출력이나 M1 승인으로 확대하지 않는다.

[구성요소 결과](observation-entrypoint-local-result-v01.md), [명세 PASS](observation-entrypoint-spec-review-v02.md), [품질 APPROVED](observation-entrypoint-quality-review-v01.md)를 전제로 한다. 원 입력·사용자 답변·순서·4쌍의 R02 확인은 유지한다. scope v05의 명시된 검사 측 변경과 공통 지침 v03, 실행 연결 v02·source/proof v02를 사용한다.

1. 고정 파일·검토·보존 증거의 해시를 재확인한다. 실제 소스·8개 역할 proof와 운영 보조물의 바이트도 고정한다.
2. 원 의미 채택 자료로 새 prepare를 한 번 실행한다. 원 runtime 경로·해시·버전 확인 및 권한·제어·Worker 입장 검사가 통과해야 coordinates를 저장한다.
3. 새 execute를 한 번 실행한다. 실제 환경·전송 사전검사 후 통과한 경우에만 고정 순서의 모델 비교를 시작한다.
4. 모든 stdout/stderr/exit와 원 산출물을 별도 폴더에 보존한다. 실행 중 고정 입력·기대값·프롬프트를 바꾸거나 같은 stage를 재시도하지 않는다.
5. 관측·품질·동일 입력 반복·표현 동등성·조건 변경·후보/기준선·비용을 분리하여 집계한다. 미완료·불가·미확정도 그대로 기록한다.

원시 고정 목록과 단계별 기록은 `observation-fixed156-v01`에, 실제 모델 결과는 `wholeflow-observation-actual-v01`에 남긴다. 공개본에서는 원시 로그·인증 정보·개인 경로·중복 사본을 제외한다. `run-observation-fixed-stage-v01.py`는 verify/prepare/execute의 명령과 파일을 확인하고 각 stage 폴더를 배타적으로 생성한다. 이 helper는 생산 suite 58개의 일부가 아니며 기존 capture wrapper의 실행 폴더 경로만 변경했다.

완전한 FINAL 출력·검사가 있는 품질 violation/undetermined는 A안에 따라 실패/미확정 관측으로 남기고 다음 독립 사례를 허용한다. 그 보고서는 채택·전달하지 않는다. F01·중간 질문·형식·전송·검사 누락·현재 제어·보존 오류는 전체 중단하고 남은 항목을 not_run으로 둔다. 실패한 실제 시험은 CLOSED로 보존하며 새 고정 시험의 성공 결과와 합산하지 않는다.

156개 모두 현재 신뢰할 수 있는 관측일 때만 ‘관측 완료’로 표시한다. 이는 품질 통과가 아니다. 52개 반복군, 78개 후보/기준선 쌍과 R02/R03 위치를 대조하며 비교할 근거가 없으면 null로 둔다. 중대한 오류·의미 정확성·비열등성은 별도 판단한다. 이 개발 비교 이후 분리된 새 자료와 필요한 한정 의미 확인, AC01–AC08 최종 확인이 남는다.

일관성 → 정확성 → 비용관리. 비용 record_only, 자동 재시도0, 임의 전체 실행 시간 제한 없음. R3_B=undetermined · user_final=not_run · approval_expanded=false · M1_complete=false.
