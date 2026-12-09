"""One actual three-arm search per question, with verified and candidate lanes."""
from collections import Counter
from copy import deepcopy
from itertools import permutations
from pathlib import Path
import argparse
import json
import shutil
import sys
import time
import traceback

from closure_artifacts import ROOT, append, bundle_files, code_files, evaluation_authoring_files, inventory, load, now, rows, sha, verify, write
from closure_continuation import (DATASETS, historical_trial_path, validate_continuation_seal,
                                  verify_development_copies, verify_input_chain)
sys.path.insert(0, str(ROOT/'service'))
from doc_service.dispatcher import Service
from doc_service.search import explain, tokenize
from metrics import ARMS, evaluate, semantic_summary, summarize
from evidence_validation import audit_evidence, summarize_evidence, validate_annotations


def projected_candidate_response(response):
    projected = deepcopy(response)
    if projected['ok']:
        projected['data']['results'] = deepcopy(projected['data'].get('candidates', projected['data']['results']))
    return projected


class Trial:
    def __init__(self, dataset, output):
        self.dataset = dataset
        self.output = output.resolve()
        assert self.output.is_relative_to(ROOT/'reports') and not self.output.exists()
        if dataset in ('current-dev', 'promoted-dev'):
            verify_development_copies(ROOT)
        if dataset == 'holdout':
            seal = load(ROOT/'reports/closure-input-seal.json')
            verify(seal['files'])
            code_seal = load(ROOT/'reports/closure-code-seal.json')
            validate_continuation_seal(ROOT, code_seal)
            verify_input_chain(ROOT, code_seal, seal)
            verify(code_seal['files'])
            assert code_seal['files'] == inventory(code_files()), 'Code seal coverage changed'
            assert seal['files'] == inventory(bundle_files('holdout') + evaluation_authoring_files()), 'Input seal coverage changed'
            write(ROOT/'reports/closure-holdout-attempt.json', {
                'claimed_utc': now(), 'output': self.output.relative_to(ROOT).as_posix(),
                'code_seal_sha256': sha(ROOT/'reports/closure-code-seal.json'),
                'input_seal_sha256': sha(ROOT/'reports/closure-input-seal.json'),
                'policy': 'One attempt including failures. Never overwrite or rerun this holdout.'})
        self.output.mkdir(parents=True)
        self.services, self.records, self.sequence = {}, [], 0

    def request(self, rid, owner, op, args):
        return {'request_id': rid, 'token': f'synthetic-{owner}-token', 'op': op, 'args': args}

    def call(self, arm, request):
        self.sequence += 1
        append(self.output/'requests.jsonl', {'sequence': self.sequence, 'arm': arm, 'request': request})
        start = time.perf_counter_ns()
        response = self.services[arm].dispatch(deepcopy(request))
        elapsed = (time.perf_counter_ns()-start)/1e6
        append(self.output/'responses.jsonl', {'sequence': self.sequence, 'arm': arm,
               'request_id': request['request_id'], 'response': response, 'elapsed_ms': elapsed})
        assert response['request_id'] == request['request_id']
        assert set(response) == {'request_id', 'ok', 'state', 'data', 'error'}
        return response, elapsed

    def execute(self):
        bundle = ROOT/self.dataset/'bundle'
        annotation = ROOT/self.dataset/'annotations'
        files = inventory(code_files() + bundle_files(self.dataset))
        write(self.output/'run-input-manifest.json', {'dataset': self.dataset, 'created_utc': now(), 'files': files})
        for path in code_files():
            dest = self.output/'code-snapshot'/path.relative_to(ROOT)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest)
        docs, tasks = load(bundle/'assets/documents.json'), load(bundle/'tasks.json')
        catalog, focus_rows = load(annotation/'evidence-catalog.json'), load(annotation/'task-focus.json')['rows']
        assert len(docs) == 36 and len(tasks) == 72
        assert Counter(t['answerability'] for t in tasks) == {'answerable': 60, 'unanswerable': 12}
        assert len({t['task_id'] for t in tasks}) == 72
        write(self.output/'annotation-input-validation.json', validate_annotations(tasks, docs, catalog, focus_rows))
        metadata = {m['doc_id']: m['recorded_ai_response'] for m in load(bundle/'assets/metadata.json')}
        candidates = {o: sorted(d['doc_id'] for d in docs if d['owner'] == o) for o in sorted({d['owner'] for d in docs})}
        assert all(len(v) == 12 for v in candidates.values())
        before, setup, usage = {}, [], {}
        for arm in ARMS:
            svc = Service(bundle/'assets', self.output/'states'/arm, search_mode=arm)
            self.services[arm] = svc
            for d in docs:
                ing, _ = self.call(arm, self.request('ingest-'+d['doc_id'], d['owner'], 'ingest', {'path': d['path'], 'client_document_id': d['doc_id']}))
                assert ing['ok'] and ing['state'] == 'received'
                done, _ = self.call(arm, self.request('process-'+d['doc_id'], d['owner'], 'process', {'doc_id': d['doc_id'], 'expected_version': 1}))
                assert done['ok'] and done['state'] == 'ready'
                actual = svc.repo.get_document(d['owner'], d['doc_id'])
                assert actual['text'] == d['expected_text'] and actual['metadata'] == metadata[d['doc_id']]
                assert sha(svc.repo.blob_path(d['owner'], actual['original_sha256'])) == d['sha256']
                content = actual['text'] if arm == 'body' else ' '.join([actual['text'], actual['metadata']['title'], actual['metadata']['category'], *actual['metadata']['tags']])
                index = svc.repo.get('search_index', d['owner'], d['doc_id'])
                assert index['tokens'] == dict(Counter(tokenize(content))) and index['version'] == 1
                setup.append({'arm': arm, 'doc_id': d['doc_id'], 'ready_text_metadata_blob_index_match': True})
            assert svc.provider.calls == [{'doc_id': d['doc_id'], 'version': 1} for d in docs]
            before[arm] = svc.repo.inspect()
            write(self.output/f'{arm}-before.json', before[arm])
        assert before['body']['documents'] == before['metadata']['documents'] == before['improved']['documents']
        assert before['metadata']['index'] == before['improved']['index']
        write(self.output/'setup.json', setup)
        write(self.output/'controls.json', {'candidate_sets': candidates, 'same_documents': True,
              'same_metadata': True, 'limit': 20, 'order': 'six permutations cyclic',
              'raw_query_only': True, 'live_service_ai_calls': 0,
              'lanes': 'body/metadata: raw retrieval; improved.results: supported question/browse documents; improved.candidates: topical retrieval',
              'note': 'Only actor token, raw query, request ID and limit cross the search API; no gold or intent.'})
        orders = list(permutations(ARMS))
        for i, task in enumerate(tasks):
            record = deepcopy(task)
            record['order'] = list(orders[i % 6])
            request = self.request('query-'+task['task_id'], task['actor'], 'search', {'query': task['query'], 'limit': 20})
            for arm in record['order']:
                response, elapsed = self.call(arm, request)
                result = response['data']['results'] if response['ok'] else []
                assert len({r['doc_id'] for r in result}) == len(result)
                assert all(r['doc_id'] in candidates[task['actor']] and r['version'] == r['indexed_version'] == 1 and r['score'] > 0 for r in result)
                assert result == sorted(result, key=lambda r: (-r['score'], r['doc_id']))
                record[arm] = {**evaluate(task, response), 'response': response, 'elapsed_ms': elapsed}
                if arm == 'improved':
                    explanations = {d: explain(task['query'], self.services[arm].repo.get_document(task['actor'], d)) for d in candidates[task['actor']]}
                    assert all(explanations[r['doc_id']]['score'] == r['score'] for r in result)
                    record[arm]['candidate_explanations'] = explanations
                    record[arm]['candidate_evaluation'] = evaluate(task, projected_candidate_response(response))
            self.records.append(record)
            append(self.output/'paired-results.jsonl', record)
        for arm, svc in self.services.items():
            after = svc.repo.inspect()
            assert after == before[arm]
            write(self.output/f'{arm}-after.json', after)
            usage[arm] = {o: svc.repo.usage(o) for o in candidates}
            assert all(v['monthly_documents'] == 12 and v['monthly_queries'] == sum(t['actor'] == o and t[arm]['execution_ok'] for t in self.records) for o, v in usage[arm].items())
        assert usage['body'] == usage['metadata'] == usage['improved']
        write(self.output/'usage.json', usage)
        if self.dataset in ('current-dev', 'promoted-dev'):
            previous = {r['task_id']: r for r in rows(historical_trial_path(ROOT, self.dataset))}
            exact = all(r[a]['response'] == previous[r['task_id']][a]['response'] for r in self.records for a in ('body', 'metadata'))
            assert exact, 'Baseline mode response changed'
            write(self.output/'baseline-response-check.json', {'passed': exact, 'responses': 144})
        public = summarize(self.records)
        candidate_rows = deepcopy(self.records)
        for row in candidate_rows:
            row['improved'] = row['improved']['candidate_evaluation']
        candidate_summary = summarize(candidate_rows)
        texts, focus = {d['doc_id']: d['expected_text'] for d in docs}, {f['task_id']: f for f in focus_rows}
        evidence = summarize_evidence([audit_evidence(r, r['improved'].get('candidate_explanations', {}), catalog, texts, focus.get(r['task_id'])) for r in self.records])
        write(self.output/'evidence-audit.json', evidence)
        summary = {**public, 'dataset': self.dataset, 'status': 'completed',
                   'created_utc': now(), 'documents': 36, 'tasks': 72, 'public_requests': self.sequence,
                   'candidate_metrics': candidate_summary, 'semantic_diagnostics': semantic_summary(self.records),
                   'by_kind': {k: summarize([r for r in self.records if r['kind'] == k]) for k in sorted({t['kind'] for t in tasks})},
                   'run_input_manifest_sha256': sha(self.output/'run-input-manifest.json'), 'live_service_ai_calls': 0}
        assert all(v['execution_failures'] == 0 for v in public['arms'].values())
        verify(files)
        write(self.output/'summary.json', summary)
        return summary

    def close(self):
        for service in self.services.values():
            service.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', choices=DATASETS, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    trial = Trial(args.dataset, args.output)
    try:
        result = trial.execute()
        print(json.dumps({k: result[k] for k in ('dataset', 'status', 'arms', 'candidate_metrics')}, ensure_ascii=False))
    except Exception:
        write(trial.output/'failure.json', {'created_utc': now(), 'completed_tasks': len(trial.records), 'traceback': traceback.format_exc()})
        raise
    finally:
        trial.close()

if __name__ == '__main__':
    main()
