"""Run real suites once and bind their reports to unchanged code and fixtures."""
from pathlib import Path
import argparse
import os
import subprocess
import sys
from closure_artifacts import ROOT, code_files, inventory, load, now, sha, verify, write

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=('search', 'service'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    out = args.output.resolve()
    assert out.is_relative_to(ROOT/'reports') and not out.exists()
    files = code_files()
    initial = load(ROOT/'reports/initial-copy-manifest.json')
    fixture_files = []
    for entry in initial['files']:
        path = ROOT/entry['path']
        if len(Path(entry['path']).parts) > 1 and Path(entry['path']).parts[0] not in ('tests', 'service'):
            assert sha(path) == entry['sha256'], 'An inherited fixture changed: '+entry['path']
            fixture_files.append(path)
    sources = inventory(files + fixture_files)
    command = [sys.executable, '-B', '-X', 'utf8']
    command += [str(ROOT/'run_search_tests.py' if args.mode == 'search' else ROOT/'service/run_tests.py'), '--output', str(out)]
    environment = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    started = now()
    completed = subprocess.run(command, cwd=ROOT if args.mode == 'search' else ROOT/'service',
                               env=environment, capture_output=True, text=True, encoding='utf8')
    finished = now()
    out.mkdir(parents=True, exist_ok=True)
    with (out/'driver-stdout.txt').open('x', encoding='utf8') as f:
        f.write(completed.stdout)
    with (out/'driver-stderr.txt').open('x', encoding='utf8') as f:
        f.write(completed.stderr)
    unchanged, failure = True, None
    try:
        verify(sources)
        assert inventory(code_files()) == inventory(files), 'Code inventory changed during tests'
    except AssertionError as error:
        unchanged, failure = False, str(error)
    write(out/'source-provenance.json', {
        'started_utc': started, 'finished_utc': finished, 'mode': args.mode,
        'command': command, 'exit_code': completed.returncode,
        'files': sources, 'code_paths': [p.relative_to(ROOT).as_posix() for p in files],
        'unchanged': unchanged, 'source_failure': failure,
        'result_sha256': sha(out/'result.json') if (out/'result.json').is_file() else None,
        'driver_stdout_sha256': sha(out/'driver-stdout.txt')})
    print(completed.stdout.strip())
    if completed.stderr:
        print(completed.stderr.strip(), file=sys.stderr)
    print({'source_files': len(sources), 'source_unchanged': unchanged, 'mode': args.mode})
    raise SystemExit(completed.returncode if unchanged else 3)

if __name__ == '__main__':
    main()
