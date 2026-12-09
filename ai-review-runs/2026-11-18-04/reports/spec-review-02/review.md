# Candidate 02 independent specification review

**FAIL.** All 26 adjudicated candidate 01 contrasts passed against the current code. A one-particle change to the competing applicant still produces false support for a short recipient query.

**S1 remains open.** In `service/doc_service/body_approval.py:226`, the mention scanner requires one of eleven case endings. The source `은빛 독서 교실도 이번에 옥상 도서관을 신청했다. 달빛 독서 교실에는 7월 8일자로 지하 자료실 사용 허가를 내줬습니다.` contains two explicitly named clubs. For `독서 교실이 지하 자료실을 써도 된다고 허가받은 자료를 보내 주세요.`, the approval for 달빛 should remain a source fact, with the short recipient unresolved. Candidate 02 marks it matched and returns supported. Changing 도 to 만 reproduces the error. Changing it to 은 correctly returns unknown. Naming 달빛 in the question correctly returns supported in each contrast. These particles are already present in the local noun grammar at line 26. Aligning the mention boundary with the existing case/focus vocabulary and checking the adjacent particles as a group would address the demonstrated inconsistency.

**S2 original repros pass.** 극중, 계획상, 전언상 and 소설 속 no longer yield a source grant across space or CRLF in the prior contrasts. Two additional structural-heading probes with a physically wrapped or spaced fictional qualifier also abstained.

## Independent checks

- Of 33 pure probes, 31 passed. The two failures are the S1 variants above. The earlier role-inversion probe retains its adjudicated expectation of a legitimate excluded grant and unknown fit.
- Compared all 78 protected and six support digests to both candidate 02 snapshots and the current files. The 869/869 actual test run contains all 853 original IDs, plus 16. Old, baseline and actual result IDs were checked against their respective stdout records. All 41 original test files match after the authorized fixture migrations. Saved service regression passed 61/61.
- Compared the current constraints against both saved result sets across 72 queries and 864 candidates. For AP047, the two exact development source spans produced approved observations and supported fit, with correct business and polarity in the official audit. AP064 retained its exact uncertain source span and unknown query fit. Search scoring, completion and official validator files remain byte-identical to version 03.
- Review read promoted development and saved output only, with zero service or search calls and no access to new holdout content. A passing synthetic probe applies to its recorded surface forms.
