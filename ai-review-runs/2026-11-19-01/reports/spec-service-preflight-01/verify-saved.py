"""Check saved development claims without executing any development search."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parents[1]
STAGE = ROOT/'reports/implementation-15'
PARENT = ROOT.parent/'2026-11-18-09'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    held = read(STAGE/'held-files.json')
    checks = []
    for row in held:
        path = ROOT/row['path']
        checks.append({**row, 'current_sha256':digest(path),
                       'actual_snapshot_sha256':digest(STAGE/'source'/row['path']),
                       'matches':row['sha256']==digest(path)==digest(STAGE/'source'/row['path'])})
    comparisons = []
    for dataset, prior in [('current-dev','development-08'),('promoted-dev','promoted-08')]:
        current_path = STAGE/(dataset+'.json')
        previous_path = PARENT/'reports'/prior/'paired-results.jsonl'
        current_rows = read(current_path)
        old_rows = [json.loads(line) for line in previous_path.read_text(encoding='utf8').splitlines() if line.strip()]
        current = {r['id']:r for r in current_rows}
        previous = {r['task_id']:r for r in old_rows}
        assert len(current_rows)==len(old_rows)==len(current)==len(previous)==72
        assert set(current)==set(previous)
        changed = [key for key in current if current[key]['data'] != previous[key]['improved']['response']['data']]
        comparisons.append({'dataset':dataset,'current_path':current_path.relative_to(ROOT).as_posix(),
                            'current_sha256':digest(current_path),'previous_path':str(previous_path),
                            'previous_sha256':digest(previous_path),'tasks':len(current),
                            'matched_data':len(current)-len(changed),'changed_ids':changed,
                            'scope':'Whole response.data equality by task ID; not just rank or doc IDs.'})
    expanded = read(STAGE/'expanded-dev.json')
    by_id = {r['id']:r for r in expanded}
    tasks = {r['task_id']:r for r in read(ROOT/'expanded-dev/bundle/tasks.json')}
    docs = {r['doc_id']:r for r in read(ROOT/'expanded-dev/bundle/assets/documents.json')}
    checked = []
    reasons = {
        'BB025':'BA005 explicitly reports completion of the north-gate row, four of eight stands, on September 8. Output retains part/4/8/unit/label and uses the performed date, not September 9 record date.',
        'BB041':'BA004 states a renewed grant on that day after the immediately preceding September 6 inspection. Output event_date is September 6 and date_context points to the inspection, not September 7 memo header. Citation is relevant; disposition is still the legacy broad granted value.',
        'BB063':'BA026 states the first October 2 grant of the requested replacement and distinguishes rejected lighting. Public output selects BA026, not the later reauthorization document. This is a saved-example review, not an exhaustive guarantee of all first/renewed language.'}
    for tid in reasons:
        row=by_id[tid]
        items=row['data']['results']
        checked.append({'task_id':tid,'query':tasks[tid]['query'],'gold':tasks[tid]['accepted_document_ids'],
                        'public':items,'sources':{x['doc_id']:docs[x['doc_id']]['expected_text'] for x in items},
                        'independent_semantic_observation':reasons[tid],
                        'public_doc_matches_gold':all(x['doc_id'] in tasks[tid]['accepted_document_ids'] for x in items)})
    trace=read(STAGE/'expanded-44-trace.json')
    original=read(PARENT/'reports/holdout-failure-analysis-01.json')
    original_ids={r['task_id'] for r in original['cases']}
    trace_ids={r['id'] for r in trace}
    trace_check={'original_missing_task_count':len(original_ids),'trace_task_count':len(trace_ids),
                 'same_task_ids':original_ids==trace_ids,
                 'all_saved_rank_one':all(by_id[tid]['rank']==1 for tid in trace_ids),
                 'scope':'Saved trace identity/rank check only; not exhaustive semantic approval of 44 tasks.'}
    report={'created_utc':datetime.now(timezone.utc).isoformat(),'reviewer':'closure_spec_19',
            'held_source_hashes':checks,'saved_data_parity':comparisons,
            'selected_expanded_semantics':checked,'expanded_44_trace_identity':trace_check,
            'fresh_semantic_contents_read':False,'development_searches_executed':0,
            'formal_three_development_approval':False}
    assert all(r['matches'] for r in checks)
    with (REPORT/'saved-evidence.json').open('x',encoding='utf8') as dest:
        json.dump(report,dest,ensure_ascii=False,indent=2)
    print(json.dumps({'held_sources':len(checks),'matched_saved_data':sum(x['matched_data'] for x in comparisons),
                      'total_saved_tasks':sum(x['tasks'] for x in comparisons), 'trace':trace_check},ensure_ascii=False))


if __name__=='__main__':
    main()
