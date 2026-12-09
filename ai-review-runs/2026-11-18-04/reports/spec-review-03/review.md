# Candidate 03 independent specification review

**FAIL.** The competing-recipient defect is resolved for the reviewed boundaries. A fictional setting can still turn into an approved source fact through the new recipient grammar.

**S1 passes.** Reusing the local case-particle expression with the bounded trailing focus particles resolves both 도 and 만. The topical form, exact-recipient controls, separate source-only name, and tested compound boundaries retained the expected behavior. The production diff from candidate 02 is confined to the mention scanner.

**S2 remains open at the source boundary.** For `독서 교실이 지하 자료실을 써도 된다고 허가받은 자료를 보내 주세요.`, put `동화 속` on the line immediately before `독서 교실에는 7월 8일자로 지하 자료실 사용 허가를 내줬습니다.`. The source extractor returns an explicit approved fact and calls its recipient `동화 속 독서 교실`. Query fit is unknown because the invented name fails the binding rule. The expected source record is empty. The example introducer `가령` also becomes a recipient designation, then the binder discards that token and returns supported. The governing paths are `service/doc_service/body_approval.py:68` (open recipient noun tokens), `:129` (dated-use frame), and `:210` (leading designation). The originally reported 극중/계획상/전언상/소설 속 examples now pass.

This is the same qualification-consumption issue first explored during candidate 01. The earlier written reviews omitted six exploratory forms, all now preserved in the raw record. 동화 속 and 전설 속 have a clear fictional setting. The supplementary 가정문 속, 가령, 예컨대 and 허구상 cases show other qualifications entering the recipient field. An illustrative introducer on its own does not identify a new club. A change should protect the new recipient frame against these bounded semantic forms at the point where it constructs a source fact. An excluded query observation still exposes an incorrect source fact. This review makes no general Korean-language coverage claim.

## Independent checks

- All 33 adjudicated candidate 02 probes and four neighboring case-particle controls passed. Six previously explored same-frame qualifiers failed the source expectation. The review preserved all 43 raw outcomes.
- Verified the complete 78-file protected and six-file support maps against both candidate 03 captures, including the actual test result and stdout digests. The 870/870 run includes all 853 original unique test IDs and 17 new IDs. All three test records match their own stdout and the 41 original file byte expectations hold after authorized migration. Saved service regression passed 61/61.
- Compared the live pure constraints against 864 candidate records for 72 public queries in both saved result sets. Each requested AP047 source span is exact, with an approved and officially verified same-business observation and supported fit. AP064 is source-uncertain, excluded at binding, and unknown for the query. The protected scoring, query, completion and official-validator boundaries hold relative to 03.
- Used promoted development and already saved evaluation only. No access to new holdout content and no service or search calls.
