"""Keep the historical strict-reference definition on newly saved results."""
import argparse
from pathlib import Path
from closure_artifacts import ROOT, load, now, rows, sha, write
from closure_continuation import DATASETS
import post_run_audit as historical_audit

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', choices=DATASETS, required=True)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    dataset = ROOT/args.dataset
    tasks = load(dataset/'bundle/tasks.json')
    documents = load(dataset/'bundle/assets/documents.json')
    catalog = load(dataset/'annotations/evidence-catalog.json')
    focus = load(dataset/'annotations/task-focus.json')['rows']
    paired = {r['task_id']: r for r in rows(args.run/'paired-results.jsonl')}
    diagnostics, extra = historical_audit.evidence_diagnostics(tasks, paired, catalog, documents, focus)
    producer = load(args.run/'evidence-audit.json')
    # The producer adds a prose scope label; the independent implementation
    # returns the same computed fields without that descriptive metadata.
    producer_core = {k: v for k, v in producer.items() if k != 'scope'}
    diagnostics_core = {k: v for k, v in diagnostics.items() if k != 'scope'}
    strict = historical_audit.state_reference_recall(tasks, focus, catalog, diagnostics['details'])
    if args.dataset == 'current-dev':
        assert strict['reference_claims'] == 34, 'Historical denominator must not change'
    elif args.dataset == 'promoted-dev':
        assert strict['reference_claims'] == 57, 'Promoted reference denominator must not change'
    write(args.output, {
        'created_utc': now(), 'dataset': args.dataset, 'service_calls': 0,
        'definitions_source_sha256': sha(ROOT/'post_run_audit.py'),
        'paired_sha256': sha(args.run/'paired-results.jsonl'),
        'producer_evidence_sha256': sha(args.run/'evidence-audit.json'),
        'producer_matches_independent': producer == diagnostics,
        'producer_computed_fields_match': producer_core == diagnostics_core,
        'excluded_comparison_metadata': ['scope'],
        'state_reference_recall': strict,
        'evidence_diagnostics': diagnostics, 'structural_observations': extra,
        'recalculation_failures': historical_audit.FAILURES,
        'scope': 'Unchanged historical reference denominator and matching rules; separate from the new critical-fact/public-answer acceptance gates.'})
    print({'denominator': strict['reference_claims'], 'recalled': strict['recalled_claims'],
           'states': strict['state_verified_claims'], 'producer_computed_fields_match': producer_core == diagnostics_core,
           'recalculation_failures': len(historical_audit.FAILURES)})

if __name__ == '__main__':
    main()
