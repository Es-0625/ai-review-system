"""Exercise only synthetic seal fixtures inside this review; no live sealing."""
from pathlib import Path
from unittest.mock import patch
import hashlib,json,sys,shutil
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'service'))
import run_comparison,seal_inputs
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf8') as f:json.dump(value,f,indent=2)
rows=[]
for kind in ['missing_selection','stale_source_selection','valid_selection','changed_log_selection','missing_file_hashes',
             'missing_result_hash','missing_stdout_hash','extra_file_hash','missing_protected_source_hash',
             'extra_protected_source_hash','source_log_mismatch']:
    base=OUT/'gate-fixtures'/kind;base.mkdir(parents=True)
    code=base/'current.py';code.write_text('CURRENT_REVISION = 2\n',encoding='utf8')
    current_hash=sha(code)
    write(base/'reports/dev/summary.json',{'status':'completed'})
    write(base/'reports/regression/result.json',{'passed':61})
    selected=base/'reports/stale-test-run';selected.mkdir(parents=True)
    write(selected/'result.json',{'executed':589,'passed':589,'errors':[],'failures':[]})
    (selected/'stdout.txt').write_text('Previous revision: Ran 589 tests. OK\n',encoding='utf8')
    source=base/'reports/source-test-run';shutil.copytree(selected,source)
    write(base/'reports/code-final-review.json',{'passed':True,'known_blockers':[],'reviewed_source_sha256':{'current.py':current_hash}})
    write(base/'reports/dev/run-input-manifest.json',{'files':[{'path':'current.py','sha256':current_hash}]})
    if kind!='missing_selection':
        files={name:sha(selected/name) for name in ('result.json','stdout.txt')}
        if kind=='changed_log_selection':files['stdout.txt']='0'*64
        if kind=='missing_file_hashes':files={}
        if kind=='missing_result_hash':files.pop('result.json')
        if kind=='missing_stdout_hash':files.pop('stdout.txt')
        if kind=='extra_file_hash':files['extra.txt']='0'*64
        code_hashes={'current.py':'0'*64 if kind=='stale_source_selection' else current_hash}
        if kind=='missing_protected_source_hash':code_hashes={}
        if kind=='extra_protected_source_hash':code_hashes['extra.py']='0'*64
        if kind=='source_log_mismatch':(source/'stdout.txt').write_text('Changed source execution log\n',encoding='utf8')
        write(selected/'selection.json',{'source_run':'reports/source-test-run',
            'reviewed_source_sha256':code_hashes,'files':files})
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
