from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent
root=p.parents[1]
def r(file):return json.loads(file.read_text(encoding='utf-8-sig'))
def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
spec=r(p.parent/'specification-04/review.json')
verification=r(p/'verification.json')
data={}
for filename in ('public-api','sister-api'):
    for row in r(p/(filename+'.json'))['cases']:
        key=row['label']
        if key in data:raise ValueError(key)
        data[key]=dict(artifact=filename+'.json',**row)
bad={k:v for k,v in data.items() if not v['matched']}
assert len(data)==31 and len(bad)==8
findings=[]
def finding(code,title,detail,lines,labels):
    findings.append(dict(id=code,severity='blocking',title=title,description=detail,
        immutable_source_lines=['reports/development-04/code-snapshot/service/doc_service/'+n for n in lines],
        reproductions=[dict(label=n,artifact=bad[n]['artifact'],query=bad[n]['query'],source=bad[n]['source'],
            public_evidence=bad[n]['raw_response']['data']['results'][0]['evidence']) for n in labels]))
finding('Q04-1','An explicit query material is replaced by a matching document heading or named topic.',
        'work_matches allows the first indexed Work to pass without its own material appearing in the query. The first source sentence and the query both mention the venue, and the query contains 실적지. The date consumer then calculates a report interval for the wrong product.',
        ['work_records.py:144','work_records.py:149','work_records.py:501'],['wrong_material_in_query'])
finding('Q04-2','Document ownership is discarded for authored-date and arrival predicates.',
        'document_event emits an implicit owner unconditionally for 작성일. The 도착했다 alternative also passes an empty owner prefix because the nominative arriving document is outside the accusative receipt regex. The shared link then accepts either event as pertaining to the nearby work.',
        ['work_records.py:208','work_records.py:209','work_records.py:215','work_records.py:218','work_records.py:222','work_records.py:388'],['written_포스터','arrived_포스터','arrived_sentence_포스터'])
finding('Q04-3','A monetary result can use a different explicitly named item or an unasserted rental.',
        'The mixed-KRW fallback can use an earlier mention despite a conflicting explicit price owner. The rental antecedent regex also accepts a hypothetical rental. Freight only does an item check for installment queries and even then may import an earlier transaction; a shared heading does not establish the missing relation.',
        ['language_details.py:114','language_details.py:119','language_details.py:120','language_details.py:129'],['rental_other','freight_other','installment_인쇄기','rental_antecedent_hypothetical'])
assert set(bad)=={x['label'] for f in findings for x in f['reproductions']}
codes=spec['approval_bindings']['code_sha256']
artifacts=['probes.py','sister-probes.py','public-api.json','sister-api.json','verify.py','verification.json','review.md']
additional=['reports/specification-04/review.json','reports/specification-04/suite-and-source-binding.json','reports/harness-quality-04/review.json','reports/test-fixture-adjudication-01.json','reports/specification-preflight-08/public-controls.json','reports/role-architecture-analysis-01.md','reports/development-audit-04.json','reports/promoted-audit-04.json','reports/known-errors-proof-04.json','reports/semantic-development-04.json','reports/semantic-promoted-04.json','PLAN.md','SCOPE.md','DEVELOPMENT.md']
src=['service/doc_service/'+n+'.py' for n in ['completion_scope','work_records','verified_search','language_facts','language_details','search','dispatcher','repository','lifecycle','search_intent']]+['tests/test_grounded_language.py','closure_trial.py']
report=dict(schema_version=1,reviewer='closure_quality_review',independent_from_implementation=True,
    candidate='development-04',dataset='current-dev',promoted_candidate='promoted-04',promoted_dataset='promoted-dev',
    implementation_candidate='09',passed=False,approval_bindings=spec['approval_bindings'],promoted_approval_bindings=spec['promoted_approval_bindings'],
    reviewed_paths={n:codes[n] for n in src},other_reviewed_artifacts={n:sha(root/n) for n in additional},blocking_findings=findings,
    synthetic_controls=dict(total=31,matched=23,unexpected_public_support=8,tested_current09_dispatcher=18,tested_exact_development04_snapshot_dispatcher=13),
    evidence=verification,artifacts={n:sha(p/n) for n in artifacts},
    strengths=['Both development outputs meet their numeric, no-answer and independent evidence gates. All returned development documents belong to the actor and gold. Public and nested citation offsets match their recorded source.',
        'Explicit alternate report object, accusative received document, receiver, reporter, signature owner, signer and same-material repeated operation quantities all passed the original independently constructed controls.',
        'The source-bound 1112/61 results and known seven proofs reproduce their published bindings. The previously reviewed harness 04 hashes match. No development document IDs or sampled fictional proper names found in the five changed search modules.',
        'The adjudicated quantity-field test preserves the original text as a negative control and checks explicit quantity-field signing separately.'],
    limits=['Local prototype and synthetic contrastive documents. One ready document was injected into a private temporary repository, the normal index rebuilt and the real dispatcher called. This independent check isolates search. Formal stored runs already use ingest/process. A preliminary incomplete synthetic seed was corrected before collecting results.',
           'No fresh inputs or future authoring content opened. Entire suite not run again. Previous independent semantic decisions on unchanged development outputs were reconciled rather than re-adjudicated independently a second time. AX048 remains a recall limitation, AZ005 and AZ058 have insufficient stated date roles.'])
with (p/'review.json').open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(sha(p/'review.json'),report['passed'])

