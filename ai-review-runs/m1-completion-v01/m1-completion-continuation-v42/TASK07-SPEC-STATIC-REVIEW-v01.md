# Task 7 정적 SPEC 검토 — 최종 로컬 검증 진행 가능

**STATIC PASS**다. `TASK07-FREEZE-v04.json`에 고정된 Node 197개·Python 32개·cold CLI 6조건의 로컬 검증을 진행할 수 있다. 이는 최종 SPEC PASS가 아니다. 미해결 Critical 0건·Important 0건이며, 완료된 원시 결과·실제 비활성 준비와 재검사·최종 self-review/PINS 대조는 남아 있다.

| 정확한 대상 | SHA-256 | 바이트 |
| --- | --- | --- |
| `TASK07-FREEZE-v04.json` | `ff1544a62b7f3fbdd2817455a8d8e9f798947dd3611c4177d221cb38c8dbbccc` | 258210 |
| source manifest | `26bb60ecb35b69529264d1db520a7f27840cc85416766878e9fe0bad1e530be7` | 193432 |
| prepared plan | `da7d3f59a9053117157d0c9a2b77e1036f3410d430d0db2621ede1646fd8c596` | 60650 |
| profile | `24d0229be54400fe355b0d0055d58377c17450e950b855ed883c2bb90d8171f2` | 1875 |
| component source inventory | `0fa4629b2696bcbdc86c739cfb7ed2efe5b9bcef707fafe3d6d42ebc3cfaef8a` | 14555 |
| `TASK07-check-v04.py` | `d72aebf2d16be084b84ea0f0d1eddf10ca0e638de3e18e0599a1dfcdc98548ca` | 8859 |
| `TASK07-cold-cli-v04.py` | `d7cf57dde4ce22ff863021d15e271d64aea7823fb626691d54db7c4d9a039aa9` | 10267 |

독립 전체 정적 감사는 `TASK07-SPEC-static-v02.json`(SHA-256 `73f0e65e85ee0c0eedb17884215943097ad7da0df4459db34b4942e9d3955d5a`, 21211바이트)에 있다. 이 감사가 검사한 FREEZE-v03과 v04의 소스·네 anchor·629개 고정 참조·88개 snapshot·검사 계약·실행 명령·개수가 모두 같은지 다시 대조했다. v04 helper 두 개는 실제 지문·구문·변경 내용을 별도 확인했다. 연결 기록은 `TASK07-SPEC-STATIC-CLEARANCE-v01.json`(SHA-256 `0930c25c262134b821bb0ab93c4465342181079c6c313f6b23481799edda966e`, 4907바이트)이다.

| 원래 검토 항목 | 정적 확인과 아직 필요한 실행 근거 |
| --- | --- |
| 원본 보존 | before source 80개·현재 source 88개와 snapshot, 외부 참조 226개, 보호 4개, C40 helper 지문을 대조했다. 변경 14개·유지 66개·추가 8개·삭제 0개다. 과거 원본 목록의 정확한 참조를 유지하며 10949개 fixture 전체를 다시 열거하지 않았다. |
| 전체 소스 연결 | manifest 626개, 상대 import 1490개, computed import 16곳, module-relative URL 59곳(Worker 10곳), 선택 보조 코드 5개, 명시된 프로세스 경계 10곳을 대조했다. 자료 container 9개와 adoption의 역사 참조 631개를 구분했다. |
| component와 최종 연결 | 보호 renderer가 요구하는 source-files/dependency-files의 `final_wholeflow_closure=false`를 유지한다. authoritative manifest·profile·preparation-inputs의 true와 의미를 구분하며, 현재 실제 파일 및 네 anchor가 연결된다. |
| 순환 없는 근거 | source manifest → prepared plan → component inventory 순서와 이후 별도 proof/evidence/coordinates 구조를 확인했다. 미래 실행 증거를 정적 소스에 넣지 않는다. |
| 실제 검사 결합 | 197/32/6의 파일·이름·명령·계약이 고정되어 있다. 최종 plan/snapshot은 실행 전에 생성하고, 실제 완료된 raw/exit/guard/source 재대조는 최종 검토에서 확인한다. 현재 숫자는 통과 개수가 아니다. |
| 결과 형식 | 기존 raw를 유지한 정확한 TAP byte slice와 별도 오류 JSON 검증을 사용한다. Python unittest와 기대 종료 1의 cold CLI는 별도 형식이다. 실제 원시 출력은 완료 후 확인한다. |
| 8개 역할 | 기존 ordinary/exact 8-role inspector가 유지된다. 같은 통합 실행은 한 번만 집계하며 source binding을 문장 단위 실행 coverage로 표현하지 않는다. |
| 고정 평가 계획 | 원 26개 사례·3회 반복·156개 순서·답변 원장을 포함한 자료 참조와 정책 조건은 그대로다. 역사 기대와 새 applied expectation, 한정 확인은 별도다. |
| 모델 입력과 기대값 | 네 모델 입력 생성 시작점의 import graph 69개에서 checker/applied-expectations/scoped-confirmations import가 없다. 호스트 지문 검사와 모델에 전달하는 내용을 구분했다. |
| 정상 비활성 준비 | 새 소유 경로·정확한 proof/evidence만 받는 코드와 pause/authorized=false 제어 생성을 확인했다. 실제 정상 준비 및 `inspectPrepared` 재검사는 남아 있다. |
| 잘못된 준비 차단 | 누락·변경된 지문/계획/근거 차단과 고정 guard 7개·Python guard 1개의 완전한 형태 검사를 확인했다. collector는 가드/관측이 불완전하면 호출 수를 null·미검증으로 기록한다. Task6 capture→보호된 lazy load·복원 코드와 보호 helper는 그대로다. |
| 완료와 한계 | 자연어 정확성·실제 환경·M1 완료를 주장하지 않는다. 과거 물리 symlink EPERM은 여전히 OS 지원 검증으로 바꿀 수 없다. 실제 비활성 준비, 최종 패키지와 PINS가 남아 있다. |

S7-SPEC-001은 누락 Worker 2개 및 프로세스 보조 코드·후속 Python 로더를 경로별 지문으로 포함하고 누락/교체 회귀 검사로 보완했다. S7-SPEC-002는 immutable preload가 허용하는 `task06-cold-g107-*` 형식과 여섯 조건을 맞추고, 완전한 관측 전에는 0을 기록하지 않도록 고쳤다. 이 두 발견의 정적 해결과 실제 최종 검증 성공은 구분한다. 이전 발견 v01–v03과 취소·실패 결과는 보존한다. 독립 감사 helper v02의 Python 인용부호 구문 오류는 helper v03에서 수정했으며 두 파일을 보존했다. 제품 실패나 제품 테스트로 집계하지 않는다.

v04 collector는 이미 고정한 guard 경로와 source 목록을 직접 읽고, cold fixture도 새 소유 경로의 세 디렉터리만 읽는다. fixture 전체 재귀 순회나 junction을 따라가는 수집으로 바꾸지 않았다. 검토자는 제품·모델·probe·인증·grant·실제 선택 runtime 실행 파일을 실행하지 않았다.

이 판정은 허용된 로컬 검증의 진행 가능성만 다룬다. `R3_B=undetermined`, `user_final=not_run`, `approval_expanded=false`, `M1_complete=false`, `closed_trial_resume=false`, 자동 재시도 0을 유지한다. N 소스 읽기 lease는 최종 증거 검토까지 유지하며 제품 파일 수정은 하지 않는다.
