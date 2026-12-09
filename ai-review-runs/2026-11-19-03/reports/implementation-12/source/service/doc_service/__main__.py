import argparse
import json
from pathlib import Path
import sys
from .dispatcher import Service, EnvelopeError


def main(argv=None):
    parser = argparse.ArgumentParser(description='Offline P1-R synthetic document service')
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--state-dir', type=Path, required=True)
    parser.add_argument('--provider', choices=['recorded'], default='recorded')
    parser.add_argument('--clock', default='2026-11-11T00:00:00Z')
    parser.add_argument('--search-mode', choices=['body', 'metadata', 'improved'], default='metadata')
    args = parser.parse_args(argv)
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'): stream.reconfigure(encoding='utf-8', errors='strict')
    try:
        service = Service(args.assets, args.state_dir, args.clock, args.provider, search_mode=args.search_mode)
    except Exception:
        print('STARTUP_ERROR: invalid service configuration', file=sys.stderr)
        return 2
    try:
        for raw_line in sys.stdin.buffer:
            try:
                line = raw_line.decode('utf-8')
                request = json.loads(line, parse_constant=lambda value: (_ for _ in ()).throw(ValueError('Non-finite JSON')))
                response = service.dispatch(request)
            except (ValueError, EnvelopeError, UnicodeError):
                print('ENVELOPE_ERROR: malformed JSON request', file=sys.stderr)
                return 2
            print(json.dumps(response, ensure_ascii=False, allow_nan=False), flush=True)
        return 0
    finally:
        service.close()


if __name__ == '__main__':
    raise SystemExit(main())
