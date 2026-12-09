"""Apply the declared audit-only 2026-11-18 fixture migration once."""
from datetime import datetime, timezone
from pathlib import Path
import ast
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.parent / '2026-11-14-03'


def digest(value):
    return hashlib.sha256(value).hexdigest()


def encoded(before, after, count=1):
    return before.encode('utf8'), after.encode('utf8'), count


BASELINE_EDITS = (
    encoded("old, current = parent / '2026-11-14-02', parent / '2026-11-14-03'",
            "old, current = parent / '2026-11-14-03', parent / '2026-11-18-01'"),
    encoded("'test_recall_report_facts.py'", "'test_execution_fact_reports.py'", 2),
    encoded("'test_recall_report_target.py'", "'test_execution_fact_target.py'"),
    encoded('b"(ROOT / \'dev/bundle/tasks.json\')\\n(ROOT / \'dev/bundle/assets/documents.json\')\\n"',
            'b"(ROOT / \'dev/bundle/tasks.json\')\\n(ROOT / \'dev/bundle/assets/documents.json\')\\n(ROOT / \'dev/annotations/evidence-catalog.json\')\\n"', 2),
    encoded('b"        for folder, count, second in ((\'baseline-01\', counts[0], 1), (\'actual-final\', counts[1], 2)):\\n"',
            'b"        for folder, count, second in ((getattr(module, \'BASELINE_RUN\', \'baseline-01\'), counts[0], 1), (\'actual-final\', counts[1], 2)):\\n"'),
    encoded('b"        fixture = self.fixture(counts=(663, 664))\\n"',
            'b"        fixture = self.fixture(counts=(720, 721))\\n"', 2),
    encoded("if name.startswith('test_recall_report_'):", "if name.startswith('test_execution_fact_'):"),
    encoded('expected = expected.replace(b"\'dev/bundle/", b"\'recall-report-dev/bundle/")',
            'expected = expected.replace(b"\'dev/", b"\'execution-fact-dev/")'),
    encoded('                expected = expected.replace(b"((\'baseline-01\', counts[0], 1)", b"((getattr(module, \'BASELINE_RUN\', \'baseline-01\'), counts[0], 1)")\n', ''),
    encoded("expected = expected.replace(b'counts=(663, 664)', b'counts=(720, 721)')",
            "expected = expected.replace(b'counts=(720, 721)', b'counts=(765, 766)')"),
    encoded("range(720)", "range(765)"),
    encoded("executed=720, passed=720", "executed=765, passed=765"),
    encoded("self.assertEqual(result.get('baseline_ids', {}).get('preserved'), 720)",
            "self.assertEqual(result.get('baseline_ids', {}).get('preserved'), 765)"),
)

FIXTURE_EDITS = {
    name: tuple(encoded("'dev/" + path + "'", "'execution-fact-dev/" + path + "'")
                for path in ('bundle/tasks.json', 'bundle/assets/documents.json', 'annotations/evidence-catalog.json'))
    for name in ('test_execution_fact_reports.py', 'test_execution_fact_target.py')
}
FIXTURE_EDITS['test_audit_review_reference.py'] = (
    encoded('fixture = self.fixture(counts=(720, 721))', 'fixture = self.fixture(counts=(765, 766))', 2),
)
FIXTURE_EDITS['test_audit_baseline_selection.py'] = BASELINE_EDITS


def main():
    ledger = ROOT / 'reports/audit-migration-ledger.json'
    if ledger.exists():
        raise RuntimeError('This exact migration has already been recorded')
    changed = []
    for name in ('test_audit_review_reference.py', 'test_audit_baseline_selection.py'):
        original = (OLD / 'tests' / name).read_bytes()
        target = ROOT / 'tests' / name
        if target.read_bytes() != original:
            raise RuntimeError('Expected unmodified inherited audit test: ' + name)
        expected = original
        substitutions = []
        for before, after, count in FIXTURE_EDITS[name]:
            actual = expected.count(before)
            if actual != count:
                raise RuntimeError(f'{name}: expected {count} occurrences, found {actual}: {before!r}')
            expected = expected.replace(before, after)
            substitutions.append(dict(before=before.decode('utf8'), after=after.decode('utf8'), occurrences=count))
        ast.parse(expected.decode('utf8'))
        target.write_bytes(expected)
        changed.append(dict(path=target.relative_to(ROOT).as_posix(), original_sha256=digest(original),
                            migrated_sha256=digest(expected), substitutions=substitutions))

    target = ROOT / 'verify_change_boundaries.py'
    before = target.read_bytes()
    if before != (OLD / 'verify_change_boundaries.py').read_bytes():
        raise RuntimeError('Expected unmodified inherited boundary verifier')
    source = before.decode('utf8')
    first, last = source.index('FIXTURE_EDITS={'), source.index('\ndef sha(p):')
    declaration = 'FIXTURE_EDITS={\n'
    for name, substitutions in FIXTURE_EDITS.items():
        declaration += f'    {name!r}: (\n'
        for original, migrated, count in substitutions:
            declaration += f'        ({original!r}, {migrated!r}, {count}),\n'
        declaration += '    ),\n'
    declaration += '}\n'
    source = source[:first] + declaration + source[last:]
    old_path = "ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-14-02'"
    if source.count(old_path) != 1:
        raise RuntimeError('Unexpected inherited boundary OLD declaration')
    source = source.replace(old_path, "ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-14-03'")
    ast.parse(source)
    target.write_bytes(source.encode('utf8'))
    changed.append(dict(path=target.relative_to(ROOT).as_posix(), original_sha256=digest(before),
                        migrated_sha256=digest(target.read_bytes()),
                        change='OLD path and finite exact FIXTURE_EDITS only; main comparator and assertions unchanged.'))
    report = dict(recorded_at_utc=datetime.now(timezone.utc).isoformat(), reference='../' + OLD.name,
                  baseline_run='baseline-02', baseline_floor=765, changed=changed,
                  holdout_content_read=False, production_source_content_read=False,
                  policy='Finite byte substitutions with exact occurrence counts; every other inherited byte must match.')
    with ledger.open('x', encoding='utf8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({'migrated': [row['path'] for row in changed], 'ledger': ledger.relative_to(ROOT).as_posix()}))


if __name__ == '__main__':
    main()
