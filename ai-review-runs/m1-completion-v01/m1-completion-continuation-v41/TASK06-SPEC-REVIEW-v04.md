동결된 Task6 v04의 **SPEC 판정은 PASS**다. 해결되지 않은 Critical·Important 사항은 0개다. QUALITY Q-01의 비동기 출력 중 취소 문제를 새 동결 소스·원시 로그·독립 관찰로 확인했다. 이 판정은 사양 검토에 한정된다. 같은 후보의 새 QUALITY 검토와 루트의 저장 증거 확인·Task6 종료 판단은 별도다. 사용자의 “이거까지만 하고 종료” 요청에 따라 Task7 및 M1 후속 진행은 중단 상태로 유지한다.

검토 대상은 TASK06-PINS-v04.json, SHA-256 `9ac69d2dead1761c8bf7b1fdfa9aca369e9ff97d1575e5e3dc00659c9eef7058`, 280589바이트다. 최종 기계 증거는 TASK06-SPEC-EVIDENCE-v04.json(schema M1-TASK06-SPEC-EVIDENCE-0.4, SHA-256 `157259a61f36b5f46079f55fd5268a093fdbf8d84d4e6d798c300aa7610af235`, 61549바이트)와 TASK06-SPEC-ARTIFACTS-v04.json(schema M1-TASK06-SPEC-ARTIFACTS-0.4, SHA-256 `a58309cb3e8dda2f2f7632af0434ba0fb9df715c4d3d6c1f6c6d99e1a954979f`, 6735바이트)에 있다. 파일의 경로·해시·크기 조합 12119개를 검증했으며 verification_errors는 빈 배열이다. 파일 수, 테스트 수, 과거 검증 횟수는 합산하지 않았다.

| 검토 사항 | 확인 결과 |
| --- | --- |
| Q-01 늦은 취소 | prepare completion에서 publishResult를 await한 직후 signal.throwIfAborted를 호출한다. 정상 AbortSignal이 출력 대기 중 취소되면 result-publication 실패로 처리하고 복원을 시도한다. |
| 원인·복합 실패 | 최초 취소 이유의 객체 동일성과 오류 순서를 유지한다. 복원 실패는 restoration 단계로 추가된다. 복원이 확인되면 evaluation_authorized=false, 실패하면 null이다. |
| 성공·부분 출력 | 취소 없는 성공은 활성 제어를 유지한다. 이미 작성된 readiness·options·출력 바이트는 실패 이후에도 덮어쓰지 않는다. |
| 변경 범위 | 제품 동작 변경은 prepare wrapper의 위 검사 한 줄이다. 테스트 1개 파일과 메타데이터 5개를 포함해 v03 대비 source 7개 변경·73개 동일이다. 7개 diff를 원본 snapshot에서 다시 생성해 일치시켰다. |
| 적용 경계 | 유효한 signal을 받는 exported API 범위다. 직접 CLI에는 signal 인수가 없으며 새 CLI 옵션·권한 우회·정책 완화가 없다. |

새 독립 관찰 TASK06-SPEC-CANCEL-PROOF-v04/result.json은 SHA-256 `7f341cb975fa8cb717d556bc273c8fb8f2be010b7fae11298207ebe765058577`, 14360바이트다. 가드가 있는 로컬 Node 관찰에서 C41의 합성 fixture만 사용했다. 다음 4개 조건이 모두 통과했으며 제품 suite 테스트 수에 더하지 않았다.

| 독립 조건 | 관찰된 결과 |
| --- | --- |
| 조기 취소 | 활성화·출력 0회, 복원 1회, 원래 바이트 일치, source-binding 단계, 최초 이유 보존 |
| 출력 대기 중 취소 | 활성화 → 출력 시작 → 취소 → 출력 정상 종료 → 복원 → API 거부 순서, 복원 1회, 원래 바이트 일치, 권한 false |
| 늦은 취소와 복원 실패 | 복원 시도 1회, 원래 바이트 미복원, result-publication·restoration 순서, 두 오류의 동일성·순서 보존, 권한 null |
| 정상 성공 | 출력 완료 후 성공, 복원 0회, 합성 활성 제어 유지 |

독립 관찰의 evaluator·model·probe·auth 호출은 모두 0이고 forbidden_attempts는 빈 배열이다. 정상 성공 fixture의 authorized=true는 합성 API 관찰값이며 실제 준비·실행 grant가 아니다. 수집기 exit 0과 빈 stderr는 관찰 도구의 완료를 뜻한다.

최종 제품 증거도 source 80개가 모두 같은 동결본임을 확인했다. TASK06-SPEC-RAW-v04.json의 원시 검증은 TAP·unittest·CLI 관찰 내용을 해석하고 786개 descriptor 조합을 대조했다. 현재 패키지 검증은 그 source 목록과 최종 PINS를 다시 연결했다. 메타데이터는 최종 테스트 snapshot에 반영돼 있다.

| 검증 단위 | 최종 원시 증거 | 해석 |
| --- | --- | --- |
| Node | TASK06-green-007-node/result.json, 59/59, exit 0 | 취소 3개 회귀와 기존 보호·소스·인벤토리 검증 |
| Python | TASK06-green-006-python/result.json, 32/32, exit 0 | subprocess.run mock, 실제 자식 실행 0; unittest 정상 진행 출력은 stderr 사용 |
| 직접 Node CLI | TASK06-cold-cli-green-003/result.json, 보호 조건 6/6 | 로컬 프로세스 6개 각각의 제품 exit 1은 주입 오류의 기대값이며 제품 평가 성공이 아님 |

최종 guard 9개는 Node 2개, Python 1개, cold CLI 6개로 구분한다. Node 두 기록은 같은 프로세스 범위가 겹친다. 테스트·guard·프로세스·소스 수와 기존 Task5 123/123 및 C40 역사 수를 합산하지 않는다. 모델 호출이 없는 가드 검증과 테스트 내부의 합성 receipt 숫자도 구분한다.

이전 I-01·I-02 보호는 유지된다. 직접 prepare/evaluate × downstream source-manifest·prepared-plan·preparation-inputs의 6개 실제 보호 operation 관찰은 snapshot capture 후에 오류를 만나고, evaluator 0·복원 1회·원래 바이트 일치·예상 단계/원인을 기록한다. 단순 import 성공만으로 판정하지 않았다. 실제 운영 파일을 삭제·변경하는 방식의 오류 주입은 없다. lazy dependency loading은 보호 operation 안에서 await되며, recordWriter·signal 검증·listener 설치도 보호 범위 안이다. writer 초기화 실패 때 completion/result 기록은 독립적으로 시도하고 첫 원인과 추가 오류를 보존한다. 설치한 listener만 정리하는 동작과 invalid API signal·EACCES·복합 초기화 회귀가 최종 Node 증거에 포함된다.

신뢰 가능한 최소 소유권 capture, 고정 절대 live target, 소유한 원래 control/snapshot의 바이트·descriptor 결합은 바뀌지 않았다. stale downstream 입력은 capture 이후 보호된 경로에서 거부되고 복원되며, 잘못된 소유권·redirect·손상 snapshot은 쓰기 전에 거부된다. Node/Python의 이 경계, 신규 record의 배타적 생성, 소유한 신규 execution 경로 제한, once-only evaluation 및 retries=0은 유지된다. 원래 inactive control과 현재 active control의 바이트가 다를 수 있다는 계약도 유지된다. active 유지 조건은 전체 준비 성공이고 run 경로는 성공 여부와 무관하게 복원을 시도한다.

Python 부모는 v03와 바이트가 같다. permission 기반 원래 제어와 실제 workspace cwd·Node target, command/log/spawn/close/result 실패 보호, raw bytes·nonzero exit·호출 최대 1회·CREATE_NO_WINDOW·import 무실행 계약을 최종 mock 검증에 연결했다. U-01의 preservation-before 파일 safe_path 선검증 순서는 단위 수준으로 확인된 상태를 유지한다. 물리적인 파일 symlink 재현은 기존 EPERM으로 여전히 미확인이다. 이 한계를 파일시스템의 지원 여부나 실제 공격 성공으로 바꾸어 해석하지 않았다.

보존 검증은 최초 before snapshot 355개와 현재 동일한 348개, 허용된 기존 메타데이터 변경 7개를 구분했다. v03 변경 전 source snapshot 80개와 완료 문서 snapshot 109개도 대조했다. 과거 원본 그룹의 현재 고유 파일 331개는 그룹 간 중복이 있으므로 단순 합산하지 않는다. v04 evidence 10949개 파일과 junction 20개를 검증했고 링크를 따라가지 않았다. v01 4814/8, v02 7169/12, v03 8963/16은 겹치는 역사 인덱스다.

외부 pin 226개는 v03와 동일하고 finite phase manifest는 569개다. 원 26개 사례·156개 일정, answer ledger 및 비교한 정책 필드는 원 fixed plan과 같다. 보호 4개 파일과 C40 공유 helper도 원래 바이트를 유지한다. C40 helper는 SHA-256 `51bafb2ad7eb6c93f506f34890648926b8a8e9b5ebedd6ff58c8889403eee158`, 1443바이트다. A/C40 파생 diff 4개도 재생성해 일치시켰다. 이 수는 Task7의 최종 전체 의존성 폐쇄를 뜻하지 않는다.

최초 QUALITY Q-01 실패 proof는 SHA-256 `b5985799ccd2d9babf4a616a6669fd48d61507a0b50ddbe9d58c3c4d1d57ea73`, 5428바이트로 그대로 보존했다. SPEC v01/v02 NEEDS_REPAIR와 v03 PASS, 초기 QUALITY NEEDS_REPAIR, 모든 이전 RED·수집기 오류를 고쳐 쓰지 않았다. Q-01 RED의 늦은 취소 2개 실패와 stale metadata 3개 실패도 구분한다. 수정 전 역사 PASS가 새 후보 PASS를 대신하지 않는다.

최종 self-review와 result 문서는 UTF-8 한글 각각 982자·1075자, replacement 문자와 literal question mark 모두 0이다. v03의 손상 문서와 교정 문서는 모두 보존했다. helper 작성·패키징의 인용/문자열 검사 실패와 이번 읽기 전용 검사기의 괄호 SyntaxError도 별도 기록으로 남겼다. 이들은 제품 테스트 실패/통과 수에 넣지 않았다. 완료된 TASK06-package-execution-v04/result.json의 exit 0·stderr 0은 별도로 바인딩했으며 제품 정확성의 대체 증거로 쓰지 않았다.

최종 소스 읽기와 해시 대조를 마친 뒤 source-read lease를 해제했다. 그 후에는 동결된 검토 증거로 이 문서와 HANDOFF만 작성했다. 제품 소스 수정, 긴 Task5 suite 재실행, 실제 모델·probe·인증·네트워크·Git 작업은 수행하지 않았다. N의 합성 실행 fixture 25개는 표시와 제외 상태를 유지하며 실제 실행 권한이 아니다.

정상 예외 경로 보호를 검토한 결과이며 전원 상실·강제 종료·모든 저장장치 실패의 복원을 보장하지 않는다. OOM·전역 runtime 교체·외부 listener hook 같은 별도 경계도 이번 판정 대상이 아니다. 자연어 의미 정확성이나 M1 완료를 증명하지 않는다. Task6_closed=false, final_wholeflow_closure=false, actual_execution_authority=false, R3_B=undetermined, user_final=not_run, approval_expanded=false, M1_complete=false, closed_trial_resume=false, automatic_retries=0을 유지한다. Task7 및 실제 준비·평가는 이번 종료 범위에서 진행하지 않는다.
