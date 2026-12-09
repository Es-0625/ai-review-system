from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
R=P.parent
ROOT=R.parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
spec=read(R/'specification-06/review.json')
assert spec['passed'] and sha(R/'specification-06/review.json')=='1d6326cf58343b5fe9c0fec0c64cc06231f266092e3dfad80894c69ed6cbcf8e'
ver=read(P/'verification.json')
sets=ver['sets']
assert not any(d['active_source_changes_after_initial_api'] for d in sets.values())
snapshot=R/'development-06/code-snapshot'
baseline=ROOT.parent/'2026-11-18-08'
original_tests=list((baseline/'tests').glob('test_*.py'))
assert len(original_tests)==49 and all(sha(p)==sha(snapshot/'tests'/p.name) for p in original_tests)
search=read(R/'final-search-06/result.json')
inherited=read(baseline/'reports/final-search-18/result.json')
assert len(set(inherited['successful_tests']))==1062 and set(inherited['successful_tests'])<=set(search['successful_tests'])
assert sha(R/'test-fixture-adjudication-01.json')==spec['artifact_sha256']['reports/test-fixture-adjudication-01.json']
for field,name in [('approval_bindings','development'),('promoted_approval_bindings','promoted')]:
    code=spec[field]['code_sha256']
    assert len(code)==127 and all(sha(R/f'{name}-06/code-snapshot'/k)==h for k,h in code.items())
rows=[dict(artifact=n,**x) for n in ['public-api.json','value-labels.json'] for x in read(P/n)]
assert len(rows)==111 and all(x['matched'] for x in rows[:84])
bad=[x for x in rows if not x['matched']]
assert len(bad)==9
def finding(id,body,lines,sub):
    return dict(id=id,severity='blocking',description=body,
      source_lines=[f'reports/development-06/code-snapshot/service/doc_service/language_details.py:{n}' for n in lines],
      reproductions=[dict(label=x['label'],artifact=x['artifact'],query=x['query'],source=x['source'],returned=x['raw_response']['data']['results'][0]['evidence']) for x in sub])
findings=[finding('Q06-1','A preceding product or fee label can adopt a later amount expressly belonging to another price assertion. The mixed-unit loop searches the entire prefix rather than the price relation that governs this amount. Numeric support can therefore cross a conjunct boundary, a product boundary and a fee-type boundary.',[175,179,183,198,199,206,208,219],[x for x in bad if x['label']!='estimate_different_quote']),
          finding('Q06-2','The shop estimate branch matches the object submitted for repair and the presence of a later estimate label. It does not test whether an owner explicitly attached to that estimate is the same repair item. The explicitly priced box estimate was returned for the sound enclosure.',[189,190,191,197,219],[x for x in bad if x['label']=='estimate_different_quote'])]
az=next(x for x in rows if x['label']=='actual-registered-paper-thimble-purchase')
ev=az['raw_response']['data']['results'][0]['evidence'][0]
assert (ev['start'],ev['end'],ev['amount_krw'])==(156,188,6500) and (ev['material_context']['start'],ev['material_context']['end'])==(0,38)
reviewed=['service/doc_service/language_details.py','service/doc_service/work_records.py','service/doc_service/verified_relations.py','tests/test_grounded_language.py']
names=['verification.json','verify.py','public-api.json','probes.py','value-labels.py','value-labels.json','review.md']
refs=['role-architecture-analysis-03.md','implementation-stage-49/monetary-consumers.md','implementation-stage-49/citation-delta.json','test-fixture-adjudication-01.json','harness-quality-04/review.json','specification-06/review.json','specification-06/suite-and-source-binding.json','specification-preflight-11/review.json','specification-preflight-12/review.json','architecture-joint-query-probe-01.json','development-audit-06.json','promoted-audit-06.json','semantic-development-06.json','semantic-promoted-06.json','known-errors-proof-06.json','quality-05/review.json']
out=dict(schema_version=1,reviewer='closure_quality_review',independent_from_implementation=True,passed=False,candidate='development-06',dataset='current-dev',promoted_candidate='promoted-06',promoted_dataset='promoted-dev',implementation_candidate='13',approval_bindings=spec['approval_bindings'],promoted_approval_bindings=spec['promoted_approval_bindings'],reviewed_paths={k:code[k] for k in reviewed},
    resolved={'quality05_all':61,'joint_work_controls':8,'preflight11_purchase_failures_fixed':4,'preflight12_purchase_controls_including_AZ049':11,'prior_positive_evidence_preserved_in_quality05_cases':True},
    blocking_findings=findings,results={'normal_search_api':111,'matched':102,'unexpected_support':9,'development_and_suites':ver,'inherited_suite_ids_preserved':1062,'byte_identical_inherited_test_files':49,'AZ049_new_independent_public_evidence':ev},
    strengths=['Both exact 127-file code snapshots, the active code, the known seven proofs and the provenance of 1,118 search and 61 service tests agree. Existing harness approval reused after checking its ten unchanged files.',
    'Owner membership, source offsets, no-answer/public/metadata split and ranks were checked from the actual paired outputs. 143 previously unchanged development questions carried 156 judged citations. The remaining citation on AZ049 was directly checked against the source, including the new purchase context.',
    'No development IDs or spot-checked invented names found in changed service modules. Real single-item, conflicting, joint, nonassertive and missing purchase cases passed the controls. Historical AV baseline with its two required positives and 28 excluded false links was reviewed in the source-bound specification.'],
    limitations=['Temporary private indexed documents exercise dispatcher through the actual improved search. Formal saved runs also exercised ingest/process. No new evaluation, no production edits or full suite rerun. Direct case counts include overlapping development controls and do not estimate a population error rate.',
        'An initial input-count check caught that the prior preflight had stored one of four failures in a second artifact. The final four were read from its original consolidated blocking-finding record.'],
    artifact_sha256={n:sha(P/n) for n in names},prior_artifact_sha256={n:sha(R/n) for n in refs})
with (P/'review.json').open('x',encoding='utf8') as f:json.dump(out,f,ensure_ascii=False,indent=2)
print(sha(P/'review.json'),out['passed'])

