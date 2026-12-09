from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
hashes = json.loads((OUT / 'source-hashes.json').read_text(encoding='utf8'))
assert len(hashes) == 49
assert all(hashlib.sha256((OUT / 'code-snapshot' / key).read_bytes()).hexdigest() == value for key, value in hashes.items())
post_snapshot_changes = [key for key, value in hashes.items()
                         if hashlib.sha256((ROOT / key).read_bytes()).hexdigest() != value]
assert not post_snapshot_changes, post_snapshot_changes
probes = json.loads((OUT / 'probe-results.json').read_text(encoding='utf8'))
tests = json.loads((OUT / 'focused-tests/result.json').read_text(encoding='utf8'))
boundaries = json.loads((OUT / 'boundaries.json').read_text(encoding='utf8'))
result = {
    'passed': False,
    'known_blockers': ['B11'],
    'review_type': 'independent code quality re-review after B9 common donor gate',
    'reviewed_at_utc': datetime.now(timezone.utc).isoformat(),
    'reviewed_source_sha256': hashes,
    'protected_source_count': 49,
    'code_stable_through_review': True,
    'resolved_findings': [
        {'id': 'B9', 'status': 'resolved_original_reproductions',
         'evidence': 'All 18 quality-review-02 cases pass; every cross-sentence assignment is gated. Remaining eligibility weakness is B11.'},
    ],
    'findings': [{
        'id': 'B11', 'priority': 'P1',
        'title': 'Unrestricted donor remainder hides an explicit alternate subject marked by 도 or 만',
        'file': 'service/doc_service/evidence_links.py', 'line': 186,
        'query': '은하 표찰 대조를 완료한 문서',
        'source': '은하 표찰 대조는 열 묶음을 다루며 달빛 목록도 다섯 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.',
        'expected': 'Do not bind the following omitted subject to 은하 when another subject is explicitly present.',
        'actual': 'One quantity-3 done/adjacent_quantified_subject/fit-supported observation for 은하; previous service has no observations. Both 도 and 만 reproduce this in initial and carry-forward paths.',
        'root_cause': 'The common gate counts only known actions and words ending 은/는/이/가. The rest of the donor sentence is unrestricted, so another named subject using 도/만 plus an omitted repeated action survives. The shared call-site invariant is now correct, but eligibility does not establish one subject.',
        'recommendation': 'Accept a bounded complete donor surface and reject unparsed competing targets/clauses. Avoid treating an expanded particle/conjunction blacklist as a sufficient single-subject proof. Preserve valid current local observations before a rejected carry.',
        'evidence': probes['failures'],
    }],
    'fresh_verification': {
        'independent_probes': {'checks': probes['checks'], 'passed': probes['passed'], 'failures': probes['failures']},
        'all_previous_quality_cases': {'checks': 18, 'passed': 18},
        'single_subject_particle_controls': {'checks': 2, 'passed': 2},
        'changed_recall_tests': {key: tests[key] for key in ('executed', 'passed', 'success')},
        'source_boundaries': boundaries,
    },
    'gate_review': 'Root B10 selection/log-coverage repair source read; independent spec06 verdict not yet available, so final gate approval is deferred.',
    'limits': [
        'No final code quality pass artifact is issued while B11 remains.',
        'The complete 593-method and service 61-method suites were not rerun here. Fresh validation is 42 recall methods plus independent synthetic probes.',
        'No holdout content or evaluation/search requests were used in this review.',
    ],
    'holdout_content_reads': 0,
    'search_dispatch_calls': 0,
    'write_stop': True,
}
with (OUT / 'review.json').open('x', encoding='utf8') as target:
    json.dump(result, target, ensure_ascii=False, indent=2)
    target.write('\n')
print(json.dumps({'passed': False, 'known_blockers': ['B11'], 'protected_files': 49, 'write_stop': True}))
