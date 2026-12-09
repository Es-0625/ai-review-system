"""Independently execute the preserved support-reduction inputs on one tree."""
from pathlib import Path
import argparse
import hashlib
import json
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('service_path', type=Path)
    parser.add_argument('output_name')
    args = parser.parse_args()
    target = OUT / args.output_name
    assert target.parent == OUT and not target.exists()
    source = ROOT / 'reports/impl-support-reduction-01/cases-before-v2.json'
    cases = json.loads(source.read_text(encoding='utf8'))['cases']
    sys.path.insert(0, str(args.service_path.resolve()))
    from doc_service.search_intent import query_constraints, target_evidence
    rows = []
    for case in cases:
        requirements = query_constraints(case['query'])
        evidence = target_evidence(requirements, case['body'])
        rows.append({key: case[key] for key in ('test_file', 'old_method', 'actor', 'query', 'body')}
                    | {'requirements': requirements, 'evidence': evidence})
    observations = [item for row in rows for item in row['evidence']['observations']]
    result = {
        'service_path': str(args.service_path.resolve()),
        'input_path': str(source),
        'input_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
        'counts': {
            'cases': len(rows), 'observations': len(observations),
            'done': sum(item['observed_state'] == 'done' for item in observations),
            'uncertain': sum(item['observed_state'] == 'uncertain' for item in observations),
            'supported': sum(item['fit']['status'] == 'supported' for item in observations),
        },
        'rows': rows,
    }
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print(json.dumps(result['counts']))


if __name__ == '__main__':
    main()
