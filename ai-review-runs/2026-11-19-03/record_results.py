"""Describe saved trial responses without making another search call."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
ARMS=('body','metadata','improved')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,value):
    with p.open('x',encoding='utf8') as f:f.write(value)
def clean(value):return str(value).replace('|','\\|').replace('\n',' ')
def main():
    seal=read(ROOT/'code-manifest.json');dev_run=Path(seal['development_run']).name
    aggregate={}
    for dataset,run in [('dev',dev_run),('holdout','holdout-01')]:
        folder=ROOT/'reports'/run;s=read(folder/'summary.json')
        rows=[json.loads(l) for l in (folder/'paired-results.jsonl').read_text(encoding='utf8').splitlines()]
        raw={(r['arm'],r['request_id']):r['response'] for r in [json.loads(l) for l in (folder/'responses.jsonl').read_text(encoding='utf8').splitlines()]}
        assert all(r[a]['response']==raw[a,'query-'+r['task_id']] for r in rows for a in ARMS)
        out=[f'# {dataset} 전수 결과 — {run}','','저장된 원응답의 첫 허용 정답 순위. 검색 재실행·정답 수정 없음. 무정답은 별도 판정한다.','',
             '| ID | 유형 | 질의 | 정답 | 본문 | 기존 | 개선 | 첫 결과 변화 |','| --- | --- | --- | --- | ---: | ---: | ---: | --- |']
        changes=[]
        for r in rows:
            delta=(int(r['improved']['hit1'])-int(r['metadata']['hit1'])) if r['answerability']=='answerable' else 0
            change={-1:'악화',0:'동일',1:'개선'}[delta] if r['answerability']=='answerable' else '무정답 오탐' if r['improved']['false_positive'] else '무정답 빈 결과'
            out.append('| '+' | '.join(clean(v) for v in [r['task_id'],r['kind'],r['query'],','.join(r['accepted_document_ids']) or '없음',*[r[a]['rank'] or '—' for a in ARMS],change])+' |')
            if delta or (dataset=='dev' and r['task_id'] in ('AV013','AV049')):
                selected=set(r['accepted_document_ids'])
                for a in ARMS:
                    values=r[a]['response']['data']['results'] if r[a]['execution_ok'] else []
                    if values:selected.add(values[0]['doc_id'])
                changes.append({'task_id':r['task_id'],'query':r['query'],'change':change,'gold':r['accepted_document_ids'],
                                'ranks':{a:r[a]['rank'] for a in ARMS},
                                'explanations':{d:r['improved']['candidate_explanations'][d] for d in sorted(selected)
                                                if d in r['improved'].get('candidate_explanations',{})}})
        out+=['','## 변화 항목과 개발 회귀의 근거','','아래 상태·대상 판단은 규칙의 출력이다. 정답 확률이나 의미 정확성 보증이 아니다.','']
        for c in changes:
            out += [f"### {c['task_id']} {c['change']} — {c['query']}",'',f"정답 {c['gold']}; 순위 {c['ranks']}.",'','```json',json.dumps(c['explanations'],ensure_ascii=False,indent=2),'```','']
        if 'semantic_diagnostics' in s:
            out+=['## 독립 라벨에 대한 제한된 의미 진단','','질문 성격·상태 방향과 지정한 non-gold 문서의 supported 여부만 검사한다. 여기에는 같은 업무의 다른 상태·범위 문서도 포함될 수 있다. unknown만 출력해 통과해도 일반적인 이해 능력을 입증하지 않는다.','',
                  '| ID | 기대 질문 성격 | 기대 상태 | 성격·방향 일치 | 지정한 non-gold 문서의 supported |','| --- | --- | --- | --- | --- |']
            for d in s['semantic_diagnostics']['details']:
                out.append('| '+' | '.join(clean(v) for v in [d['task_id'],d['expected_mode'],d['expected_state'],d['form_correct'],[x['doc_id'] for x in d['wrong_target_checks'] if x['status']=='supported']])+' |')
        out+=['','## 원자료','',f'- [원응답]({run}/responses.jsonl)',f'- [모든 후보의 설명]({run}/paired-results.jsonl)',f'- [집계]({run}/summary.json)','']
        write(ROOT/f'reports/{dataset}-query-results.md','\n'.join(out))
        aggregate[dataset]={'run':run,'summary':s,'first_result_changes':changes}
    write(ROOT/'reports/result-analysis.json',json.dumps(aggregate,ensure_ascii=False,indent=2)+'\n')
    folders=[p for p in (ROOT/'reports').iterdir() if p.is_dir() and p.name.startswith(('dev-','holdout-','regression-'))]
    regression=ROOT/seal['regression_run']
    if regression not in folders:folders.append(regression)
    files=sorted(p for directory in folders for p in directory.rglob('*') if p.is_file())
    write(ROOT/'reports/raw-output-manifest.json',json.dumps({'sealed_at_utc':datetime.now(timezone.utc).isoformat(),
          'files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in files]},indent=2)+'\n')
    print({'dev_run':dev_run,'raw_files':len(files),'search_calls':0})
if __name__=='__main__':main()
