"""Preserve a rejected candidate before any corrective changes."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parent

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--attempt', type=int, required=True)
    parser.add_argument('--review', required=True)
    args = parser.parse_args()
    stem = f'{args.attempt:02}'
    record_path = ROOT / f'reports/candidate-{stem}-before.json'
    record = json.loads(record_path.read_text(encoding='utf8'))
    files = {**record['source_sha256'], **record['support_source_sha256']}
    review = (ROOT / args.review).resolve()
    assert review.is_relative_to(ROOT / 'reports') and review.is_file()
    assert all(sha(ROOT / name) == digest for name, digest in files.items())
    target = ROOT / f'reports/candidate-{stem}-archive'
    target.mkdir(exist_ok=False)
    copies = []
    for name, digest in files.items():
        destination = target / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, destination)
        assert sha(destination) == digest
        copies.append({'path': name, 'sha256': digest, 'bytes': destination.stat().st_size})
    result = {'saved_at_utc': datetime.now(timezone.utc).isoformat(),
        'candidate_before': record_path.relative_to(ROOT).as_posix(), 'candidate_before_sha256': sha(record_path),
        'review': review.relative_to(ROOT).as_posix(), 'review_sha256': sha(review), 'files': copies,
        'policy': 'All failed executions/reviews remain at their original exclusive paths; this archive preserves the rejected code and supplemental fixtures.'}
    with (target / 'manifest.json').open('x', encoding='utf8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print({'candidate': stem, 'files_preserved': len(copies)})

if __name__ == '__main__':
    main()
