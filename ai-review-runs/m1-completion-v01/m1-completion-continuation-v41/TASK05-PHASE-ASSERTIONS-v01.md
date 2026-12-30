Task5 updates two obsolete earlier-phase assertions while retaining their behavioral responsibility.

`tests/f01-binding.test.mjs` previously required the entire controller directory to be absent. That assertion described the Task2 boundary. It now requires the Task5 runner to import the new conversation implementation. The same test still requires that conversation implementation to import the new F01 session and the original N05 and baseline providers.

`tests/expectations.test.mjs` previously required every Task3 model-facing source byte to remain unchanged. Task5 explicitly requires the owned base-slot wiring import to point to the new base wiring, which also changes its saved source-lock entry and the pin of that lock. The revised test checks the exact original-to-new import/comment substitution, the exact one-row source-lock update, and the exact lock-hash substitution in pins.mjs. Every other original model-facing byte comparison remains. The no-checker-table import scan still covers the retargeted module and pins. The phase test file itself is excluded from the old source-byte audit; it is covered by the new source manifest and final frozen snapshot.

`tests/policy.test.mjs` also advances the explicit phase inventory to the 24 new Task5 files and retains absence checks for the Task6 runtime/entrypoint paths. Its original policy/material checks remain.

The interrupted full run `task05-green-005` preserves the raw failures from the two obsolete assertions and is never treated as a pass. `task05-green-006` separately records the two revised assertions passing under the original no-model preload. `TASK05-CHECK-v02.py` adds an explicit named phase suite and includes the nested F01 guard in future result files; previous run JSON files remain unchanged.

The Task5 behavior implementation and 18 behavior tests did not change after `task05-green-004`. The revised full suite must pass before implementer completion is claimed. The exact source/test diff and final run are recorded in the final self-review and pins.
