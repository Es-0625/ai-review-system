"""One-time checker-side source capture. No model invocation or source mutation."""
import hashlib, json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
WORKSPACE = HERE.parents[4]
RECORDS = HERE.parent
M1 = WORKSPACE / 'ai-review-runs/m1-completion-v01'
C5 = M1 / 'm1-completion-continuation-v05'
RUN = RECORDS / 'd07-meaning-driver-v06/runs/actual18-001'

def row(p):
    p = p.resolve(); b = p.read_bytes()
    return {'record_ref': p.relative_to(WORKSPACE).as_posix(), 'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def write(name, value):
    with (HERE / name).open('x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

roles = {
    'completion': RUN/'execution/completion.json', 'summary': RUN/'execution/summary.json',
    'index': RUN/'execution/result-index.json', 'freeze': RUN/'freeze.json', 'plan': RUN/'plan.json',
    'historical': M1/'d07-u04-confirmation-v01/scoped-expectations.json',
    'approval': M1/'d07-u04-confirmation-v01/confirmation.json',
    'subjects': M1/'d07-u04-confirmation-v01/meaning-repeat-subjects.json',
    'prior_confirmation': M1/'d07-user-confirmation-v01/confirmation.json',
    'general_AA': M1/'future-comparison-general-aa-confirmation-v01/confirmation.json',
    'comparison': C5/'meaning18-analysis-v01/evidence.json',
    'root_review': C5/'meaning18-root-reason-review-v01.json',
    'blocked': C5/'meaning18-adoption-blocked-v01.json',
    'pending': C5/'r1-policy05-meaning-review-v01/pending-user-review.json',
    'confirmation': M1/'policy05-r1-confirmation-v01/confirmation.json',
    'overlay': M1/'policy05-r1-confirmation-v01/expectation-overlay.json',
    'confirmation_preservation': M1/'policy05-r1-confirmation-v01/preservation.json',
    'policy_manifest': RECORDS/'d07-meaning-policy-v05/implementation-manifest.json',
    'driver_manifest': RECORDS/'d07-meaning-driver-v06/implementation-manifest.json',
    'policy_pins': RECORDS/'d07-meaning-policy-v05/source-pins.json',
    'driver_pins': RECORDS/'d07-meaning-driver-v06/source-pins.json',
}

documents = {k: read(p) for k,p in roles.items()}
dependencies = {r['record_ref']: r for r in map(row, roles.values())}
def add_ref(v):
    if not isinstance(v, dict): return
    if 'sha256' in v and 'bytes' in v and ('record_ref' in v or 'path' in v):
        raw = v.get('record_ref', v.get('path')); p = pathlib.Path(raw)
        if not p.is_absolute(): p = WORKSPACE/p
        current = row(p)
        assert current['sha256'] == v['sha256'] and current['bytes'] == v['bytes'], raw
        dependencies[current['record_ref']] = current
        return
    for child in v.values():
        if isinstance(child,dict): add_ref(child)
        elif isinstance(child,list):
            for item in child: add_ref(item)

for k,d in documents.items():
    if k not in ['policy_manifest','driver_manifest','confirmation_preservation']:
        add_ref(d)
for version in ['d07-meaning-policy-v05','d07-meaning-driver-v06']:
    for f in read(RECORDS/version/'implementation-manifest.json')['files']:
        current = row(RECORDS/version/f['path'])
        assert (current['sha256'],current['bytes']) == (f['sha256'],f['bytes'])
        dependencies[current['record_ref']] = current

protected = {}
protection_roots = [p for p in RECORDS.glob('d07-meaning-*') if p.is_dir()]
protection_roots += [M1/p for p in ['d07-user-confirmation-v01','d07-u04-confirmation-v01',
    'future-comparison-general-aa-confirmation-v01','policy05-r1-confirmation-v01']]
protection_roots += [C5/'meaning18-analysis-v01',C5/'r1-policy05-meaning-review-v01']
for base in protection_roots:
    for p in base.rglob('*'):
        if p.is_file(): protected[row(p)['record_ref']] = row(p)
for p in C5.iterdir():
    if p.is_file(): protected[row(p)['record_ref']] = row(p)
for r in dependencies.values(): protected[r['record_ref']] = r

write('dependency-manifest.json', {'schema_version':'D07-ADJUDICATION-DEPENDENCIES-0.1',
    'checker_side_only':True,'roles':{k:row(p) for k,p in roles.items()},
    'files':sorted(dependencies.values(),key=lambda x:x['record_ref'])})
write('preservation-before.json', {'schema_version':'D07-ADJUDICATION-PRESERVATION-0.1',
    'scope':'all preexisting policy01..05, driver01..06 including 408 actual18 files, confirmations, C5 files, and direct dependencies',
    'new_files_added_by_root_outside_these_rows_are_not_mutations':True,
    'actual18_files':sum(1 for p in RUN.rglob('*') if p.is_file()),
    'files':sorted(protected.values(),key=lambda x:x['record_ref'])})
print(json.dumps({'dependencies':len(dependencies),'protected':len(protected),
    'dependency_manifest':row(HERE/'dependency-manifest.json'),
    'preservation_before':row(HERE/'preservation-before.json')}))
