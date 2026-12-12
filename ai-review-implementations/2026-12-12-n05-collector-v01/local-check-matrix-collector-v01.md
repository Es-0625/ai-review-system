# 최종 연결 검사 대응

**현재 후보 C01–C29 모두 통과. 기존56개도 새 관찰 경로에서 통과.**

- C01 real native nested cases map to two files despite identical helper names
- C02 kernel job owns descendants before resume and reaches active zero
- C03 T01 shared sink binds stages and real Worker observations
- C04 missing TAP is unavailable and never accepted
- C05 mismatched final native totals cannot pass
- C06 truncated event journal blocks even when spec and TAP pass
- C07 duplicated file or duplicate case identity is rejected
- C08 missing file summary is not substituted by a total count
- C09 missing observer host journal blocks otherwise successful output
- C10 missing Worker exit is unavailable, with the creation retained
- C11 claimed empty process tree with inconsistent kernel counts is rejected
- C12 different run binding and changed candidate binding are rejected
- C13 absent and cross-run T01 reports block acceptance
- C14 known native failure remains failed when TAP is missing
- C15 malformed input is a structured rejection
- C16 fixed single-name filtering collects only the intended case
- C17 explicit skip remains a non-passing acceptance result
- C18 unreported grandchild and stalled root are both contained by the job
- C19 root exit with a surviving unreported descendant waits then blocks
- C20 cancellation closes the whole owned job and does not authorize a retry
- C21 already cancelled run creates no test process
- C22 ordinary failed fixed case continues after quiescence but blocks full
- C23 unquiesced fixed case stops later cases without retry or profile change
- C24 changed code or user stop before next fixed case prevents new spawn
- C25 authored all-pass fixed gate requires ten unique current-bound cases
- C26 changed or absent fixed profile cannot authorize the full run
- C27 loss of the controller process stops its owned job
- C28 auxiliary labels cannot excuse a primary test host missing its exit
- C29 a foreign run auxiliary control cannot authorize missing records

고의 종료·작성 정상 입력은 검사 자료다. 실제 고정10개/전체126파일 결과로 대체하지 않는다.
