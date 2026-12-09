"""Exercise only synthetic seal fixtures inside this review; no live sealing."""
from pathlib import Path
from unittest.mock import patch
import hashlib,json,sys
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'service'))
import run_comparison,seal_inputs
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf8') as f:json.dump(value,f,indent=2)
rows=[]
for kind in ['missing_selection','stale_source_selection','valid_selection','changed_log_selection','missing_file_hashes']:
    base=OUT/'gate-fixtures'/kind;base.mkdir(parents=True)
    code=base/'current.py';code.write_text('CURRENT_REVISION = 2\n',encoding='utf8')
    current_hash=sha(code)
    write(base/'reports/dev/summary.json',{'status':'completed'})
    write(base/'reports/regression/result.json',{'passed':61})
    selected=base/'reports/stale-test-run';selected.mkdir(parents=True)
    write(selected/'result.json',{'executed':589,'passed':589,'errors':[],'failures':[]})
    (selected/'stdout.txt').write_text('Previous revision: Ran 589 tests. OK\n',encoding='utf8')
    write(base/'reports/code-final-review.json',{'passed':True,'known_blockers':[],'reviewed_source_sha256':{'current.py':current_hash}})
    write(base/'reports/dev/run-input-manifest.json',{'files':[{'path':'current.py','sha256':current_hash}]})
    if kind!='missing_selection':
        files={name:sha(selected/name) for name in ('result.json','stdout.txt')}
        if kind=='changed_log_selection':files['stdout.txt']='0'*64
        if kind=='missing_file_hashes':files={}
        write(selected/'selection.json',{'source_run':'reports/stale-test-run',
            'reviewed_source_sha256':{'current.py':'0'*64 if kind=='stale_source_selection' else current_hash},'files':files})
    failure=None
    try:
        with patch.object(seal_inputs,'ROOT',base),patch.object(run_comparison,'ROOT',base), \
             patch.object(seal_inputs,'protected_code_files',return_value=[code]),patch.object(run_comparison,'code_files',return_value=[code]), \
             patch.object(sys,'argv',['seal_inputs.py','code','--dev-run','dev','--regression-run','regression','--tests-run','stale-test-run']):
            seal_inputs.main()
    except Exception as exc:failure={'type':type(exc).__name__,'message':str(exc)}
    rows.append({'case':kind,'manifest_created':(base/'code-manifest.json').exists(),'failure':failure,
                 'expected_acceptance':kind=='valid_selection'})
with (OUT/'gate-results.json').open('x',encoding='utf8') as f:json.dump({'cases':rows,'synthetic_fixtures_only':True,'live_manifest_writes':0,'holdout_reads':0},f,ensure_ascii=False,indent=2)
for row in rows:print(json.dumps(row,ensure_ascii=False))
