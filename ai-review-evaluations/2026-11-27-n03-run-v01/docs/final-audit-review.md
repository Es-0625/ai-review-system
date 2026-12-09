# N03 최종 감사 보조 코드 검토

2026-11-27 · Asia/Seoul

**최종 정적 판정: PASS.** 초기 Important A01–A05는 수정본에서 해소됐으며 검토 범위에서 미해결 Critical / Important / Minor 문제를 발견하지 않았다. 이 문서는 `analysis/verify_final.py`의 정적 품질 검토다. `verify()`와 명령행 진입점을 실행하지 않았으며 최종 검증 결과 파일도 생성하지 않았다. 실제 모델 호출·재실행·원본 변경은 0회다. 고정 controller/basis/기존 records 및 기존 품질 보고서는 수정하지 않았다.

검토 자료는 실제 R1의 slot/turn 기록, 고정 manifest·사례·비교 대응표, 고정 workflow의 기록 구조, 보고 생성기다. R2/R3 평가 출력은 읽지 않았고 해당 의미 검토 에이전트와 결과를 공유하지 않았다. 실제 M 판정의 옳고 그름은 이 검토의 대상이 아니다.

## 초기 발견과 수정 상태

### A01 — 최종 core 검사·상태·사용량과 요약 필드의 결합 누락

**Important.** 초기 259행 버전의 `:185–194`는 turn/metrics의 automatic·adopted를 검산했지만 실제 최종 `modelReport`를 읽지 않았다. R1 B02의 T002 기록에는 최종 modelReport automatic=failed와 control_notice report automatic=passed가 함께 있다. 이는 정상적인 두 보고서의 역할 차이다. 최종 감사는 모델 보고서를 명시적으로 선택해야 한다.

수정본은 `modelReport`를 우선하고 저장된 model-report artifact와 동일한지, turn automatic과 같은지 확인한다. state artifact·acceptance·revision·accepted output·usage artifact 결합도 추가됐다. 이 부분은 실제 R1 B01/B02 기록의 구조와 일치한다.

**최종 해소:** `:209–212`에서 최종 core model_report와 저장 artifact·turn automatic을 결합하고, `:119–133`에서 상태·채택·사용량을 실제 artifact에 결합한다. `:232–237`은 이미 검증된 행의 violation/undetermined/aligned 집계를 accepted decision·turn `ai_semantic`·`known_semantic_violation`과 대조하고 알려진 위반이 실제 core semantic failed에 남았는지 확인한다. 행의 의미를 새로 판단하는 것이 아니다.

### A02 — 누락되거나 거부된 검토를 반드시 정상 응답처럼 읽음

**Important · 해소 확인.** 초기 `:174–189`는 모든 snapshot을 파싱하고 8행을 사용했다. 취소로 응답이 없거나, 응답이 잘못돼 제어기가 거부한 정상적인 incomplete 경로에서 감사가 중단되거나 보고 생성기의 unavailable 처리와 불일치할 수 있었다.

수정본은 각 turn의 `ai-review-decision`과 snapshot SHA·응답 내용의 일치로 실제 검증 수락을 확인한다. 수락되지 않은 응답은 행을 집계하지 않고 unavailable로 처리한다. slot의 종료 사유를 의미 실패로 바꾸지 않는다. 앞선 정상 검토와 이후 거부된 검토도 turn별로 구별한다.

### A03 — 모든 결과가 완성된 전송 단계라고 가정함

**Important · 해소 확인.** 초기 `:148–159`, `:209`는 매 turn마다 transport.json/thread-params 존재, spawn=1, adapter 수와 transport 수의 동등성을 요구했다. 초기 취소·프로세스 초기화 실패에서는 thread parameter가 없을 수 있고, 실제 최종 transport record가 `transport-cancelled-after-write.json`일 수도 있다.

수정본은 core의 adapter-observation이 가리키는 실제 record에 결합하고 완료 출력이 있는 경우에만 완료 전송·설정 존재를 요구한다. 호출·전송 기록 수의 차이도 허용하며 원인이 보존된 실패를 모델 품질 실패로 새로 판정하지 않는다.

초기의 `actual_turns == len(turns)`는 호출 전 control_notice까지 adapter 호출로 간주했다. 최종 `:91–100`은 별도로 보존된 `live-controller.stdout.jsonl`의 실제 `model_start` 이벤트 수로 비교한다. 해당 로그의 현재 R1 시작 이벤트에 slot/turn/checkpoint가 포함된 실제 형식도 확인했다. `:166–203`의 단계별 전송 확인과 `:290–294`의 adapter/transport 구별로 호출 전 중단·완료 출력 없는 전송을 원래 의미대로 다룬다.

또한 `:260–273`에서 기록됐지만 다음 입력까지 도달하지 않은 routing을 관측 continuation과 구별하고, 배타 저장된 mapping·정확한 원장 Source SHA·실제 채택 출력·sent 영수증에 연결한다. 이미 있는 답변이나 후속 출력을 새로 만드는 경로는 없다.

마지막 추가의 `:195–202`는 완료 전송의 `stdin.raw.jsonl`에서 thread/start와 turn/start를 각각 1회로 확인하고, 실제 보낸 params·thread ID·입력 text·모델/effort/tier를 보존된 값과 비교한다. 고정 App Server의 실제 RPC 조립 구조와 일치하며, 실패 초기화 단계에 이 완료 조건을 잘못 강제하지 않는다.

### A04 — 비교 관측 완료 여부를 자기 기입 숫자로만 검산함

**Important · 해소 확인.** 초기 `:221`은 full_comparison_observed가 기입된 planned/observed 숫자의 동등성과 맞는지만 확인했다. 필요한 후속 단계가 없는데도 0/0과 full=true를 기입하면 이 검사만 통과할 수 있었다.

수정본은 R01의 사례 checkpoint와 R02/R03의 고정 checkpoint_pairs에서 계획 수를 계산하고, 비교 대상의 실제 완료 원출력에 해당 checkpoint가 모두 있는지로 관측 수를 계산한다. 고정 manifest의 R02/R03 `comparison_rule_ref.variant_case` 및 base/variant slot 순서와 일치한다. 의미 일관성 판정은 그대로 별도다.

### A05 — 최종 문서·표와 파생 집계의 검증 범위 누락

**Important · 해소 확인.** 초기 `:230–238`은 현재 존재하는 Markdown의 링크만 검사해, 필수 정확성/일관성/결과 문서가 없거나 표가 없어도 독립적으로 잡지 못했다. checkpoints의 planned 값·metrics 복사·completed/start 플래그·토큰 미측정 수와 complete_total도 모두 비교하지 않았다.

수정본은 필수 문서를 명시하고, 60개 분모·기본 slot 총계·토큰의 측정/미측정/완전 합계를 검산한다. 정확성 M행의 내용과 22개 일관성 요약 행 존재 확인도 추가됐다. 자연어 문장 전체를 자동 사실 검증했다는 주장은 하지 않도록 한계를 명시했다.

최종 `:328–346`은 전체 M행 다중집합과 함께 생성기의 고정 `### slot` 및 `**checkpoint / turn**` 절 안에서 행을 비교한다. 맞는 행이 다른 관측 아래에 붙은 오류도 확인하는 구조다. 현재 보고 생성기의 실제 제목 형식과 일치한다. 일관성 Markdown은 첫 열 comparison_id가 고정된 22개 요약 행의 존재를 확인하며, 의미 결론을 자동 판정하는 범위로 확장하지 않는다.

## 검토 범위와 검증 한계

Python AST 문법 검사와 파일 읽기를 수행했다. 현재 R1의 10개 slot 기록과 15개 turn 구조에서 정상 채택, 자동 실패 후 이전 상태 보존, 알려진 AI 위반 차단의 기록 형태를 확인했다. R1 15개 turn의 state/adapter observation과 실제 저장 파일의 구조·내용 결합 및 5개 원장 mapping의 Source SHA 계산도 읽기 전용으로 대조해 불일치 0개를 확인했다. 이는 의미 판정의 재평가나 전체 `verify()` 실행이 아니다. 모델 검사와 제어 안내문 검사, 실제 호출 수와 원응답 관측 수를 혼동하지 않는지를 기준으로 검토했다.

최종 검토한 `analysis/verify_final.py` SHA-256: `b93639e72fb7732f5cac697b2ad7d87c5489ddaa6ce4cd985ed34ab3dad793ce`. 이 지문의 Python AST 문법 검사는 통과했다. 정적 PASS는 이 코드와 확인한 기록 구조에 한정한다.

검토 시점에는 전체 종료 summary·consistency 기록·최종 Markdown이 아직 없으므로 최종 감사 실행 성공은 확인하지 않았다. 원본 1,606개·basis 71개·freeze 185개가 최종 시점에도 보존됐다는 실제 감사 결과는, 전체 종료 뒤 별도 실행해야 한다. 일관성 기록의 의미 결론과 결과 보고서의 자연어 해석은 범용 자동 사실 검증 대상이 아니며 별도 검토가 필요하다. 이 보조 코드의 PASS가 모델 품질 통과나 사용자 의미 확인을 대신하지 않는다.
