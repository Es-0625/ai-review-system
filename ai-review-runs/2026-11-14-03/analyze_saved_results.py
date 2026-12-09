"""Read-only reference coverage and scope diagnostics. Never imports service."""
from collections import Counter, defaultdict
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,re,unicodedata
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canon(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s).lower()).strip('.,!?。;:\"\' ')
def clean(s):return str(s).replace('|','\\|').replace('\n',' ')
def save(p,v):
    with p.open('x',encoding='utf8') as f:f.write(v)
def overlap(a,b):
    a,b=canon(a),canon(b)
    return min(len(a),len(b))>=10 and (a in b or b in a)
def analyze(dataset,run):
    folder=ROOT/'reports'/run
    rows=[json.loads(x) for x in (folder/'paired-results.jsonl').read_text(encoding='utf8').splitlines()]
    audit=read(folder/'evidence-audit.json');details={d['task_id']:d for d in audit['details']}
    catalog=read(ROOT/dataset/'annotations/evidence-catalog.json')
    focus={f['task_id']:f for f in read(ROOT/dataset/'annotations/task-focus.json')['rows']}
    refs=[];tasks=[];groups=defaultdict(list)
    for row in rows:
        detail=details[row['task_id']];used=detail.get('used_evidence',[])
        exps=row['improved'].get('candidate_explanations',{}) if row['improved']['execution_ok'] else {}
        for doc,exp in exps.items():
            for obs in exp.get('target_evidence',{}).get('observations',[]):
                if not isinstance(obs,dict) or not isinstance(obs.get('clause'),str):continue
                scope={k:v for k,v in (obs.get('claim_scope') or {}).items() if k!='expression'}
                key=(doc,canon(obs['clause']),exp.get('query_constraints',{}).get('state_kind'),json.dumps(scope,sort_keys=True))
                groups[key].append({'task_id':row['task_id'],'state':obs.get('observed_state',obs.get('state'))})
        if row.get('question_form','other')=='other':continue
        action='approval' if row['question_form'].startswith('approval') else 'completion'
        expected=focus[row['task_id']]['business_id']
        goldrefs=[r for r in catalog['entries'] if r['doc_id'] in row['accepted_document_ids'] and r['business_id']==expected and r['action']==action]
        linked=[]
        for ref in goldrefs:
            exp=exps.get(ref['doc_id'],{})
            useditems=[u for u in used if u['doc_id']==ref['doc_id'] and ref['evidence_id'] in u.get('matched_evidence_ids',[]) and u['status']=='correct_target']
            excluded=[e for e in exp.get('target_evidence',{}).get('excluded_evidence',[]) if overlap(e.get('clause',''),ref['quote'])]
            observed=[o for o in exp.get('target_evidence',{}).get('observations',[]) if overlap(o.get('clause',''),ref['quote'])]
            stage=('used_verified_business' if useditems else 'observed_but_unverified' if observed else 'excluded_at_binding' if excluded else 'not_observed_or_excluded')
            item={'task_id':row['task_id'],'doc_id':ref['doc_id'],'evidence_id':ref['evidence_id'],'reference':ref,'stage':stage,
                  'constraints':exp.get('query_constraints'),'observed':observed,'excluded':excluded,
                  'verified_used':useditems}
            refs.append(item);linked.append(item)
        tasks.append({'task_id':row['task_id'],'query':row['query'],'gold':row['accepted_document_ids'],
                      'requested_scope_expected':focus[row['task_id']].get('requested_scope'),
                      'requested_scope_actual':next(iter(exps.values()),{}).get('query_constraints',{}).get('requested_scope'),
                      'requested_scope_status':detail.get('requested_scope_status'),
                      'gold_reference_count':len(goldrefs),'gold_used_reference_count':sum(r['stage']=='used_verified_business' for r in linked),
                      'gold_all_references_unused':bool(linked) and all(r['stage']!='used_verified_business' for r in linked),
                      'gold_correct_evidence_used':detail.get('gold_correct_evidence_used'),
                      'gold_wrong_evidence_used':detail.get('gold_wrong_evidence_used')})
    repeated=[v for v in groups.values() if len({r['task_id'] for r in v})>1]
    summary={'reference_occurrences':len(refs),'reference_stages':dict(Counter(r['stage'] for r in refs)),
             'state_tasks_with_gold_references':sum(bool(r['gold_reference_count']) for r in tasks),
             'tasks_with_any_verified_gold_reference':sum(r['gold_used_reference_count']>0 for r in tasks),
             'tasks_with_all_gold_references_unused':sum(r['gold_all_references_unused'] for r in tasks),
             'tasks_with_all_gold_references_used':sum(r['gold_reference_count']>0 and r['gold_reference_count']==r['gold_used_reference_count'] for r in tasks)}
    out={'run':run,'source_sha256':{n:sha(folder/n) for n in ('summary.json','paired-results.jsonl','evidence-audit.json')},
         'counts':{k:v for k,v in audit.items() if k!='details'},'coverage':summary,'tasks':tasks,'references':refs,
         'repeated_fact_groups':len(repeated),'state_conflicts':[v for v in repeated if len({r['state'] for r in v})>1]}
    lines=[f'# {dataset} 근거 회수·범위 추출 — {run}','','저장 출력만 분석했으며 서비스·검색 재호출은 0이다. 업무가 확인된 인용 회수와 상태/범위/조건의 정확성은 별개다. 참조별 빈도는 같은 인용이 다른 질문에서 반복될 수 있다.','',
           '| 집계 | 값 |','| --- | --- |']
    for k,v in summary.items():lines.append(f'| {k} | {clean(v)} |')
    for k in ('focus_status_counts','used_evidence_counts','polarity_counts','requested_scope_status_counts','scope_counts','requirement_fit_counts','requirement_summary_counts'):
        lines.append(f'| {k} | {clean(audit[k])} |')
    lines+=['','## 질문별 범위와 정답 근거','','| 질문 | 기대 범위 | 출력 범위 | 범위 검사 | 정답 근거 회수/참조 |','| --- | --- | --- | --- | --- |']
    for t in tasks:lines.append('| '+' | '.join(clean(v) for v in [t['task_id'],t['requested_scope_expected'],t['requested_scope_actual'],t['requested_scope_status'],f"{t['gold_used_reference_count']}/{t['gold_reference_count']}"])+' |')
    lines+=['','## 정답 문서의 근거별 추출 위치','','원문 인용 중첩은 누락 위치를 설명하는 진단이며, 정답/조건 참조를 바꾸거나 추가하지 않는다.','',
            '| 질문/문서/근거 | 추출 위치 | 제외 사유 | 원문 |','| --- | --- | --- | --- |']
    for r in refs:lines.append('| '+' | '.join(clean(v) for v in [r['task_id']+'/'+r['doc_id']+'/'+r['evidence_id'],r['stage'],[e.get('scope',{}).get('reason',e.get('reason')) for e in r['excluded']],r['reference']['quote']])+' |')
    lines+=['','## 사용 근거의 별도 정확성','','| 질문/문서 | 업무 | 인용 상태 | 범위 | 조건 | 인용 |','| --- | --- | --- | --- | --- | --- |']
    for d in audit['details']:
        for u in d.get('used_evidence',[]):lines.append('| '+' | '.join(clean(v) for v in [d['task_id']+'/'+u['doc_id'],u['status'],u['polarity']['status'],u['claim_scope_check']['status'],u['requirement_check']['status'],u['clause']])+' |')
    lines+=['',f"실제 반복 인용 그룹 {len(repeated)}개, 상태 충돌 {len(out['state_conflicts'])}개. 반복 그룹이 없으면 일관성을 입증한 것으로 해석하지 않는다.",'',f'- [원검사]({run}/evidence-audit.json)',f'- [후보 설명]({run}/paired-results.jsonl)','']
    save(ROOT/f'reports/{dataset}-scope-results.md','\n'.join(lines))
    return out
def main():
    seal=read(ROOT/'code-manifest.json');dev=Path(seal['development_run']).name
    out={'created_at_utc':datetime.now(timezone.utc).isoformat(),'service_calls':0,'datasets':{d:analyze(d,r) for d,r in [('dev',dev),('holdout','holdout-01')]}}
    old=read(ROOT.parent/'2026-11-14-02/reports/holdout-01/summary.json')
    new=read(ROOT/'reports'/dev/'summary.json')
    out['development_before_after']={side:{'arms':s['arms'],'evidence':s['evidence_diagnostics'],'semantic':{k:v for k,v in s['semantic_diagnostics'].items() if k!='details'}} for side,s in [('before',old),('after',new)]}
    save(ROOT/'reports/saved-result-diagnostics.json',json.dumps(out,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({d:v['coverage'] for d,v in out['datasets'].items()},ensure_ascii=False))
if __name__=='__main__':main()
