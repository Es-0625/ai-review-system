"""Describe existing output only. No Service construction or search calls."""
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parent
ARMS = ('body', 'metadata', 'improved')

def read(p): return json.loads(p.read_text(encoding='utf8'))
def lines(p): return [json.loads(x) for x in p.read_text(encoding='utf8').splitlines()]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, value):
    with p.open('x', encoding='utf8') as f:
        f.write(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2)+'\n')
def clean(v): return str(v).replace('|', '\\|').replace('\n', ' ')

def main():
    output = {'created_at_utc': datetime.now(timezone.utc).isoformat(), 'service_calls': 0, 'datasets': {}}
    old_rows = {r['task_id']: r for r in lines(ROOT.parent/'2026-11-11-09/reports/holdout-01/paired-results.jsonl')}
    for dataset, run in [('dev', 'dev-01'), ('holdout', 'holdout-01')]:
        folder = ROOT/'reports'/run
        rows = lines(folder/'paired-results.jsonl')
        summary, evidence = read(folder/'summary.json'), read(folder/'evidence-audit.json')
        applicable = [d for d in evidence['details'] if d['status']=='applicable']
        semantic = summary['semantic_diagnostics']
        rowmap = {r['task_id']: r for r in rows}
        pair = summary['pairs']['metadata_to_improved']
        rank_changes = []
        for tid in pair['gained_ids']+pair['lost_ids']:
            r = rowmap[tid]
            results = r['improved']['response']['data']['results']
            rank_changes.append({'task_id': tid, 'query': r['query'], 'gold': r['accepted_document_ids'],
                'ranks': {a: r[a]['rank'] for a in ARMS}, 'first_improved': results[0] if results else None,
                'query_constraints': next(iter(r['improved']['candidate_explanations'].values()))['query_constraints']})
        data = {'source_sha256': {n: sha(folder/n) for n in ('paired-results.jsonl', 'summary.json', 'evidence-audit.json')},
            'state_status_counts': dict(Counter(e['state']['status'] for r in rows for e in r['improved']['candidate_explanations'].values())),
            'form_by_kind': {kind: {'total': sum(r['kind']==kind and r['question_form']!='other' for r in rows),
                'correct': sum(rowmap[d['task_id']]['kind']==kind and d['form_correct'] for d in semantic['details'])}
                for kind in sorted({r['kind'] for r in rows})},
            'form_by_form': semantic['by_form'],
            'focus_mismatches': [{'task_id': d['task_id'], 'query': rowmap[d['task_id']]['query'],
                 'status': d['focus_target_status'], 'details': d['focus_target_details'],
                 'constraints': next(iter(rowmap[d['task_id']]['improved']['candidate_explanations'].values()))['query_constraints']}
                for d in applicable if d['focus_target_status']!='matched'],
            'evidence_rows': [{'task_id': d['task_id'], 'query': rowmap[d['task_id']]['query'], **e}
                for d in applicable for e in d['used_evidence']],
            'gold_with_reference_but_no_correct_used_ids': [d['task_id'] for d in applicable
                if d['gold_reference_evidence_available'] and not d['gold_correct_evidence_used']],
            'rank_changes': rank_changes}
        if dataset=='dev':
            from evidence_validation import audit_evidence
            catalog=read(ROOT/'dev/annotations/evidence-catalog.json')
            focus={r['task_id']:r for r in read(ROOT/'dev/annotations/task-focus.json')['rows']}
            documents={d['doc_id']:d['expected_text'] for d in read(ROOT/'dev/bundle/assets/documents.json')}
            tid='V063'; old=old_rows[tid]; new=rowmap[tid]
            data['historical_V063']={
                'old_input_sha256':sha(ROOT.parent/'2026-11-11-09/reports/holdout-01/paired-results.jsonl'),
                'query':new['query'], 'gold':new['accepted_document_ids'],
                'old':{'rank':old['improved']['rank'], 'constraints':next(iter(old['improved']['candidate_explanations'].values()))['query_constraints'],
                    'audit_with_new_development_annotations':audit_evidence(old,old['improved']['candidate_explanations'],catalog,documents,focus[tid])},
                'new':{'rank':new['improved']['rank'], 'constraints':next(iter(new['improved']['candidate_explanations'].values()))['query_constraints'],
                    'audit':next(d for d in applicable if d['task_id']==tid)}}
            data['old_improved_to_new_improved']={
                'gained_hit1':[r['task_id'] for r in rows if r['answerability']=='answerable' and r['improved']['hit1'] and not old_rows[r['task_id']]['improved']['hit1']],
                'lost_hit1':[r['task_id'] for r in rows if r['answerability']=='answerable' and not r['improved']['hit1'] and old_rows[r['task_id']]['improved']['hit1']]}
        output['datasets'][dataset]=data
        md=[f'# {dataset} 저장 응답의 초점·근거·순위 진단', '',
            '서비스 재호출 0회. 자동 근거 판정은 원문 인용과 업무 식별자의 일치만 확인하며 동작·극성·시점의 의미를 보증하지 않는다. 모든 후보 설명을 검사하며 공개 검색 응답에 답변 생성 기능을 추가한 것은 아니다.', '',
            f"상태 출력: {data['state_status_counts']}. 질문 성격 일치: {semantic['form_correct']}/{semantic['form_total']}.",
            f"초점 진단: {evidence['focus_status_counts']}. 근거 판정: {evidence['used_evidence_counts']}.",
            f"정답 참조 근거가 있는 질문 {evidence['gold_reference_evidence_tasks']}개, 올바른 업무 근거 사용 {evidence['gold_correct_evidence_tasks']}개. 정답 근거 미사용 {evidence['gold_no_evidence_tasks']}개, 정답 없음 {evidence['gold_absent_tasks']}개, 설명 누락 {evidence['gold_explanation_unavailable_tasks']}개.", '',
            '## 실제 사용 근거', '', '| 질문 | 문서 | 정답 문서 | 대상 판정 | 인용 |', '| --- | --- | --- | --- | --- |']
        md += ['| '+' | '.join(clean(e[k]) for k in ('task_id','doc_id','is_gold_document','status','clause'))+' |' for e in data['evidence_rows']]
        md += ['', '## 실제 질문 대상의 미일치·미해결', '', '| 질문 | 판정 | 추출 대상 | 원질문 |', '| --- | --- | --- | --- |']
        md += ['| '+' | '.join(clean(v) for v in (r['task_id'],r['status'],r['constraints']['target_terms'],r['query']))+' |' for r in data['focus_mismatches']]
        md += ['', '## 기존 메타데이터 대비 1위 정답 변화', '', '| 질문 | 본문 순위 | 기존 순위 | 개선 순위 | 개선 첫 문서 | 질의 |', '| --- | ---: | ---: | ---: | --- | --- |']
        md += ['| '+' | '.join(clean(v) for v in (r['task_id'],*[r['ranks'][a] or '—' for a in ARMS],r['first_improved']['doc_id'] if r['first_improved'] else '—',r['query']))+' |' for r in rank_changes]
        md += ['', '## 원자료', '', f'- [집계]({run}/summary.json)', f'- [전수 근거 진단]({run}/evidence-audit.json)', f'- [모든 후보 설명]({run}/paired-results.jsonl)', '']
        write(ROOT/f'reports/{dataset}-failure-analysis.md','\n'.join(md))
    write(ROOT/'reports/saved-result-diagnostics.json',output)
    print({'datasets':list(output['datasets']),'service_calls':0})

if __name__=='__main__': main()
