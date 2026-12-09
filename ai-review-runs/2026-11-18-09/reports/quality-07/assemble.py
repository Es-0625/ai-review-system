from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
R=P.parent
ROOT=R.parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
spec=read(R/'specification-07/review.json')
assert spec['passed'] and sha(R/'specification-07/review.json')=='f9bd6f9130f1008f5ac7292ca4ebf221e00415d5b35d0d9ef597ffd8a9753912'
ver=read(P/'verification.json');assert not any(d['active_source_changes_after_initial_api'] for d in ver['sets'].values())
snapshot=R/'development-07/code-snapshot'
baseline=ROOT.parent/'2026-11-18-08'
orig=list((baseline/'tests').glob('test_*.py'))
assert len(orig)==49 and all(sha(n)==sha(snapshot/'tests'/n.name) for n in orig)
old=set(read(baseline/'reports/final-search-18/result.json')['successful_tests'])
new=set(read(R/'final-search-07/result.json')['successful_tests'])
assert len(old)==1062 and old<=new and sum('test_grounded_language.' in n for n in new)==43
for key,name in [('approval_bindings','development'),('promoted_approval_bindings','promoted')]:
    binding=spec[key];code=binding['code_sha256'];d=R/f'{name}-07'
    assert len(code)==127 and all(sha(d/'code-snapshot'/k)==h for k,h in code.items())
    assert all(sha(d/n)==binding[n] for n in ['paired-results.jsonl','run-input-manifest.json'])
    def rows(filename):return [json.loads(line) for line in filename.read_text(encoding='utf8').splitlines()]
    for a,b in zip(rows(d/'paired-results.jsonl'),rows(R/f'{name}-06/paired-results.jsonl'),strict=True):
        assert a['query']==b['query'] and a['task_id']==b['task_id'] and a['improved']['response']==b['improved']['response']
checks=read(P/'public-api.json');fmt=read(P/'amount-format-checked.json')
assert len(checks)==138 and len(fmt)==6 and all(r['matched'] for r in checks[:133]) and sum(r['matched'] for r in checks)==136 and sum(r['matched'] for r in fmt)==5
bad=[r for r in checks if not r['matched']]
finding={'id':'Q07-1','severity':'blocking','description':'The generic-price-to-purchase fallback uses purchase_context to confirm an actual purchase of the same item. It retains only a passage index and discards the amount expressly governed by the buying predicate. The public amount comes from the generic price even when its own supporting purchase evidence gives a different price paid.',
'source_lines':[f'reports/development-07/code-snapshot/service/doc_service/language_details.py:{n}' for n in [155,171,280,281,289]],
'reproductions':[dict(label=r['label'],query=r['query'],source=r['source'],purchase_amount=24000,public_evidence=r['raw_response']['data']['results'][0]['evidence'],artifact='public-api.json')for r in bad]}
paths=['service/doc_service/language_details.py','tests/test_grounded_language.py']
refs=['specification-07/review.json','specification-07/suite-and-source-binding.json','specification-07/historical-required-and-nongold-explanations.json','specification-preflight-13/review.md','specification-preflight-14/review.md','specification-preflight-14/public-controls.json','implementation-stage-52/implicit-owner-after.json','implementation-stage-52/amount-field-scope.md','known-errors-proof-07.json','semantic-development-07.json','semantic-promoted-07.json','development-audit-07.json','promoted-audit-07.json','test-fixture-adjudication-01.json','quality-06/review.json','harness-quality-04/review.json']
names=['verify.py','verification.json','probes.py','public-api.json','amount-format-checked.py','amount-format-checked.json','review.md']
out=dict(schema_version=1,reviewer='closure_quality_review',independent_from_implementation=True,passed=False,
    candidate='development-07',dataset='current-dev',promoted_candidate='promoted-07',promoted_dataset='promoted-dev',implementation_candidate='15',
    approval_bindings=spec['approval_bindings'],promoted_approval_bindings=spec['promoted_approval_bindings'],reviewed_paths={k:code[k] for k in paths},
    blocking_findings=[finding],results=dict(prior_quality06=111,additional_preflight_controls=22,all_previous_matched=133,
      main_controls=138,main_matched=136,format_controls=6,format_matched=5,format_failure_repeats_known_main_failure=True,
      development_and_suites=ver,inherited_test_ids=1062,inherited_files_same_sha=49,new_language_test_ids=43),
    strengths=['The new AmountField selects labels, material, unit basis, installment, attached quantity and positive amount predicates together. All prior 111 controls and 22 selected unit/installment, two-value and implicit-owner controls matched. All previous expected positive evidence in this set exactly matched.',
      'Active source and both saved 127-file code snapshots matched both source-bound suites. All 144 questions and public responses remained identical to 06. Formal audits, owner/ranks, all 157 public and 95 nested spans, the seven known cases and reuse of the unchanged ten-file harness were verified.',
      'Plain numeric 24000원 and 24,000원 purchase assertions directly cite the actual paid amount, with matching or differing general prices. AZ049 and unpriced actual purchase plus the same product price remain recoverable.'],
    limitations=['Synthetic ready documents are inserted into an owner-scoped private temporary index and searched by the real dispatcher. Saved formal development runs exercise ingest and process. No fresh authoring or new trial. No full suite rerun.',
      'The added five purchase checks permit abstention or the actual amount. One discount wording yielded abstention and two matching positive controls returned the specified amount. The six extra format controls include duplicate cases and are reported separately.',
      'The preliminary format-check script initially required amount_krw even on the legacy exact-price path whose public quote gives the correct paid amount without a typed numeric key. The corrected file validates that quoted amount; only the corrected six rows are counted.'],
    artifact_sha256={n:sha(P/n) for n in names},prior_artifact_sha256={n:sha(R/n) for n in refs})
with (P/'review.json').open('x',encoding='utf8') as f:json.dump(out,f,ensure_ascii=False,indent=2)
print(sha(P/'review.json'),out['passed'])

