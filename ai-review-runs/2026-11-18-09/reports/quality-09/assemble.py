from pathlib import Path
import ast,collections,hashlib,json
P=Path(__file__).resolve().parent
R=P.parent
ROOT=R.parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
s=read(R/'specification-09/review.json')
assert s['passed'] and sha(R/'specification-09/review.json')=='05b7cfb19f0817e85d848e611047188e9aeadbd81cae66e747036641ff0a3bf5'
ver=read(P/'verification.json');assert not any(x['active_source_changes_after_initial_api'] for x in ver['sets'].values())
oldss=R/'development-08/code-snapshot';newss=R/'development-09/code-snapshot'
orig=ROOT.parent/'2026-11-18-08'
files=list((orig/'tests').glob('test_*.py'))
assert len(files)==49 and all(sha(n)==sha(newss/'tests'/n.name) for n in files)
old=set(read(orig/'reports/final-search-18/result.json')['successful_tests']);new=set(read(R/'final-search-09/result.json')['successful_tests'])
assert len(old)==1062 and old<=new and sum('test_grounded_language.' in n for n in new)==50
def method_asts(ss):
    t=ast.parse((ss/'tests/test_grounded_language.py').read_text(encoding='utf-8-sig'))
    return {n.name:ast.dump(n) for n in ast.walk(t) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_')}
before=method_asts(oldss);after=method_asts(newss)
assert len(before)==49 and len(after)==50 and all(after[n]==v for n,v in before.items())
for key,name in [('approval_bindings','development'),('promoted_approval_bindings','promoted')]:
    b=s[key];code=b['code_sha256'];d=R/f'{name}-09'
    assert len(code)==127 and all(sha(ROOT/n)==sha(d/'code-snapshot'/n)==h for n,h in code.items())
    assert all(sha(d/n)==b[n] for n in ['paired-results.jsonl','run-input-manifest.json'])
    def rows(p):return [json.loads(line) for line in p.read_text(encoding='utf8').splitlines()]
    for x,y in zip(rows(d/'paired-results.jsonl'),rows(R/f'{name}-08/paired-results.jsonl'),strict=True):
        assert x['task_id']==y['task_id'] and x['query']==y['query'] and x['improved']['response']==y['improved']['response']
changed=[n for n,h in code.items() if sha(oldss/n)!=h]
assert sorted(changed)==['service/doc_service/language_details.py','tests/test_grounded_language.py']
controls=read(P/'public-api.json')
stats={group:{'matched':sum(x['matched'] for x in controls if x['group']==group),'total':sum(x['group']==group for x in controls)} for group in set(x['group'] for x in controls)}
assert stats=={'raw08':{'matched':205,'total':209},'qualified08':{'matched':24,'total':24},'separate_review':{'matched':24,'total':24}}
unmatched=[r for r in controls if not r['matched']]
clar=read(R/'quality-08-expectation-clarification.json')
assert sha(R/'quality-08-expectation-clarification.json')==s['artifact_sha256']['reports/quality-08-expectation-clarification.json']
for x,row in zip(unmatched,clar['cases'],strict=True):
    assert x['label']==row['label'] and x['expected_support']==row['frozen_expected_support']==False
    assert x['query']==row['query'] and x['source']==row['source'] and x['raw_response']['data']['results'][0]['evidence']==row['candidate21_public_evidence']
ref=['specification-09/review.json','specification-09/suite-and-source-binding.json','specification-09/historical-required-and-nongold-explanations.json','specification-preflight-20/review.json','specification-preflight-20/four-source-judgments.json','implementation-stage-64/purchase-clause-ending.md','implementation-stage-64/quality-split.json','quality-08/review.json','quality-08-expectation-clarification.json','test-fixture-adjudication-01.json','known-errors-proof-09.json','development-audit-09.json','promoted-audit-09.json','harness-quality-04/review.json']
names=['probes.py','public-api.json','verify.py','verification.json','review.md']
out=dict(schema_version=1,reviewer='closure_quality_review',independent_from_implementation=True,passed=True,candidate='development-09',dataset='current-dev',promoted_candidate='promoted-09',promoted_dataset='promoted-dev',implementation_candidate='21',
   approval_bindings=s['approval_bindings'],promoted_approval_bindings=s['promoted_approval_bindings'],
   reviewed_paths={n:code[n] for n in changed},blocking_findings=[],nonblocking=[{'id':'quality08-qualified-site-scope','observation':'The raw quality08 set remains 205/209. The four original expected empty results are unchanged. Actual evidence explicitly proves the later venue-specific purchase, while the correction lacks that venue or a unique link to that transaction. Both prior independent scope judgments are preserved.','labels':[r['label'] for r in unmatched]}],
   resolved=[{'id':'Q08-1','outcome':'The same completed-price endings are accepted for the corrected amount as for the original field. Both dated-independent positive sources and direct numeric purchases retain their citation when the corrected value agrees. Both orders with a contradictory qualified purchase cost abstain before a later price field.','qualified_controls':'24/24','additional_review_controls':'24/24'}],
   results={'current_dispatcher_controls':stats,'original_raw08_preserved_first193_exact_evidence':True,'inherited_test_ids':1062,'original_test_files_byte_identical':49,'language_tests_now':50,'prior_language_method_asts_identical':49,'formal_regression_runs':ver},
   strengths=['Actual current service modules were hash-identified and used by the normal search dispatcher. The new changes affect only the shared affirmative price grammar and a new method. No source ID/name-based exception in the reviewed diff.',
      'All exact search results and returned owners in the two saved trials were checked. Public/candidate ranks, no-answer outcomes, 157 direct and 95 nested original spans, the 7 known cases and explicit two-dataset bindings were verified.',
      'The ten previously passed execution harness files are byte-identical. Current source, both 127-file snapshots, the two source-bound suites and preflight reports align.'],
   limitations=['Bounded local Korean rules and development validation. Official fresh evaluation unopened and outside this approval. AX048 remains a known recall gap; AZ005/AZ058 lack the requested date role in the evaluated sources. Strict historical diagnostics were reported independently and retain their limited scope.',
      'Independent controls use synthetic ready documents with a normal index and dispatcher; the saved formal runs cover ingest/process. No duplicate full-suite execution. The original raw 209 and separate panels overlap and are not a count of independent population samples.'],
   artifact_sha256={n:sha(P/n) for n in names},prior_artifact_sha256={n:sha(R/n) for n in ref})
with (P/'review.json').open('x',encoding='utf8') as f:json.dump(out,f,ensure_ascii=False,indent=2)
print(sha(P/'review.json'),out['passed'])

