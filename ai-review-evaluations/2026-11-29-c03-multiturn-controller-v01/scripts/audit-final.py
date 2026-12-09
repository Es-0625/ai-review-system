"""Independent read-back audit of this local-only implementation; never starts a model."""
from pathlib import Path
import base64
import hashlib
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
WS = ROOT.parents[1]
RECORDS = ROOT / 'records'
LATEST = RECORDS / 'local-tests/final-03'
def sha(data): return hashlib.sha256(data).hexdigest()
def read(path): return json.loads(path.read_bytes())
def save(path,data):
    with path.open('x',encoding='utf-8') as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
        f.write('\n')

originals=read(RECORDS/'originals-before.json')
for row in originals['files']:
    b=(WS/row['path']).read_bytes()
    assert len(b)==row['bytes'] and sha(b)==row['sha256'], 'Original changed: '+row['path']
old_paths={r['path'] for r in originals['files']}
added=[]
for name in originals['protected_roots']:
    for p in (WS/name).rglob('*'):
        if not p.is_file() or p.is_relative_to(ROOT): continue
        if p.relative_to(WS).as_posix() not in old_paths: added.append(p.relative_to(WS).as_posix())
assert not added, 'Unexpected files added in original roots'
copies=read(RECORDS/'copied-origin.json')['files']+read(RECORDS/'additional-copy.json')['files']
for row in copies:
    assert sha((ROOT/row['path']).read_bytes())==row['sha256']==sha(Path(row['source']).read_bytes()),row['path']

test=read(LATEST/'summary.json')
assert test['exit_code']==0 and test['counts']=={'tests':36,'pass':36,'fail':0,'cancelled':0,'skipped':0,'todo':0}
assert (LATEST/'stderr.txt').read_bytes()==b''
tap=(LATEST/'stdout.tap').read_text(encoding='utf-8')
assert len(re.findall(r'^ok \d+ - ',tap,re.M))==36 and '# fail 0' in tap
tested=read(LATEST/'sources.json')['files']
for row in tested:
    assert sha((ROOT/row['path']).read_bytes())==row['sha256']==sha((LATEST/'sources'/row['path']).read_bytes()),row['path']

full=read(LATEST/'runs/001-all-11/batch-summary.json')
assert full['totals']['completed_paths']==full['totals']['provisionally_aligned']==33
assert full['checkpoints']=={'model':{'planned':66,'observed':66,'not_run':0},'control':{'planned':12,'observed':12,'not_run':0}}
assert full['review_requests']==99 and full['usage']['adapter_invocations']==66 and full['usage']['actual_model_calls']==0
assert full['actual_user_deliveries']==full['actual_downstream_executions']==0
assert full['user_final_semantic']==full['live_semantic_accuracy']=='not_run'

models=controls=0
initial_hashes={}
for slot in full['results']:
    assert slot['status']=='provisionally_aligned'
    last_output=None;last_report=None;last_input_bytes=None
    for event in slot['events']:
        rr=read(Path(event['result_ref']));ib=Path(event['input_ref']).read_bytes();inp=json.loads(ib)
        assert sha(ib)==event['input_sha256']
        assert event['status']=='provisionally_aligned' and event['observed'] and not event['expectation_mismatches']
        if event['kind']=='control_checkpoint':
            controls+=1
            assert event['new_model_calls']==event['new_deliveries']==event['revision_delta']==0
            assert rr['notice']['handoff_eligible'] is False and rr['report']['automatic']['status']=='passed'
            assert rr['state']['accepted_output']==last_output
        else:
            models+=1;assert event['new_model_calls']==1 and rr['usage']['actual_model_calls']==0
            ob=Path(event['output_ref']).read_bytes();report=rr.get('modelReport') or rr['report']
            assert sha(ob)==event['output_sha256']==report['output_sha256']
            assert report['input_sha256']==sha(ib) and report['automatic']['status']=='passed' and report['adoption']['accepted']
            if last_output is not None: assert inp['previous']['accepted_output']==last_output
            else: initial_hashes.setdefault(slot['case_id'],[]).append(sha(ib))
            sem=read(Path(event['review_request_ref']))
            assert base64.b64decode(sem['input_bytes_base64'])==ib and base64.b64decode(sem['output_bytes_base64'])==ob
            assert sem['review_rules']['sha256']==sha((ROOT/'basis/semantic-review-rules-v04.raw.txt').read_bytes())
            assert sem['expectation_report'] and all(c['status']=='passed' for c in sem['expectation_report'])
            if event['event_number']>1:
                route=read(LATEST/'runs/001-all-11/decisions'/f"{slot['slot_id']}-E{event['event_number']:03d}-routing.request.json")
                assert route['automatic_report']==last_report
                assert route['output']==last_output and base64.b64decode(route['input_bytes_base64'])==last_input_bytes
                assert route['automatic_report']['adoption']['accepted'] is True
            last_output=rr['state']['accepted_output'];last_report=report;last_input_bytes=ib
assert models==66 and controls==12 and len(initial_hashes)==11 and all(len(v)==3 and len(set(v))==1 for v in initial_hashes.values())

suite_batches=list((LATEST/'runs').glob('*/batch-summary.json'))
for p in suite_batches:
    s=read(p)
    assert s['mode']=='local_synthetic' and s['usage']['actual_model_calls']==0 and s['user_final_semantic']=='not_run'
    assert s['actual_user_deliveries']==s['actual_downstream_executions']==0

freeze={'date':'2026-11-29','timezone':'Asia/Seoul','purpose':'Tested controller/source preservation only; not a live preflight acceptance','files':tested}
save(RECORDS/'controller-freeze.json',freeze)
freeze_sha=sha((RECORDS/'controller-freeze.json').read_bytes())
save(RECORDS/'controller-freeze-sha256.json',{'sha256':freeze_sha,'source_attempt':'local-tests/final-03','files':len(tested)})
node=r'<USER_HOME>/AppData/Local/Programs/nodejs/node.exe'
command=[node,'controller/live.mjs','--check-only']
check=subprocess.run(command,cwd=ROOT,capture_output=True)
with (RECORDS/'check-only.stdout.json').open('xb') as f:f.write(check.stdout)
with (RECORDS/'check-only.stderr.txt').open('xb') as f:f.write(check.stderr)
assert check.returncode==0 and check.stderr==b''
check_result=json.loads(check.stdout)
assert check_result['actual_model_calls']==0 and check_result['planned']=={'conversations':33,'model_checkpoints':66,'control_checkpoints':12,'total_events':78}

report={'date':'2026-11-29','timezone':'Asia/Seoul','status':'passed','original_files_checked':len(old_paths),'unexpected_original_root_additions':added,'copied_files_checked':len(copies),'tested_source_files_checked':len(tested),
    'tests_passed':36,'synthetic_normal_paths':33,'synthetic_model_checkpoints':models,'no_call_control_checkpoints':controls,'synthetic_review_requests':99,'initial_repeat_groups_checked':11,'suite_batches_checked':len(suite_batches),'actual_evaluation_model_calls':0,
    'live_semantic_accuracy':'not_run','user_final_semantic':'not_run','live_protocol_preflight':'not_run','controller_freeze_sha256':freeze_sha,'check_only_command':command,'check_only_exit_code':check.returncode,'errors':[]}
save(RECORDS/'final-verification.json',report)
print(json.dumps(report,ensure_ascii=False))
