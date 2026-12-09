"""Read-only preservation, numeric and document audit; never calls a model."""
from pathlib import Path
from collections import Counter,defaultdict
from urllib.parse import unquote
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[1];WS=ROOT.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(rel):return json.loads((ROOT/rel).read_text(encoding='utf-8'))
def main():
    output=ROOT/'records/final-verification.json'
    if output.exists():raise FileExistsError('Refusing to overwrite the final audit')
    errors=[];baseline=read('records/originals-before.json');originals=baseline['files']
    original_errors=[e['path'] for e in originals if not (WS/e['path']).is_file() or sha(WS/e['path'])!=e['sha256']]
    errors.extend('Original changed/missing: '+p for p in original_errors)
    protected=baseline['protected_roots']
    known={e['path'] for e in originals}
    added=[p.relative_to(WS).as_posix() for folder in protected for p in (WS/folder).rglob('*') if p.is_file() and not p.is_relative_to(ROOT) and p.relative_to(WS).as_posix() not in known]
    errors.extend('Added in protected folder: '+p for p in added)
    seal=json.loads((ROOT/'records/seal-attempt-01/stdout.txt').read_text(encoding='utf-8').strip())
    if sha(ROOT/'records/execution-freeze.json')!=seal['freeze_sha256']:errors.append('Freeze manifest changed')
    frozen=read('records/execution-freeze.json')['files']
    errors.extend('Frozen file changed: '+e['path'] for e in frozen if sha(ROOT/e['path'])!=e['sha256'])
    environment=read('records/environment-before-live.json')
    errors.extend('Environment changed: '+e['path'] for e in environment['files'] if sha(Path(e['path']))!=e['sha256'])
    plan=read('data/replay-plan.json');metric=read('analysis/metrics.json');semantic=read('analysis/semantic-metrics.json')
    original_plan=json.loads((WS/'ai-review-implementations/2026-11-29-n02-f01-v05/data/replay-plan.json').read_text(encoding='utf-8'))
    if {k:v for k,v in plan.items() if k!='execution_authorization'}!={k:v for k,v in original_plan.items() if k!='execution_authorization'}:errors.append('Evaluation plan changed beyond authorization')
    rows=[];groups=defaultdict(list);turn_count=0;response_ids=[];threads=[]
    fixed_prompt=re.search(r'```text\r?\n([\s\S]*?)\r?\n```',(ROOT/'candidate/basis/f01-contract-v03/prompts.md').read_text(encoding='utf-8')).group(1)
    for slot in plan['schedule']:
        rid=slot['replay_id'];folder=ROOT/'execution'/rid
        result=read(f'execution/{rid}/result.json');value=read(f'execution/{rid}/output.raw.json');transport=read(f'execution/{rid}/transport/transport.json')
        if sha(folder/'input.raw.json')!=slot['input_sha256'] or sha(folder/'output.raw.json')!=result['output_sha256']:errors.append('Raw hash mismatch: '+rid)
        messages=[json.loads(line) for line in (folder/'transport/stdin.raw.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
        turns=[msg for msg in messages if msg.get('method')=='turn/start'];turn_count+=len(turns)
        if len(turns)!=1 or turns[0]['params']['input'][0]['text']!=(folder/'input.raw.json').read_text(encoding='utf-8'):errors.append('Turn/input mismatch: '+rid)
        params=read(f'execution/{rid}/transport/thread-params.json')
        if params['baseInstructions']!=fixed_prompt or not params['ephemeral'] or params['dynamicTools']:errors.append('Fixed prompt/isolation mismatch: '+rid)
        if transport['status']!='completed' or transport['spawn_count']!=1 or transport['automatic_retries']!=0 or transport['tool_events']:errors.append('Transport invariant failed: '+rid)
        threads.append(transport['thread_id']);response_ids.extend(transport['completed_response_ids'])
        completion={item['id']:item['result'] for item in value['completion']}
        primary=(value['scope']['status'],*(completion[f'F01-C{i:02d}'] for i in range(1,5)),value['decision']['status'],value['next_action']['type'],all(v=='met' for v in completion.values()))
        groups[slot['case_id']].append({'repetition':slot['repetition'],'primary':primary,'full':(value['scope']['status'],*(completion[f'F01-C{i:02d}'] for i in range(1,7)),value['decision']['status'],value['next_action']['type'],all(v=='met' for v in completion.values())),'c03':completion['F01-C03'],'expected':result['expectation_status'],'input_sha256':slot['input_sha256']})
        rows.append(result)
    primary_consistent=sum(len(items)==3 and len({x['input_sha256'] for x in items})==1 and len({x['primary'] for x in items})==1 for items in groups.values())
    full_consistent=sum(len(items)==3 and len({x['input_sha256'] for x in items})==1 and len({x['full'] for x in items})==1 for items in groups.values())
    if full_consistent!=metric['full_state_variation']['consistent_cases']:errors.append('Full vector consistency differs')
    accurate=sum(row['expectation_status']=='passed' for row in rows)
    automatic=sum(row['automatic_status']=='passed' for row in rows)
    correct_cases=sum(len(items)==3 and all(x['expected']=='passed' for x in items) and len({x['primary'] for x in items})==1 for items in groups.values())
    if (len(rows),automatic,accurate,primary_consistent,correct_cases)!=(metric['observed_outputs'],metric['automatic_verified']['passed'],metric['fixed_field_accuracy']['matched'],metric['primary_consistency']['consistent_cases'],metric['primary_consistency']['development_unit_consistent_cases']):errors.append('Independent numerical recomputation disagrees')
    if turn_count!=36 or len(set(threads))!=36 or len(response_ids)!=36 or len(set(response_ids))!=36:errors.append('Turn/thread/response count mismatch')
    recheck=read('records/output-validation-recheck.json')
    if recheck['status']!='passed' or len(recheck['rows'])!=36:errors.append('Raw output recheck not complete')
    assignment=read('analysis/review-assignment.json');reviews=[]
    for reviewer,ids in assignment['assignments'].items():
        for rid in ids:reviews.append(read(f'analysis/reviews/{reviewer}/{rid}.json'))
    labels=Counter(row['ai_result'] for unit in reviews for row in unit['rows'])
    units=Counter(unit['ai_result'] for unit in reviews)
    if len(reviews)!=54 or sum(labels.values())!=432 or dict(labels)!=semantic['row_label_counts'] or dict(units)!=semantic['review_label_counts'] or semantic['validation_status']!='passed':errors.append('Semantic record aggregation mismatch')
    if any(unit['user_final_status']!='not_run' for unit in reviews):errors.append('Unrequested user approval recorded')
    cross=0
    for case in assignment['cross_cases']:
        for rep in [1,2,3]:
            rid=f'DEV-{case}-R{rep}-T001'
            labels_here=[next(row['ai_result'] for row in unit['rows'] if row['criterion_id']=='M05') for unit in reviews if unit['replay_id']==rid]
            cross+=len(labels_here)==3 and len(set(labels_here))==1
    if cross!=semantic['cross_M05_agreement']:errors.append('Cross review count mismatch')
    table_count=0
    for line in (ROOT/'docs/results-and-next.md').read_text(encoding='utf-8').splitlines():
        if not re.match(r'\| D\d{2}:',line):continue
        cells=[p.strip() for p in line.split('|')[1:-1]];case='C03-'+cells[0].split(':')[0]
        items=sorted(groups[case],key=lambda item:item['repetition']);checkpoint=read(f'data/private/{case}.json')['checkpoint']
        if cells[1]!=checkpoint['completion_results']['F01-C03'] or cells[2:5]!=[item['c03'] for item in items] or cells[5]!=f'{sum(item["expected"]=="passed" for item in items)}/3':errors.append('MD C03 table differs: '+case)
        table_count+=1
    if table_count!=12:errors.append('C03 table needs 12 cases')
    docs=[ROOT/'README.md',*sorted(p for p in (ROOT/'docs').rglob('*.md') if p.name!='source-evaluation-criteria.md'),*sorted((ROOT/'analysis/reviews').glob('*/summary.md'))]
    links=0;missing=[];finalizing={output.resolve(),(ROOT/'records/final-artifact-manifest.json').resolve()}
    for doc in docs:
        content=re.sub(r'```.*?```','',doc.read_text(encoding='utf-8'),flags=re.S)
        for match in re.finditer(r'\[[^\]]*\]\(([^)\n]+)\)',content):
            target=match.group(1).strip('<>')
            if re.match(r'^[a-z]+://|^#|^mailto:',target):continue
            target=unquote(target.split('#')[0]);links+=1;resolved=(doc.parent/target).resolve()
            if not resolved.exists() and resolved not in finalizing:missing.append({'file':doc.relative_to(ROOT).as_posix(),'target':target})
    errors.extend('Broken MD link: '+str(item) for item in missing)
    result={'date':'2026-11-29','timezone':'Asia/Seoul','kind':'final_local_evaluation_artifact_audit','status':'failed' if errors else 'passed','original_files_checked':len(originals),'original_changed_or_missing':original_errors,'added_in_protected_folders':added,'frozen_files_checked':len(frozen),'environment_files_checked':len(environment['files']),'outputs':len(rows),'automatic_passed':automatic,'expectation_passed':accurate,'expectation_status_counts':dict(Counter(row['expectation_status'] for row in rows)),'primary_consistent_cases':primary_consistent,'full_vector_consistent_cases':full_consistent,'consistent_and_correct_cases':correct_cases,'turn_start_requests':turn_count,'unique_threads':len(set(threads)),'unique_completed_response_ids':len(set(response_ids)),'review_units':len(reviews),'meaning_rows':sum(labels.values()),'review_labels':dict(units),'meaning_labels':dict(labels),'cross_M05_agreement':cross,'user_final_status':'not_run','C03_MD_rows_checked':table_count,'excluded_historical_source_copy':'docs/source-evaluation-criteria.md','documents_checked':len(docs),'local_links_checked':links,'missing_links_excluding_finalization_files':missing,'finalization_files':['records/final-verification.json','records/final-artifact-manifest.json'],'actual_model_calls_by_this_audit':0,'errors':errors}
    with output.open('x',encoding='utf-8',newline='\n') as handle:handle.write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False))
    return int(bool(errors))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');raise SystemExit(main())
