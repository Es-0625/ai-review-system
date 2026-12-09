"""Read-only protocol comparison excluding every 09/holdout path."""
from pathlib import Path
import ast, hashlib, json, sys

ROOT = Path(__file__).resolve().parents[2]
OLD = ROOT.parent / '2026-11-11-08'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def functions(path):
    tree = ast.parse(path.read_text(encoding='utf8'))
    return {n.name: ast.dump(n, include_attributes=False) for n in tree.body if isinstance(n, ast.FunctionDef)}


def main():
    service = []
    for previous in sorted((OLD / 'service/doc_service').rglob('*.py')):
        relative = previous.relative_to(OLD)
        current = ROOT / relative
        service.append({'path': relative.as_posix(), 'same': current.is_file() and digest(previous) == digest(current)})
    dev = []
    for previous in sorted((OLD / 'holdout/bundle').rglob('*')):
        if not previous.is_file():
            continue
        relative = previous.relative_to(OLD / 'holdout/bundle')
        current = ROOT / 'dev/bundle' / relative
        dev.append({'path': relative.as_posix(), 'same': current.is_file() and digest(previous) == digest(current)})
    old_functions = functions(OLD / 'service/doc_service/search_intent.py')
    new_functions = functions(ROOT / 'service/doc_service/search_intent.py')
    retained = {name: old_functions[name] == new_functions[name]
                for name in ('normalize', 'terms', 'clauses', 'is_negative', 'action_set', 'primary_role', 'time_fit', 'explain')}
    old_metrics, new_metrics = functions(OLD / 'metrics.py'), functions(ROOT / 'metrics.py')
    metric_retained = {name: old_metrics[name] == new_metrics[name] for name in ('evaluate', 'summarize')}
    report = {'compared_service_files': len(service), 'changed_service_files': [r['path'] for r in service if not r['same']],
              'new_service_files': [p.relative_to(ROOT).as_posix() for p in sorted((ROOT / 'service/doc_service').rglob('*.py')) if not (OLD / p.relative_to(ROOT)).exists()],
              'dev_files': len(dev), 'dev_byte_identical': all(r['same'] for r in dev),
              'dev_mismatches': [r['path'] for r in dev if not r['same']],
              'legacy_functions_identical': retained, 'legacy_metric_functions_identical': metric_retained,
              'scope': 'Static source/input comparison only; no service execution, no 09/holdout reads.'}
    with Path(sys.argv[1]).open('x', encoding='utf8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
