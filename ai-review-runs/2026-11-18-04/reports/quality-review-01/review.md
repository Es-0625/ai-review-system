# Candidate 04 quality review

**PASS to freeze candidate 04 for the blind run.** Both AP047 documents produced their own exact permission quote, correct recipient and supported state. AP064 produced the exact pending quote with an uncertain state. Its query remained unbound and unknown. These findings apply to the promoted development material.

## Strengths

- Only `body_approval.py` and the approval-only hook in `search_intent.py` differ in the production package from 03. The two complete permission frames associate the explicit place and recipient within a single proposition. In the controls a wrong recipient or place retained an excluded fact, a refusal contradicted the positive filter, and independent opposing decisions yielded unknown.
- The first-line exception requires an entire dated header of a defined form. Blank lines, CRLF, a wrapped place name, and a question followed by an identical assertion retained the correct quote coordinates in the full flattened source. A semantic qualification following the header suppressed the grant. Completion queries did not inherit an approval.
- The new tests use fixed reference quotes and expected states and exercise the evidence/fit entry points. Competing-name controls compare short and exact queries against the same document. Subtests include other recipients, different operations, negative reports, prospective language and asserted refusal. All 18 touched test methods passed in the fresh quality runs.

## Issues

**Critical and important findings:** none for the specified finite grammar and development acceptance cases.

**Minor — conservative recipient matching.** In a synthetic document, adding “오늘 아람 연극 모임에게만 공지를 보냈다” was inconclusive because the existing query parser shortened the target. After controlling for that limitation, adding “오늘 아람 연극 교실에게만 공지를 보냈다” before an explicit grant to 아람 연극 교실 suppressed the short query’s match. The longer-mention scanner includes 오늘 in the candidate name. The approved source fact survives as excluded, and query fit is unknown. The same-recipient control without 오늘 supports the filter. Unsegmented noun-like prefixes remain a recall limitation in this conservative route.

**Minor — grammar coverage.** The first exploratory pass used 연극 모임 and 작은 마당. Its 11 unmet expectations, including the time-word exploration, are preserved. In a 2×2 factor check the inherited query parser returned the target 연극 for both 모임 examples. The new recipient frame also abstained on the attributive word 작은 before 마당. The previous implementation supported none of those four grants. Candidate 04 supported the all-nominal control and improved source extraction in the 중앙 마당/연극 모임 case, although query fit remained unknown. On the original object fixture the inherited generic route returned an excluded combined surface target. The finite route does not cover arbitrary modifiers or repair inherited query focus.

**Maintainability.** Encounter collection and whole-source scanning add a per-observation scan for eligible short-name comparisons. The matching is local to approval mode. The two functions duplicate line flattening to retain physical header information and use the same quote coordinate system. No runtime performance benchmark was conducted.

## Evidence and scope

Of the 23 all-nominal control probes, all 22 required outcomes passed, including the three promoted cases, and the exploratory time-word case exposed the recall limitation above. The exploratory first pass, the all-nominal controls and both versions of the four factor probes have separate immutable raw files. The saved full run recorded 871 unique successes with all 853 baseline IDs retained. The actual service regression recorded 61 successes. Development Hit@1/Hit@3 was 37/51, 42/55 and 49/57 for body, metadata and improved. All 72 public query constraints equaled the before diagnostic. The 78 protected hashes and six companion hashes match both candidate captures. Source and result digests are in the review JSON.

The prior specification reviews omitted six already observed exploratory forms from the early written findings. Review 03 disclosed them, and review 04 reported 43/43 finite controls including those six. Earlier reports must not be treated as complete exploration logs. This quality review preserved all first-pass misses. It used offline pure functions, touched-unit tests and saved run artifacts, made zero service/search calls and read no new holdout content. The quality pass informs the code freeze only. No new general-language accuracy, rank gain or blind result follows from it.
