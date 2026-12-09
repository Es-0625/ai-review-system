"""Apply declared fixture and predecessor-reference substitutions before the baseline."""
from datetime import datetime, timezone

from bootstrap import OLD, ROOT, sha, write_json


TEST_EDITS = {
    'test_audit_review_reference.py': (
        ("fixture = self.fixture(counts=(889, 890))", "fixture = self.fixture(counts=(907, 908))", 2),
    ),
    'test_audit_baseline_selection.py': (
        ("old, current = parent / '2026-11-18-05', parent / '2026-11-18-06'",
         "old, current = parent / '2026-11-18-06', parent / '2026-11-18-07'", 1),
        ("fixture = self.fixture(counts=(871, 872))", "fixture = self.fixture(counts=(889, 890))", 2),
        ("expected = expected.replace(b'counts=(871, 872)', b'counts=(889, 890)')",
         "expected = expected.replace(b'counts=(889, 890)', b'counts=(907, 908)')", 1),
        ("range(889)", "range(907)", 1),
        ("executed=889, passed=889", "executed=907, passed=907", 1),
        ("self.assertEqual(result.get('baseline_ids', {}).get('preserved'), 889)",
         "self.assertEqual(result.get('baseline_ids', {}).get('preserved'), 907)", 1),
    ),
}

EDITS = {f'tests/{name}': edits for name, edits in TEST_EDITS.items()}
EDITS.update({
    'receipt_operation_diagnostics.py': (
        ("INPUTS = ('dev/bundle/tasks.json', 'dev/bundle/assets/documents.json',\n"
         "          'dev/annotations-original/evidence-catalog.json')",
         "DEV = ROOT / 'receipt-operation-dev'\n"
         "INPUTS = ('dev/bundle/tasks.json', 'dev/bundle/assets/documents.json',\n"
         "          'dev/annotations-original/evidence-catalog.json')", 1),
        ("read(ROOT / path) for path in INPUTS", "read(DEV / Path(path).relative_to('dev')) for path in INPUTS", 1),
        ("inputs = {name: sha(ROOT / name) for name in INPUTS}",
         "inputs = {name: sha(DEV / Path(name).relative_to('dev')) for name in INPUTS}", 1),
    ),
    'capture_original_baseline.py': (
        ('2026-11-18-05', '2026-11-18-06', 1),
        ('889', '907', 5),
    ),
    'post_run_audit.py': (
        ('2026-11-18-05', '2026-11-18-06', 2),
        ('BASELINE_TEST_FLOOR = 889', 'BASELINE_TEST_FLOOR = 907', 1),
    ),
})


def substitute(data, edits):
    for before, after, expected_count in edits:
        before, after = before.encode('utf8'), after.encode('utf8')
        assert data.count(before) == expected_count, before
        data = data.replace(before, after)
    return data


def main():
    report = ROOT / 'reports/baseline-infrastructure-edits.json'
    assert not report.exists()
    migrated = {}
    for name, edits in EDITS.items():
        source, target = OLD / name, ROOT / name
        source_data = source.read_bytes()
        assert target.read_bytes() == source_data, name
        migrated[name] = (substitute(source_data, edits), sha(source))
    for name, (data, _) in migrated.items():
        (ROOT / name).write_bytes(data)
    write_json(report, {
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'files': {name: {'original_sha256': original, 'migrated_sha256': sha(ROOT / name),
                         'edits': EDITS[name]} for name, (_, original) in migrated.items()},
    })


if __name__ == '__main__':
    main()
