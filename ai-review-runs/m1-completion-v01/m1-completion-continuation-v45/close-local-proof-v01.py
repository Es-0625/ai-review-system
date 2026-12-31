"""Close reviewed local evidence; publication is verified in a separate receipt."""
from pathlib import Path
import hashlib
import json

C = Path(__file__).resolve().parent
H = C.parent


def load(file):
    return json.loads(Path(file).read_text(encoding='utf-8'))


def pin(file):
    raw = Path(file).read_bytes()
    return dict(record_ref=str(Path(file).resolve()), sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))


def verify(ref):
    assert pin(ref['record_ref']) == {key:ref[key] for key in ['record_ref','sha256','bytes']}


handoff_ref = pin(C / 'IMPLEMENTATION-HANDOFF-v01.json')
verification_ref = pin(C / 'RESULT-VERIFICATION-v01.json')
assert handoff_ref['sha256'] == 'b0f36764ccef133bd59c205c19955c67e249902fa33d87aa47981c240b1fe342'
h = load(handoff_ref['record_ref'])
v = load(verification_ref['record_ref'])
assert v['status'] == 'passed_saved_full_evidence_and_actual_readiness_verification'
assert (v['node_tests'],v['python_tests'],v['cold_conditions'],v['negative_refusals']) == (199,32,6,7)
assert v['preserved_unique_original_descriptors'] == 2003
reviews = []
for kind in ['SPEC','QUALITY']:
    review = load(C / (kind + '-REVIEW-v01.json'))
    assert review['verdict'] == 'PASS' and review['blocking_findings'] == []
    assert review['finding_counts'] == {'critical':0,'important':0,'minor':0}
    assert review['reviewed_candidate']['handoff'] == handoff_ref
    assert review['reviewed_candidate']['parent_audit'] == verification_ref
    verify(review['reviewed_candidate']['final_freeze'])
    reviews.extend(pin(C / (kind + '-REVIEW-v01' + suffix)) for suffix in ['.md','.json'])
for ref in h['sources'] + h['source_bindings'] + list(h['helpers'].values()):
    verify(ref)
for ref in load(C / 'PRESERVATION-BEFORE-v01.json')['preserved_descriptors']:
    verify(ref)
for key,value in {'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'closed_trial_resume':False,'automatic_retries':0}.items():
    assert h[key] == v[key] == value
result = dict(
    schema_version='M1-C45-LOCAL-CLOSURE-0.1',
    status='passed_full_local_proof_and_inactive_preparation_with_reviews',
    implementation_handoff=handoff_ref, result_verification=verification_ref,
    spec_review_passed=True, quality_review_passed=True, review_refs=reviews,
    final_freeze=h['final_freeze'], local_proof=h['final_proof'],
    inactive_preparation=h['inactive_preparation'], preservation=h['preservation'],
    report=pin(C / 'RESULT-v01.md'), resume=pin(H / 'START-HERE-v151.md'), writer=pin(__file__),
    final_contract_counts={'node':199,'python':32,'cold_cli':6}, negative_refusals=7,
    first_node_run={'tests':199,'pass':197,'fail':2,'raw_preserved':True},
    original_descriptors_rechecked=2003, no_open_review_findings=True,
    no_final_proof_or_runtime_overrides=True, actual_execution_authority=False,
    formal_2108_tests_rerun=False, fresh_environment_transport_preflight='not_run',
    actual_model_evaluation='not_run', original_C43_model_call_count=None,
    source_binding_is_not_statement_coverage=True,
    publication_status_at_local_closure='not_yet_executed',
    publication_verification='Separate postpublication receipt; not part of the commit it verifies',
    R3_B='undetermined', user_final='not_run', approval_expanded=False,
    M1_complete=False, closed_trial_resume=False, automatic_retries=0,
)
with (C / 'CLOSURE-v01.json').open('x',encoding='utf-8',newline='\n') as stream:
    json.dump(result,stream,ensure_ascii=False,indent=2)
    stream.write('\n')
print(json.dumps({'status':result['status'],'reviews_passed':2,'preserved':2003,'closure':pin(C / 'CLOSURE-v01.json')}))
