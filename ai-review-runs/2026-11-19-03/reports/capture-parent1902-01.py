"""Capture the fully closed failed parent; never write into that parent."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
PARENT = ROOT.parent/'2026-11-19-02'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, value):
    with path.open('x',encoding='utf8') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2)
        stream.write('\n')


def main():
    ledger_path = ROOT/'reports/parent1902-artifact-ledger.json'
    summary_path = ROOT/'reports/parent1902-artifact-summary.json'
    assert not ledger_path.exists() and not summary_path.exists()
    code = load(PARENT/'reports/closure-code-seal.json')
    inputs = load(PARENT/'reports/closure-input-seal.json')
    audit = load(PARENT/'reports/holdout-audit-01.json')
    final = load(PARENT/'reports/outcome-finalization-01.json')
    delivery = load(PARENT/'reports/final-delivery-verification-01.json')
    assert audit['passed'] is False and audit['semantic_available'] is True
    assert final['recorded'] and final['acceptance_passed'] is False and final['completed_workstreams'] == 0
    assert delivery['passed'] and all(delivery['checks'].values())
    assert final['audit_sha256'] == sha(PARENT/'reports/holdout-audit-01.json')
    for entry in code['files'] + inputs['files']:
        assert sha(PARENT/entry['path']) == entry['sha256'],entry['path']
    refs = code['references']
    for key,copy_name,expected in (('tests','parent1902-inherited-tests.json',1241),('service_tests','parent1902-inherited-service-tests.json',61)):
        path = PARENT/refs[key]['path']
        assert sha(path) == refs[key]['sha256'] == sha(ROOT/'reports'/copy_name)
        result=load(path)
        assert result['passed'] == result['executed'] == expected
    artifacts = {
        'code_seal':'reports/closure-code-seal.json',
        'input_seal':'reports/closure-input-seal.json',
        'trial_manifest':'reports/holdout-01/run-input-manifest.json',
        'trial_paired':'reports/holdout-01/paired-results.jsonl',
        'trial_summary':'reports/holdout-01/summary.json',
        'semantic':'reports/semantic-holdout-01.json',
        'spec_holdout_review':'reports/spec-holdout-01/review.json',
        'audit':'reports/holdout-audit-01.json',
        'audit_attempt':'reports/closure-holdout-audit-attempt.json',
        'outcome_finalization':'reports/outcome-finalization-01.json',
        'delivery_verification':'reports/final-delivery-verification-01.json',
        'search_tests':refs['tests']['path'],
        'service_tests':refs['service_tests']['path'],
        'readme':'README.md','development':'DEVELOPMENT.md','implementation':'IMPLEMENTATION.md',
    }
    paths = sorted(p for p in PARENT.rglob('*') if p.is_file())
    inventory = []
    for p in paths:
        inventory.append({'path':p.relative_to(ROOT.parents[1]).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size})
    assert paths == sorted(p for p in PARENT.rglob('*') if p.is_file()),'Parent inventory changed during capture'
    for entry in code['files'] + inputs['files']:
        assert sha(PARENT/entry['path']) == entry['sha256'],entry['path']
    main_path = ROOT.parents[1]/'ai-review-system-design.md'
    assert sha(main_path) == final['main_after_sha256']
    with (ROOT/'reports/main-before.md').open('xb') as stream:stream.write(main_path.read_bytes())
    write(ledger_path,inventory)
    prior = {key:audit[key] for key in ('verified_original_artifacts','verified_parent09_artifacts','verified_parent1901_artifacts')}
    assert sum(prior.values()) == 74442
    write(summary_path,{
        'captured_utc':datetime.now(timezone.utc).isoformat(),
        'parent':PARENT.name,'parent_root':str(PARENT),
        'files':len(inventory),'count':len(inventory),'bytes':sum(item['bytes'] for item in inventory),
        'ledger_path':'reports/parent1902-artifact-ledger.json','ledger_sha256':sha(ledger_path),
        'code_files':len(code['files']),'input_files':len(inputs['files']),
        'inherited_search_tests':1241,'inherited_service_tests':61,
        'prior_preservation':prior,'combined_preserved_files':74442+len(inventory),
        'artifacts':{key:{'path':name,'sha256':sha(PARENT/name)} for key,name in artifacts.items()},
        'main_snapshot_sha256':sha(ROOT/'reports/main-before.md'),
        'capture_script_sha256':sha(Path(__file__)),
        'scope':'Final failed one-shot parent and its records. No writes to the parent after capture.'})
    print({'count':len(inventory),'ledger_sha256':sha(ledger_path),'combined_files':74442+len(inventory)})


if __name__=='__main__':
    main()
