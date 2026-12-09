"""Apply the declared fixture and previous-run reference changes before the baseline."""
from datetime import datetime, timezone
from pathlib import Path

from bootstrap import OLD, ROOT, sha, write_json


TEST_EDITS = {
    'test_audit_review_reference.py': (
        ("fixture = self.fixture(counts=(871, 872))", "fixture = self.fixture(counts=(889, 890))", 2),
    ),
    'test_audit_baseline_selection.py': (
        ("old, current = parent / '2026-11-18-04', parent / '2026-11-18-05'",
         "old, current = parent / '2026-11-18-05', parent / '2026-11-18-06'", 1),
        ("fixture = self.fixture(counts=(853, 854))", "fixture = self.fixture(counts=(871, 872))", 2),
        ("expected = expected.replace(b'counts=(853, 854)', b'counts=(871, 872)')",
         "expected = expected.replace(b'counts=(871, 872)', b'counts=(889, 890)')", 1),
        ("range(871)", "range(889)", 1),
        ("executed=871, passed=871", "executed=889, passed=889", 1),
        ("self.assertEqual(result.get('baseline_ids', {}).get('preserved'), 871)",
         "self.assertEqual(result.get('baseline_ids', {}).get('preserved'), 889)", 1),
    ),
}

EDITS = {f'tests/{name}': edits for name, edits in TEST_EDITS.items()}
EDITS.update({
    'approval_operation_diagnostics.py': (
        ("INPUTS = ('dev/bundle/tasks.json', 'dev/bundle/assets/documents.json',\n"
         "          'dev/annotations-original/evidence-catalog.json')",
         "DEV = ROOT / 'approval-operation-dev'\n"
         "INPUTS = ('dev/bundle/tasks.json', 'dev/bundle/assets/documents.json',\n"
         "          'dev/annotations-original/evidence-catalog.json')", 1),
        ("read(ROOT / path) for path in INPUTS", "read(DEV / Path(path).relative_to('dev')) for path in INPUTS", 1),
        ("inputs = {path: sha(ROOT / path) for path in INPUTS}",
         "inputs = {path: sha(DEV / Path(path).relative_to('dev')) for path in INPUTS}", 1),
    ),
    'capture_original_baseline.py': (
        ('2026-11-18-04', '2026-11-18-05', 1),
        ('871', '889', 5),
    ),
    'post_run_audit.py': (
        ('2026-11-18-04', '2026-11-18-05', 2),
        ('BASELINE_TEST_FLOOR = 871', 'BASELINE_TEST_FLOOR = 889', 1),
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
