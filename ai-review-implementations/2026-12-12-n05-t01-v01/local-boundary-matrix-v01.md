# L01–L14 실제 로컬 검사 대응

**현재 후보의 경계41개 검사. 실제 전체 수용과 별개.**

## L01

- L01 production budgets remain 30/20/5/60/70 seconds
- L01 normal phases share native owner and wait for real Worker exit

## L02

- L02 preparation missing prevents verification
- L02 preparation error prevents verification
- L02 preparation deadline waits for late body and prevents next dispatch

## L03

- L03 verification timeout rejects late success and retains observed elapsed

## L04

- L04 blocked event loop late return fails preparation
- L04 blocked event loop late return fails verification

## L05

- L05 cancellation during preparation quiesces owned Worker
- L05 cancellation during verification quiesces owned Worker

## L06

- L06 known body failure wins over unavailable cleanup and poisons admission
- L06 late cleanup completion over its limit cannot pass

## L07

- L07 external owned containment native-timeout
- L07 external owned containment sync-stall

## L08

- L08/L12 acceptance rejects spec-only
- L08/L12 acceptance rejects count mismatch
- L08/L12 acceptance rejects missing file
- L08/L12 acceptance rejects duplicate file
- L08/L12 acceptance rejects changed code
- L08/L12 acceptance rejects missing file accounting
- L08/L12 acceptance rejects different run
- L08/L12 acceptance rejects duplicate phase boundary
- L08/L12 acceptance rejects missing PID
- L08/L12 acceptance rejects claimed cleanup without tree observation
- L08/L12 acceptance rejects missing Worker exit
- L08/L12 acceptance rejects known failure with missing TAP
- L08 cleanup without required Worker observations blocks acceptance
- L08 record write failure cannot issue a passing stage record

## L09

- L09 full 4723 authored seed set and normal Windows long path pass; one missing blocks
- L09 missing inventory or manifest is unavailable before spawn
- L09 production pre-spawn wrapper refuses an incomplete copy

## L10

- L10 modified inventory fails exact-byte readiness
- L10 modified manifest fails exact-byte readiness
- L10 modified seed fails exact-byte readiness
- L10 path escape is rejected even in an authored matching inventory
- L10 changed non-location metadata cannot be legitimized by a new hash
- L10 wrong-root metadata and forged rebinding flag fail

## L11

- L11 exactly two location changes preserve original and current byte bindings

## L12

- L08/L12 acceptance rejects spec-only
- L08/L12 acceptance rejects count mismatch
- L08/L12 acceptance rejects missing file
- L08/L12 acceptance rejects duplicate file
- L08/L12 acceptance rejects changed code
- L08/L12 acceptance rejects missing file accounting
- L08/L12 acceptance rejects different run
- L08/L12 acceptance rejects duplicate phase boundary
- L08/L12 acceptance rejects missing PID
- L08/L12 acceptance rejects claimed cleanup without tree observation
- L08/L12 acceptance rejects missing Worker exit
- L08/L12 acceptance rejects known failure with missing TAP

## L13

- L13 fixed ten failed starts no full suite and never retries
- L13 fixed ten unquiesced starts no full suite and never retries

## L14

- L14 authored complete evidence exercises acceptance but issues no real proof
