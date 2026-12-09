"""Analyze stored comparisons, without service calls or score recomputation."""
from pathlib import Path
from collections import Counter
import hashlib,json
ROOT=Path(__file__).resolve().parent
ARMS=('body','metadata','improved')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def lines(p):return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):
    with p.open('x',encoding='utf8') as f:f.write(v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def clean(x):return str(x).replace('|','\\|').replace('\n',' ')
def main():
    old=ROOT.parent/'2026-11-12-01/reports/holdout-01/paired-results.jsonl'
    prior={r['task_id']:r for r in lines(old)}
    seal=read(ROOT/'code-manifest.json');devrun=Path(seal['development_run']).name
    output={'service_calls':0,'datasets':{}}
    for dataset,run in [('dev',devrun),('holdout','holdout-01')]:
        folder=ROOT/'reports'/run;rows=lines(folder/'paired-results.jsonl');tasks={r['task_id']:r for r in rows}
        s=read(folder/'summary.json');e=read(folder/'evidence-audit.json')
        ds=[d for d in e['details'] if d['status']=='applicable']
        semantic=s['semantic_diagnostics']
        data={'source_sha256':{n:sha(folder/n) for n in ('summary.json','paired-results.jsonl','evidence-audit.json')},
            'state_status_counts':dict(Counter(v['state']['status'] for r in rows for v in r['improved']['candidate_explanations'].values())),
            'form_by_kind':{k:{'total':sum(r['kind']==k and r['question_form']!='other' for r in rows),
                'correct':sum(tasks[d['task_id']]['kind']==k and d['form_correct'] for d in semantic['details'])} for k in sorted({r['kind'] for r in rows})},
            'focus_mismatches':[d for d in ds if d['focus_target_status']!='matched'],
            'evidence_rows':[{'task_id':d['task_id'],'query':tasks[d['task_id']]['query'],**v} for d in ds for v in d['used_evidence']],
            'by_basis':{basis:{'tasks':sum(d['basis']==basis for d in ds),
                'focus':dict(Counter(d['focus_target_status'] for d in ds if d['basis']==basis)),
                'gold_reference':sum(d['basis']==basis and d['gold_reference_evidence_available'] for d in ds),
                'gold_used':sum(d['basis']==basis and d['gold_correct_evidence_used'] for d in ds),
                'gold_polarity_matched':sum(d['basis']==basis and d['gold_polarity_matched'] for d in ds),
                'gold_polarity_mismatched':sum(d['basis']==basis and d['gold_polarity_mismatched'] for d in ds)} for basis in sorted({d['basis'] for d in ds})}}
        opposite={'approved':'not_approved','not_approved':'approved','done':'not_done','not_done':'done'}
        def mismatch_kind(v):
            p=v['polarity'];declared=p['declared_states'];refs=p['reference_states']
            if p['status']!='mismatched':return p['status']
            if any(opposite.get(ref) in declared for ref in refs):return 'opposite_definite_state'
            if declared==['uncertain']:return 'uncertain_against_reference'
            if 'uncertain' in declared:return 'mixed_definite_and_uncertain'
            return 'other_state_difference'
        data['polarity_mismatch_breakdown']=dict(Counter(mismatch_kind(v) for v in data['evidence_rows'] if v['polarity']['status']=='mismatched'))
        if dataset=='dev':
            from evidence_validation import audit_evidence
            catalog=read(ROOT/'dev/annotations/evidence-catalog.json')
            focus={r['task_id']:r for r in read(ROOT/'dev/annotations/task-focus.json')['rows']}
            docs={d['doc_id']:d['expected_text'] for d in read(ROOT/'dev/bundle/assets/documents.json')}
            data['previous_output_with_new_annotations']=[audit_evidence(r,r['improved']['candidate_explanations'],catalog,docs,focus[r['task_id']]) for r in prior.values()]
            data['historical_source_sha256']=sha(old)
            data['known_cases']={tid:{'query':tasks[tid]['query'],
                'old_rank':prior[tid]['improved']['rank'],'new_rank':tasks[tid]['improved']['rank'],
                'old_constraints':next(iter(prior[tid]['improved']['candidate_explanations'].values()))['query_constraints'],
                'new_constraints':next(iter(tasks[tid]['improved']['candidate_explanations'].values()))['query_constraints'],
                'new_audit':next((d for d in ds if d['task_id']==tid),None)}
                for tid in ('X001','X003','X004','X019','X040','X043','X051','X062','X063','X068')}
        output['datasets'][dataset]=data
        md=[f'# {dataset} 저장 결과의 질문·근거·상태 방향 진단','',
            '서비스 호출·점수 재계산 0회. 업무 대상과 상태 방향은 각각의 주석 대조이며 사건 시점·수량·완전한 의미 이해를 보증하지 않는다.','',
            f"질문 성격 {semantic['form_correct']}/{semantic['form_total']}; 초점 {e['focus_status_counts']}.",
            f"인용의 업무 판정 {e['used_evidence_counts']}; 선언 상태 대조 {e['polarity_counts']}.",
            f"상태 불일치의 세부 원인 {data['polarity_mismatch_breakdown']}. 반대 상태 확정과 불확실 관찰을 구분한다.",
            f"정답 참조 {e['gold_reference_evidence_tasks']}질의, 같은 업무 근거 {e['gold_correct_evidence_tasks']}, 근거 미사용 {e['gold_no_evidence_tasks']}, 상태 일치 있음 {e['gold_polarity_matched_tasks']}, 상태 불일치 있음 {e['gold_polarity_mismatched_tasks']}.",'',
            '## 모든 사용 근거','','| 질문 | 문서 | 정답 문서 | 업무 판정 | 선언 상태 | 참조 상태 | 상태 판정 | 인용 |','| --- | --- | --- | --- | --- | --- | --- | --- |']
        for v in data['evidence_rows']:
            md.append('| '+' | '.join(clean(x) for x in (v['task_id'],v['doc_id'],v['is_gold_document'],v['status'],v['declared_states'],v['polarity']['reference_states'],v['polarity']['status'],v['clause']))+' |')
        md+=['','## 초점 미일치·미해결','','| 질문 | 판정 | 추출 대상 | 질의 |','| --- | --- | --- | --- |']
        for d in data['focus_mismatches']:
            md.append('| '+' | '.join(clean(v) for v in (d['task_id'],d['focus_target_status'],d['focus_target_details'],tasks[d['task_id']]['query']))+' |')
        md+=['','## 원자료','',f'- [집계]({run}/summary.json)',f'- [전수 근거 검사]({run}/evidence-audit.json)',f'- [후보 설명]({run}/paired-results.jsonl)','']
        write(ROOT/f'reports/{dataset}-failure-analysis.md','\n'.join(md))
    write(ROOT/'reports/saved-result-diagnostics.json',output)
    print({'datasets':list(output['datasets']),'service_calls':0})
if __name__=='__main__':main()
