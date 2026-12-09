"""Execute adapter text ONLY against fake modules and synthetic sandbox files.

Never import the actual adapter or builder. Never read actual authored inputs.
"""
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys
from types import ModuleType
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = Path(__file__).resolve().parent / 'recheck-02'
ADAPTER = ROOT/'holdout/authoring/materialize_normalized_inputs.py'
SOURCE_BYTES = ADAPTER.read_bytes()
SOURCE = SOURCE_BYTES.decode('utf-8')
SOURCE_SHA256 = hashlib.sha256(SOURCE_BYTES).hexdigest()
EXPECTED_ROUTES = {
    'documents-raw.json':'documents-normalized.json',
    'metadata-raw.json':'metadata-normalized.json',
    'queries-reviewed.json':'queries-normalized.json',
    'evidence-catalog-reviewed.json':'evidence-catalog-owner-context.json',
    'task-focus-reviewed.json':'task-focus-owner-context.json',
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2)
        stream.write('\n')


def scenario(name, fault=None):
    sandbox=OUTPUT/'sandbox'/name
    sandbox.mkdir(parents=True,exist_ok=False)
    directory=sandbox/'holdout/authoring'
    directory.mkdir(parents=True)
    adapter_path=directory/'materialize_normalized_inputs.py'
    adapter_path.write_text(SOURCE,encoding='utf-8')
    protected=sandbox/'protected.py';protected.write_text('sentinel=1\n',encoding='utf-8')
    save(sandbox/'code-manifest.json',dict(sealed_at_utc='2026-11-13T00:00:00+00:00',files=[dict(path='protected.py',sha256=digest(protected))]))
    for raw, normalized in EXPECTED_ROUTES.items():
        save(directory/raw,dict(origin='raw',name=raw))
        save(directory/normalized,dict(origin='normalized',name=normalized))
    save(directory/'input-normalization-review.json',dict(passed=True))
    save(directory/'input-ownership-review.json',dict(passed=True))
    save(directory/'gold-review.json',dict(origin='unrouted-gold'))
    save(sandbox/'dev/bundle/runtime-contract.json',dict(origin='unrouted-runtime'))
    first=sandbox/'reports/holdout-first-open.json'
    save(first,dict(opened_at_utc='2026-11-13T00:01:00+00:00',code_manifest_sha256=digest(sandbox/'code-manifest.json'),sentinel='first-open-preserved'))
    save(sandbox/'reports/holdout-build-failure-01.json',dict(heldout_search_calls=0,original_failure_sentinel=True))
    original_first=digest(first)
    original_failure=digest(sandbox/'reports/holdout-build-failure-01.json')
    events=[]
    def check_path(path):
        path=Path(path).resolve()
        assert path.is_relative_to(sandbox.resolve()),str(path)
        return path
    def read(path):
        path=check_path(path)
        events.append(['read',path.relative_to(sandbox).as_posix()])
        return json.loads(path.read_text(encoding='utf-8'))
    def write(path,value):
        path=check_path(path)
        events.append(['write',path.relative_to(sandbox).as_posix()])
        save(path,value)
    def sha(path):
        return digest(check_path(path))
    def check_manifest(path,files):
        events.append(['check_manifest'])
        value=read(path)
        assert {r['path'] for r in value['files']}=={p.relative_to(sandbox).as_posix() for p in files}
        assert all(sha(sandbox/r['path'])==r['sha256'] for r in value['files'])
    builder=ModuleType('build_holdout')
    builder.read=read;builder.write=write
    builder.validate=lambda *args: events.append(['validate'])
    builder.validate_annotations=lambda *args: events.append(['validate_annotations'])
    def builder_main():
        events.append(['builder_main'])
        check_manifest(sandbox/'code-manifest.json',[protected])
        assert not (sandbox/'holdout/bundle').exists()
        builder.write(first,dict(opened_at_utc='2099-01-01T00:00:00+00:00',code_manifest_sha256=sha(sandbox/'code-manifest.json')))
        data=[builder.read(directory/raw) for raw in EXPECTED_ROUTES]
        assert [v['name'] for v in data]==list(EXPECTED_ROUTES.values())
        assert all(v['origin']=='normalized' for v in data)
        builder.validate(*data[:3])
        if fault=='validation_failure':
            raise AssertionError('synthetic validation failure')
        builder.validate_annotations(*data)
        assert builder.read(directory/'gold-review.json')['origin']=='unrouted-gold'
        assert builder.read(sandbox/'dev/bundle/runtime-contract.json')['origin']=='unrouted-runtime'
        events.append(['pdf_checks_stub'])
        (sandbox/'holdout/bundle').mkdir(parents=True)
        builder.write(sandbox/'holdout/bundle/synthetic-output.json',dict(passed=True))
        builder.write(sandbox/'reports/holdout-input-validation.json',dict(passed=fault!='validation_report_not_passed'))
        if fault=='authoring_mutation':
            (directory/'documents-raw.json').write_text('{"changed":true}',encoding='utf-8')
        if fault=='authoring_addition':
            save(directory/'new-untracked-input.json',dict(added=True))
        if fault=='code_mutation':
            protected.write_text('changed=1\n',encoding='utf-8')
    builder.main=builder_main
    comparison=ModuleType('run_comparison')
    comparison.check_manifest=check_manifest
    comparison.protected_code_files=lambda:[protected]
    comparison.sha=sha
    if fault=='existing_bundle':(sandbox/'holdout/bundle').mkdir()
    if fault=='existing_holdout_manifest':save(sandbox/'holdout-manifest.json',dict(sentinel=True))
    if fault=='existing_search_attempt':save(sandbox/'reports/holdout-attempt.json',dict(sentinel=True))
    if fault=='existing_materialization_attempt':save(sandbox/'reports/holdout-build-attempt-02.json',dict(sentinel=True))
    if fault=='invalid_first_hash':
        first.write_text(json.dumps(dict(opened_at_utc='2026-11-13T00:01:00+00:00',code_manifest_sha256='wrong')),encoding='utf-8')
        original_first=digest(first)
    if fault=='first_open_before_seal':
        first.write_text(json.dumps(dict(opened_at_utc='2026-11-12T00:01:00+00:00',code_manifest_sha256=digest(sandbox/'code-manifest.json'))),encoding='utf-8')
        original_first=digest(first)
    if fault=='normalization_not_passed':
        (directory/'input-normalization-review.json').write_text('{"passed": false}',encoding='utf-8')
    if fault=='ownership_not_passed':
        (directory/'input-ownership-review.json').write_text('{"passed": false}',encoding='utf-8')
    original_functions=(builder.read,builder.write,builder.main,builder.validate,builder.validate_annotations)
    namespace={'__name__':'sandbox_adapter','__file__':str(adapter_path)}
    old_path=list(sys.path)
    error=None
    stdout=io.StringIO()
    try:
        with patch.dict(sys.modules,{'build_holdout':builder,'run_comparison':comparison}),patch.object(sys,'argv',[str(adapter_path),'--execute']),redirect_stdout(stdout):
            exec(compile(SOURCE,str(adapter_path),'exec'),namespace)
            assert namespace['ROOT']==sandbox and namespace['ROUTES']==EXPECTED_ROUTES
            try:namespace['main']()
            except Exception as exc:error=dict(type=type(exc).__name__,message=str(exc))
    finally:
        sys.path[:]=old_path
    result=dict(name=name,fault=fault,error=error,events=events,
                first_open_preserved=digest(first)==original_first,
                original_failure_preserved=digest(sandbox/'reports/holdout-build-failure-01.json')==original_failure,
                builder_functions_restored=original_functions==(builder.read,builder.write,builder.main,builder.validate,builder.validate_annotations),
                result_created=(sandbox/'reports/holdout-build-result-02.json').exists(),
                failure_created=(sandbox/'reports/holdout-build-failure-02.json').exists(),
                attempt_created=(sandbox/'reports/holdout-build-attempt-02.json').exists(),
                actual_new_input_read=False,actual_builder_or_adapter_executed=False)
    save(sandbox/'probe-result.json',result)
    return result


def main():
    previous=json.loads((ROOT/'reports/code-final-review.json').read_text(encoding='utf-8'))['reviewed_source_sha256']
    current={name:digest(ROOT/name) for name in previous}
    assert current==previous
    save(OUTPUT/'protected-code-before.json',current)
    rows=[scenario('success')]
    for fault in ('validation_failure','authoring_mutation','authoring_addition','code_mutation','existing_bundle',
                  'existing_holdout_manifest','existing_search_attempt','existing_materialization_attempt',
                  'invalid_first_hash','first_open_before_seal','normalization_not_passed','ownership_not_passed','validation_report_not_passed'):
        rows.append(scenario(fault,fault))
    after={name:digest(ROOT/name) for name in previous};assert after==current
    save(OUTPUT/'protected-code-after.json',after)
    assert digest(ADAPTER)==SOURCE_SHA256
    save(OUTPUT/'probe-results-01.json',dict(adapter_sha256=digest(ADAPTER),builder_sha256=digest(ROOT/'build_holdout.py'),
                                          rows=rows,protected_code_unchanged=True,actual_new_inputs_read=False))
    print(json.dumps([dict(name=r['name'],error=r['error'],result_created=r['result_created'],first_open_preserved=r['first_open_preserved'],functions_restored=r['builder_functions_restored']) for r in rows],ensure_ascii=False))


if __name__=='__main__':main()
