"""Reproduce 06 source-assertion errors against the saved candidate and simulated seal."""
import hashlib
import json
import sys
from contextlib import closing, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SNAP = ROOT / 'reports/development-06/code-snapshot'
sys.path[:0] = [str(SNAP / 'service'), str(SNAP)]
from doc_service.dispatcher import Service
from doc_service.search import rebuild
import closure_seal


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def run_service():
    completion = '해솔 표지 교체가 끝났나요?'
    approval = '해솔 표지 교체가 승인됐나요?'
    date = '7월 3일 해솔 표지 교체를 마친 기록을 찾아주세요.'
    reason = '해솔 표지 교체를 불허한 이유는 무엇인가요?'
    examples = [
        ('question_done', completion, '해솔 표지 교체를 마쳤나요?', False),
        ('question_done_alt', completion, '해솔 표지 교체가 끝났나요?', False),
        ('conditional', completion, '해솔 표지 교체를 마쳤다면 대금을 지급한다.', False),
        ('assumption', completion, '해솔 표지 교체를 마쳤다고 가정했다.', False),
        ('negative_hearsay', completion, '해솔 표지 교체를 완료하지 못했다는 소문이 돌았다.', False),
        ('performed_control', completion, '해솔 표지 교체를 마쳤다.', True),
        ('unfinished_control', completion, '해솔 표지 교체를 마치지 못했다.', True),
        ('question_approved', approval, '해솔 표지 교체를 승인했나요?', False),
        ('possible_refusal', approval, '해솔 표지 교체는 불허될 수도 있다고 말했다.', False),
        ('approved_control', approval, '해솔 표지 교체를 승인했다.', True),
        ('receipt_date', date, '7월 3일 접수 기록이다. 해솔 표지 교체를 마쳤다고 보고했다.', False),
        ('performed_date_control', date, '7월 3일 해솔 표지 교체를 마쳤다.', True),
        ('foreign_reason', reason, '해솔 표지 교체를 불허했다. 별개로 창고를 닫은 이유는 전기 고장 때문이다.', False),
        ('same_reason_control', reason, '전기 고장 때문에 해솔 표지 교체를 불허했다.', True),
    ]
    rows = []
    with closing(Service(ROOT / 'bundle/assets', HERE / 'probe-state', search_mode='improved')) as svc:
        for n,(label, query, body, expected) in enumerate(examples, 1):
            doc = dict(text=body, metadata=dict(title='자료', category='업무', tags=[]), doc_id='local',
                       owner_id='P01', version=n, state='ready', created_at=svc.repo.now(),
                       original_sha256='0'*64, size_bytes=1)
            svc.repo.put('documents', 'P01', 'local', doc)
            rebuild(svc, doc)
            request = dict(request_id='quality06-'+label, token='synthetic-P01-token', op='search',
                           args=dict(query=query, limit=1))
            res = svc.dispatch(request)
            assert res['ok'], res
            data = res['data']
            assert all(x['version'] == x['indexed_version'] == n for x in data['results'])
            evidence = [e for x in data['results'] for e in x['evidence']]
            rows.append(dict(label=label, query=query, body=body, expected_supported=expected,
                             actual=data['answer_status'], returned_evidence=evidence,
                             matches_expected=bool(data['results'])==expected))
    return rows


def simulated_seal():
    """Read original suite reports; resolve source reads to 06 and capture the proposed seal."""
    reports = ROOT / 'reports'
    development = reports / 'development-06'
    search = reports / 'final-search-01'
    service = reports / 'final-service-01'
    wrong = reports / 'development-audit-06.json'
    manifest = read(development / 'run-input-manifest.json')['files']
    code = {x['path']:x for x in manifest if not x['path'].startswith('current-dev/')}

    def verify_snapshot(entries):
        for item in entries:
            folder = SNAP if item['path'] in code else ROOT
            file = folder/item['path']
            assert file.stat().st_size==item['bytes'] and digest(file)==item['sha256']

    argv = ['closure_seal.py','code','--tests',str(search),'--service-tests',str(service),
            '--spec',str(wrong),'--quality',str(wrong),'--development',str(development),
            '--development-audit',str(wrong)]
    capture = {}
    def store_seal(path, obj):
        capture.update(obj)
        assert path==reports/'closure-code-seal.json'

    with (patch.object(sys, 'argv', argv),
          patch.object(closure_seal, 'ROOT', ROOT),
          patch.object(closure_seal, 'code_files', return_value=[ROOT/p for p in code]),
          patch.object(closure_seal, 'verify', side_effect=verify_snapshot),
          patch.object(closure_seal, 'inventory', return_value=list(code.values())),
          patch.object(closure_seal, 'write', side_effect=store_seal),
          redirect_stdout(StringIO())):
        closure_seal.main()
    refs = capture['references']
    return dict(accepted=refs['spec']==refs['quality']==refs['development_audit'],
                submitted_review=wrong.relative_to(ROOT).as_posix(), references=refs,
                scope='06 main() on the real suite/manifest/fixture bytes. Source reads redirected to 06 snapshot and exclusive seal write intercepted in memory.')

if __name__ == '__main__':
    probe_rows = run_service()
    result = dict(service=probe_rows, seal=simulated_seal())
    with (HERE/'probes.json').open('x',encoding='utf8') as stream:
        json.dump(result,stream,ensure_ascii=False,indent=2)
    print({'service':len(probe_rows),'reproduced':sum(not r['matches_expected'] for r in probe_rows),
           'false_seal_accepted':result['seal']['accepted']})
