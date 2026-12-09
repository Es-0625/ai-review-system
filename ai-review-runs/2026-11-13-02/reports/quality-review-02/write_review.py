from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
hashes = json.loads((OUT / 'source-hashes.json').read_text(encoding='utf8'))
assert len(hashes) == 48
assert all(hashlib.sha256((OUT / 'code-snapshot' / key).read_bytes()).hexdigest() == value for key, value in hashes.items())
post_snapshot_changes = [key for key, value in hashes.items()
                         if hashlib.sha256((ROOT / key).read_bytes()).hexdigest() != value]
assert post_snapshot_changes == ['seal_inputs.py'], post_snapshot_changes
probes = json.loads((OUT / 'probe-results.json').read_text(encoding='utf8'))
tests = json.loads((OUT / 'focused-tests/result.json').read_text(encoding='utf8'))
boundaries = json.loads((OUT / 'boundaries.json').read_text(encoding='utf8'))
result = {
    'passed': False,
    'known_blockers': ['B9'],
    'review_type': 'independent code quality re-review after B7/B8 fixes',
    'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
    'reviewed_source_sha256': hashes,
    'protected_source_count': 48,
    'code_stable_through_probes_and_snapshot': True,
    'code_stable_through_report_write': False,
    'post_snapshot_changes': post_snapshot_changes,
    'post_snapshot_change_note': 'Root changed seal_inputs.py after the failed review snapshot to strengthen test selection provenance. Service and tested paths remain unchanged. This report applies to its fixed snapshot; review the gate change in the next final review.',
    'resolved_findings': [
        {'id': 'B7', 'status': 'resolved_original_reproductions',
         'evidence': 'Three original full-donor variants now reject; the separate carried-donor bypass is B9.'},
        {'id': 'B8', 'status': 'resolved',
         'evidence': 'Original genitive/new-head probes reject; direct, permitted property and count controls pass.'},
    ],
    'findings': [{
        'id': 'B9', 'priority': 'P1',
        'title': 'Carried subject bypasses whole-donor safety after a later business switch',
        'file': 'service/doc_service/search_intent.py', 'line': 190,
        'query': '은하 표찰 대조를 완료한 문서',
        'source': '은하 표찰 대조는 열 묶음을 다룬다. 앞 세 묶음의 대조를 완료했고 달빛 목록 대조는 다섯 묶음을 다룬다. 뒤 두 묶음의 대조를 완료했다.',
        'expected': 'Keep the valid first 3-part observation; do not link the later 2-part observation across the distinct 달빛 subject.',
        'actual': 'Both quantity 3 and quantity 2 are observed as done/adjacent_quantified_subject/fit supported for 은하. Previous service observes neither.',
        'root_cause': 'explicit_subject rejects the unsafe middle sentence, but a locally accepted adjacent_scope result unconditionally assigns next_adjacent. Subsequent unmatched/excluded clauses do not invalidate that carry. The next sentence reuses the old identity without the whole-donor eligibility check.',
        'recommendation': 'Apply one shared whole-sentence donor gate at initial anchoring and every carry-forward assignment. Preserve valid local observations that precede a later subject switch.',
        'evidence': probes['failures'],
    }],
    'fresh_verification': {
        'independent_probes': {'checks': probes['checks'], 'passed': probes['passed'], 'failures': probes['failures']},
        'original_B7_B8_and_controls': {'checks': 10, 'passed': 10},
        'adjacent_positive_and_expiration_controls': {'checks': 4, 'passed': 4},
        'changed_recall_tests': {key: tests[key] for key in ('executed', 'passed', 'success')},
        'source_boundaries': boundaries,
    },
    'limits': [
        'No final code quality pass artifact is issued while B9 remains.',
        'Whole 589-method and service 61-method suites were not rerun in this review; fresh validation is the 38 recall methods and independent probes.',
        'This remains bounded source grammar; no claim of general Korean semantic correctness or overall retrieval superiority.',
    ],
    'holdout_content_reads': 0,
    'search_dispatch_calls': 0,
    'write_stop': True,
}
with (OUT / 'review.json').open('x', encoding='utf8') as target:
    json.dump(result, target, ensure_ascii=False, indent=2)
    target.write('\n')
print(json.dumps({'passed': False, 'known_blockers': ['B9'], 'protected_files': 48, 'write_stop': True}))
