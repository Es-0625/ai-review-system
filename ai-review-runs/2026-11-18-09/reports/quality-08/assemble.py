from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
R=P.parent
ROOT=R.parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
s=read(R/'specification-08/review.json')
assert s['passed'] and sha(R/'specification-08/review.json')=='930c581c290e02d482f8289eaafe0d1fe2fc6c1deb33668d65784990c259a699'
ver=read(P/'verification.json');assert not any(x['active_source_changes_after_initial_api'] for x in ver['sets'].values())
ss=R/'development-08/code-snapshot'
orig=ROOT.parent/'2026-11-18-08'
files=list((orig/'tests').glob('test_*.py'));assert len(files)==49 and all(sha(n)==sha(ss/'tests'/n.name) for n in files)
old=set(read(orig/'reports/final-search-18/result.json')['successful_tests'])
new=set(read(R/'final-search-08/result.json')['successful_tests'])
assert len(old)==1062 and old<=new and sum('test_grounded_language.' in n for n in new)==49
for key,name in [('approval_bindings','development'),('promoted_approval_bindings','promoted')]:
    b=s[key];code=b['code_sha256'];d=R/f'{name}-08'
    assert len(code)==127 and all(sha(d/'code-snapshot'/n)==h for n,h in code.items())
    assert all(sha(d/n)==b[n] for n in ['paired-results.jsonl','run-input-manifest.json'])
    def rows(p):return [json.loads(line) for line in p.read_text(encoding='utf8').splitlines()]
    for a,prior in zip(rows(d/'paired-results.jsonl'),rows(R/f'{name}-07/paired-results.jsonl'),strict=True):
        assert a['query']==prior['query'] and a['task_id']==prior['task_id'] and a['improved']['response']==prior['improved']['response']
main=read(P/'public-api.json');controls=read(P/'qualification.json')
assert (len(main),sum(x['matched'] for x in main))==(209,203) and all(x['matched'] for x in main[:193])
assert (len(controls),sum(x['matched'] for x in controls))==(24,20)
bad=[r for r in controls if not r['matched']]
assert all('/16,000원/correction_first/' in r['label'] for r in bad)
finding=dict(id='Q08-1',severity='blocking',description='The purchase correction recognizes its excluded and replacement values only when the replacement ends in a sentence-final affirmative. The assertion splitter intentionally bounds the first of two separately owned price fields at the affirmative connective 이었고. With a different item price following, the correction parser sees that ending and drops both constraints. A contradictory price of 24,000 is therefore returned against an explicit same-site same-item corrected purchase price of 16,000. This occurs with either separate payment evidence or an explicit purchase-price label and in both sentence orders.',
  source_lines=[f'reports/development-08/code-snapshot/service/doc_service/language_details.py:{n}' for n in [263,269,272,275,282,313,315,402]],
  reproductions=[dict(label=x['label'],query=x['query'],source=x['source'],returned_evidence=x['raw_response']['data']['results'][0]['evidence'],expected_support=False,artifact='qualification.json')for x in bad])
ref=['specification-08/review.json','specification-08/suite-and-source-binding.json','specification-08/historical-required-and-nongold-explanations.json','specification-preflight-19/review.md','specification-preflight-19/public-controls.json','implementation-stage-63/corrected-purchase-values.md','implementation-stage-61/purchase-exclusions.md','implementation-stage-59/purchase-field-status.md','test-fixture-adjudication-01.json','known-errors-proof-08.json','development-audit-08.json','promoted-audit-08.json','quality-07/review.json','harness-quality-04/review.json']
names=['probes.py','public-api.json','qualification.py','qualification.json','verify.py','verification.json','review.md']
out=dict(schema_version=1,reviewer='closure_quality_review',independent_from_implementation=True,passed=False,candidate='development-08',dataset='current-dev',promoted_candidate='promoted-08',promoted_dataset='promoted-dev',implementation_candidate='20',
   approval_bindings=s['approval_bindings'],promoted_approval_bindings=s['promoted_approval_bindings'],
   reviewed_paths={n:code[n] for n in ['service/doc_service/language_details.py','service/doc_service/verified_search.py']},blocking_findings=[finding],
   results={'current_source_api_calls':209,'current_source_matched':203,'prior_quality07_and_recent_preflight_replays_exact':193,'both_venues_snapshot_calls':24,'both_venues_matched':20,'previous_inherited_test_ids':1062,'inherited_source_files':49,'new_language_cases':49,'development_and_suites':ver},
   strengths=['Original purchase amount mismatch, standalone exclusion and replacement controls from the preceding iterations passed. Review replayed 138 previous cases plus six amount-format cases and 49 recent preflight inputs through the active dispatcher, checking the full expected public evidence.',
       'With sites explicit on both sides, same-value corrections preserved the original answer, and placing the other price before a standalone-ended conflicting correction correctly withheld results.',
       'The 127-file snapshots, manifests and suite provenance agree. All 144 development paired questions and public responses match 07. The seven known cases, no-answer and rank thresholds, source/ownership checks and the unchanged ten-file approval harness were confirmed.'],
   limitations=['The initial 16 combinations had two additional order-dependent mismatches where a separately written correction did not name the site. Explicitly adding the site removed that difference for a standalone correction. It is not counted as a separate blocking issue.',
     'Counts are calls, with overlaps between the initial and controlled batches. Synthetic private index and actual dispatcher were used; saved development execution covers ingest/process. Full suites were not repeated. No future evaluation or authoring content was accessed.'],
   artifact_sha256={n:sha(P/n) for n in names},prior_artifact_sha256={n:sha(R/n) for n in ref})
with (P/'review.json').open('x',encoding='utf8') as f:json.dump(out,f,ensure_ascii=False,indent=2)
print(sha(P/'review.json'),out['passed'])

