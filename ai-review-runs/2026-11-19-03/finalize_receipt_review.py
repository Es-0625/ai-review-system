"""Bind two actual independent reviews to the current frozen candidate."""
from datetime import datetime, timezone
from pathlib import Path
import argparse
import hashlib
import json

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    from run_comparison import protected_code_files
    from capture_candidate import SUPPORT_PATHS
    parser = argparse.ArgumentParser()
    parser.add_argument('--candidate', type=int, required=True)
    args = parser.parse_args()
    stem = f'{args.candidate:02}'
    files = {p.relative_to(ROOT).as_posix(): sha(p) for p in protected_code_files()}
    support = {name: sha(ROOT / name) for name in SUPPORT_PATHS}
    paths = {'spec': f'reports/spec-review-{stem}/review.json',
             'quality': f'reports/quality-review-{stem}/review.json'}
    reviews = {}
    for kind, name in paths.items():
        review = read(ROOT / name)
        assert review['passed'] is True and review['known_blockers'] == [], name
        assert review['reviewed_source_sha256'] == files, name
        assert review['reviewed_support_source_sha256'] == support, name
        reviews[kind] = {'path': name, 'sha256': sha(ROOT / name)}
    before = read(ROOT / f'reports/candidate-{stem}-before.json')
    after = read(ROOT / f'reports/candidate-{stem}-after.json')
    assert before['source_sha256'] == after['source_sha256'] == files
    assert before['support_source_sha256'] == after['support_source_sha256'] == support
    assert after['source_unchanged'] and after['test_success']
    assert after['tests_run'] == f'reports/full-tests-{stem}'
    tests = read(ROOT / after['tests_run'] / 'result.json')
    assert tests['success'] and tests['executed'] == tests['passed']
    assert not tests['failures'] and not tests['errors'] and not tests['skipped']
    record = {'passed': True, 'known_blockers': [],
              'finalized_at_utc': datetime.now(timezone.utc).isoformat(),
              'reviewed_source_sha256': files, 'reviewed_support_source_sha256': support,
              'reviews': reviews, 'selected_candidate': args.candidate,
              'candidate_provenance': {name: sha(ROOT / name) for name in
                  (f'reports/candidate-{stem}-before.json', f'reports/candidate-{stem}-after.json')},
              'test_run': after['tests_run'], 'tests_executed': tests['executed'],
              'prior_rejected_artifacts': [str(p.relative_to(ROOT).as_posix()) for p in
                  sorted((ROOT / 'reports').glob('candidate-*-archive/manifest.json'))],
              'scope': 'Final review linkage only. Does not certify fresh evaluation correctness or universal language coverage.',
              'fresh_holdout_read': False, 'search_calls': 0, 'service_calls': 0}
    with (ROOT / 'reports/code-final-review.json').open('x', encoding='utf8') as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2)
    print({'passed': True, 'code_files': len(files), 'support_files': len(support),
           'actual_tests': tests['executed']})


if __name__ == '__main__':
    main()
