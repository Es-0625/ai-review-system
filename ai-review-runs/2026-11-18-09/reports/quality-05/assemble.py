from pathlib import Path
import json,hashlib
P=Path(__file__).resolve().parent
R=P.parent
ROOT=R.parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
s=read(R/'specification-05/review.json')
v=read(P/'verification.json')
rows=[dict(artifact=n,**x) for n in ['public-api.json','amount-cross-check.json'] for x in read(P/n)]
assert len(rows)==61 and sum(r['matched'] for r in rows)==53
assert all(x['matched'] for x in rows if x['group'] in ('quality04','pre09'))
assert all(not v['sets'][name]['active_source_changes_after_initial_api'] for name in v['sets'])
for key,d in [('approval_bindings','development-05'),('promoted_approval_bindings','promoted-05')]:
    b=s[key]
    assert b['run-input-manifest.json']==sha(R/d/'run-input-manifest.json') and b['paired-results.jsonl']==sha(R/d/'paired-results.jsonl')
    assert len(b['code_sha256'])==127 and all(sha(R/d/'code-snapshot'/k)==h for k,h in b['code_sha256'].items())
failed=[x for x in rows if not x['matched']]
def finding(id,title,explanation,lines,subset):
    return dict(id=id,severity='blocking',title=title,description=explanation,source_lines=[
        f'reports/development-05/code-snapshot/service/doc_service/language_details.py:{n}' for n in lines],
        reproduction=[dict(label=x['label'],artifact=x['artifact'],query=x['query'],source=x['source'],
          public_evidence=x['raw_response']['data']['results'][0]['evidence']) for x in subset])
a=[x for x in failed if ('two_requested' in x['label'] or 'joint_query' in x['label'])]
b=[x for x in failed if x not in a]
assert len(a)==5 and len(b)==3
findings=[finding('Q05-1','A joint price query accepts evidence for its last item alone.',
    'amount_item takes the final marked object or final nominal head without preserving coordination in the query. The subsequent money proof checks that one item and returns a single transaction as the answer for both.',[79,86,87,89,167,172,178],a),
    finding('Q05-2','Joint repair estimates, purchase prices and general prices are treated as a single product amount.',
    'The repair-shop estimate branch extracts the final accusative word before the shop. The general and purchase price branch matches a suffix adjacent to the price label. These omit the other conjunct before validating the fee. The existing single-argument check is currently applied on the source to rental and freight.',[159,164,166,169,170,178],b)]
paths=['service/doc_service/work_records.py','service/doc_service/language_details.py','service/doc_service/verified_relations.py','tests/test_grounded_language.py']
artifacts=['verification.json','verify.py','public-api.json','probes.py','amount-cross-check.json','amount-cross-check.py','review.md']
docs=['specification-05/review.json','specification-preflight-09/review.json','specification-preflight-09/public-controls.json','specification-preflight-10/review.json','specification-preflight-10/public-controls.json','quality-04/review.json','role-architecture-analysis-02.md','harness-quality-04/review.json','semantic-development-05.json','semantic-promoted-05.json','development-audit-05.json','promoted-audit-05.json','known-errors-proof-05.json']
out=dict(schema_version=1,reviewer='closure_quality_review',independent_from_implementation=True,
    candidate='development-05',dataset='current-dev',promoted_candidate='promoted-05',promoted_dataset='promoted-dev',implementation_candidate='11',passed=False,
    approval_bindings=s['approval_bindings'],promoted_approval_bindings=s['promoted_approval_bindings'],
    reviewed_paths={n:s['approval_bindings']['code_sha256'][n] for n in paths},blocking_findings=findings,
    resolved={'quality_04_cases':31,'quality_04_unsupported_answers_now_rejected':8,'preflight09_joint_fees_now_rejected':2,'preserved_prior_positive_evidence':True},
    results={'private_api_cases':61,'matched':53,'unsupported_returned':8,'evidence_and_provenance':v},
    strengths=['Previously failing document and single transaction relations now pass with unchanged prior positive evidence, including nested citations. Most recent single-material freight and rental transactions are valid sources in the checked cases.',
      'Both protected 127-file snapshots agree with active source, manifested suite source and the two independently hashed raw results. Previously passed harness04 still matches in all ten reviewed files.',
      'Formal development scores and each returned owner were recomputed from raw results. 157 independent judgments were aligned with the public citations and 94 nested spans matched their original body or registered tag.'],
    limits=['Queries used the actual search dispatcher with synthetic documents inserted into a temporary owner-scoped ready index. The existing formal trials cover ingest and process. No fresh data accessed and no suite rerun.',
      'No allocation of joint prices or new multi-item answer feature is required to reject unsupported answers. The independent reviewers previously recorded AX048, AZ005 and AZ058 as development misses.',
      'The first exploratory run of the final 16 tests used the incorrect topic particle 가격는. After correcting the synthetic source to 가격은, the final 16 reproduced exactly the same classifications. The exploratory output is excluded from the 61 count. The first test-driver attempt also normalized tuple/list representations before comparing old JSON evidence.'],
    artifact_sha256={n:sha(P/n) for n in artifacts},prior_artifact_sha256={n:sha(R/n) for n in docs})
with (P/'review.json').open('x',encoding='utf8') as f:json.dump(out,f,ensure_ascii=False,indent=2)
print(sha(P/'review.json'),out['passed'])

