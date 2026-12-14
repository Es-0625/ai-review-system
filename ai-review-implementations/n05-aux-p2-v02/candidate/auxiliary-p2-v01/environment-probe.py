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
    job = port = current = None
    try:
        if os.name != 'nt' or result['pointer_bits'] != 64:
            raise RuntimeError('64-bit Windows required')
        dll=C.WinDLL('kernel32',use_last_error=True);get_system=dll.GetSystemDirectoryW
        get_system.argtypes=[C.c_wchar_p,C.c_uint];get_system.restype=C.c_uint
        buf=C.create_unicode_buffer(32768);length=get_system(buf,len(buf))
        if not 0<length<len(buf):raise RuntimeError('GetSystemDirectoryW failed')
        image=(Path(buf.value)/'conhost.exe').resolve(strict=True)
        result['console_host_image']={'path':str(image),'sha256':hashlib.sha256(image.read_bytes()).hexdigest(),'source':'GetSystemDirectoryW'}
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
        current=api['must'](api['OpenProcess'](0x1000|0x100000,False,os.getpid()),'Open current helper identity')
        member=api['W'].BOOL()
        api['must'](api['IsInJob'](current,job,C.byref(member)),'Query membership in empty Job')
        if member.value:raise RuntimeError('Current helper unexpectedly belongs to empty Job')
        ft=[api['W'].FILETIME() for _ in range(4)]
        api['must'](api['ProcessTimes'](current,*[C.byref(x) for x in ft]),'Read current helper creation identity')
        if ((ft[0].dwHighDateTime<<32)|ft[0].dwLowDateTime)<=0:raise RuntimeError('Invalid creation identity')
        buf=C.create_unicode_buffer(32768);size=api['W'].DWORD(len(buf))
        api['must'](api['ImageName'](current,0,buf,C.byref(size)),'Read current helper image')
        identity=api['_p2'].image_identity(buf.value)
        if identity['status']!='verified' or identity['sha256']!=result['python_sha256']:raise RuntimeError('Current helper image mismatch')
        result['current_helper_identity_probe']=True
        result['empty_job_negative_membership_probe']=True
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
        for handle in [current, job, port]:
            if handle and not api['Close'](handle):
                result['status'] = 'failed'; result['errors'].append({'kind': 'CloseHandleFailed'})
    with (directory / 'environment.json').open('x', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, ensure_ascii=False, indent=2); f.write('\n')
    return result

if __name__ == '__main__':
    result = probe(sys.argv[1])
    print(json.dumps({k: result[k] for k in ['status', 'platform', 'pointer_bits', 'empty_job_probe', 'journal_fault_probe', 'fixture_processes_started', 'model_calls', 'errors']}))
    sys.exit(0 if result['status'] == 'passed' else 1)
