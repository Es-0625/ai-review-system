"""Preflight only: empty Job capabilities and a readable, non-writable file.

No CreateProcess/AssignProcess call, no fixture, no network or model execution.
"""
from pathlib import Path
import ctypes as C, hashlib, json, os, runpy, struct, sys

def probe(directory):
    directory = Path(directory).resolve()
    directory.mkdir()
    result = {'schema_version': 'N05-AUX-P2-ENVIRONMENT-0.1', 'status': 'unavailable',
              'platform': sys.platform, 'pointer_bits': struct.calcsize('P') * 8,
              'python_executable': sys.executable, 'python_version': sys.version.split()[0],
              'python_sha256': hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest(),
              'fixture_processes_started': 0, 'model_calls': 0, 'process_assignment_tested': False,
              'empty_job_probe': False, 'journal_fault_probe': False, 'errors': []}
    job = port = None
    try:
        if os.name != 'nt' or result['pointer_bits'] != 64:
            raise RuntimeError('64-bit Windows required')
        result['windows_version'] = list(sys.getwindowsversion()[:3])
        # run_path binds the existing APIs; its __main__ entry is not invoked.
        api = runpy.run_path(str(Path(__file__).resolve().parents[1] / 'acceptance-v02/job-guard.py'), run_name='p2_preflight_bindings')
        job = api['must'](api['CreateJob'](None, None), 'Create empty Job')
        limits = api['EXTENDED'](); limits.basic.flags = 0x2000
        api['must'](api['SetJob'](job, 9, C.byref(limits), C.sizeof(limits)), 'Set kill on close')
        port = api['must'](api['CreatePort'](api['W'].HANDLE(-1), None, 0, 1), 'Create completion port')
        association = api['PORT'](1, port)
        api['must'](api['SetJob'](job, 7, C.byref(association), C.sizeof(association)), 'Associate empty Job port')
        account = api['ACCOUNT']()
        api['must'](api['QueryJob'](job, 1, C.byref(account), C.sizeof(account), None), 'Query empty Job')
        if account.total != 0 or account.active != 0: raise RuntimeError('Unexpected empty Job membership')
        result['empty_job_probe'] = True
        path = directory / 'readonly-journal-probe.jsonl'
        data = b'{"authored_probe":true}\n'
        with path.open('xb') as f: f.write(data)
        path.chmod(0o444)
        try:
            with path.open('ab') as f: f.write(b'UNEXPECTED_APPEND\n')
        except PermissionError as e:
            result['append_failure_code'] = e.errno
            result['journal_fault_probe'] = path.is_file() and path.read_bytes() == data
        if not result['journal_fault_probe']: raise RuntimeError('Readonly append fault not reproduced')
        result['status'] = 'passed'
    except Exception as e:
        result['errors'].append({'kind': type(e).__name__, 'message': str(e)})
    finally:
        for handle in [job, port]:
            if handle and not api['Close'](handle):
                result['status'] = 'failed'; result['errors'].append({'kind': 'CloseHandleFailed'})
    with (directory / 'environment.json').open('x', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, ensure_ascii=False, indent=2); f.write('\n')
    return result

if __name__ == '__main__':
    result = probe(sys.argv[1])
    print(json.dumps({k: result[k] for k in ['status', 'platform', 'pointer_bits', 'empty_job_probe', 'journal_fault_probe', 'fixture_processes_started', 'model_calls', 'errors']}))
    sys.exit(0 if result['status'] == 'passed' else 1)
