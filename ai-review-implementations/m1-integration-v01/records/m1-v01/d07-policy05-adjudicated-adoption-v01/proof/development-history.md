# Development evidence

The one-test preimplementation TDD invocation exited 1 with the expected assertion that the gate entry point was missing. Its TAP and process receipt are preserved in `red.*`.

`preproof-inspection-001` ran the real read-only CLI once and exited 0, with its source snapshot retained. It verified the initial 573-descriptor closure. Subsequent static review identified 28 SHA-only preservation receipts outside that initial descriptor closure, including the remaining three actual18 bookkeeping files. The final manifest was expanded to 601 identities and the loader now checks that preservation receipt list explicitly. The old 573-file manifest is preserved with the preproof snapshot. This was source hardening before the final suite, not a failed model run, retry or discarded experimental result.

The initial parent task description incorrectly said raw final_adoption=false. Direct source inspection showed true, and the parent confirmed the correction. Original bytes are preserved, and the new criterion derives original_trial_passed=false from 24/27 with raw final guard status reported separately.
