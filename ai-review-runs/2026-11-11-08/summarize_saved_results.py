"""Post-evaluation descriptions from saved responses; no service imports/calls."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
ARMS=('body','metadata','improved')


def load(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write_new(path,value):
    with path.open('x',encoding='utf8') as f:f.write(value)
def escape(s):return str(s).replace('|','\\|').replace('\n',' ')


def main():
    outputs={}
    for dataset,run in (('dev','dev-03'),('holdout','holdout-01')):
        directory=ROOT/'reports'/run
        summary=load(directory/'summary.json')
        rows=[json.loads(line) for line in (directory/'paired-results.jsonl').read_text(encoding='utf8').splitlines()]
        responses={(r['arm'],r['request_id']):r['response'] for r in
                   [json.loads(line) for line in (directory/'responses.jsonl').read_text(encoding='utf8').splitlines()]}
        assert len(rows)==summary['tasks']
        assert all(r[a]['response']==responses[a,'query-'+r['task_id']] for r in rows for a in ARMS)
        lines=[f'# {dataset} — 세 검색 방식 전수 결과','',
               '저장된 원응답으로 작성했다. 검색을 다시 실행하거나 정답을 변경하지 않았다. 본문/기존/개선 숫자는 첫 허용 정답의 실제 순위다. 무정답은 별도 평가한다.','',
               '| ID | 유형 | 질의 | 정답 | 본문 순위 | 기존 순위 | 개선 순위 | 개선 1위 | 기존 대비 첫 결과 |',
               '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
        changes=[]
        for r in rows:
            first=r['improved']['response']['data']['results'] if r['improved']['execution_ok'] else []
            if r['answerability']=='answerable':
                direction={-1:'악화',0:'동일',1:'개선'}[int(r['improved']['hit1'])-int(r['metadata']['hit1'])]
            else:direction='무정답 오탐' if r['improved']['false_positive'] else '빈 결과' if r['improved']['correct_empty'] else '오류'
            values=[r['task_id'],r['kind'],r['query'],','.join(r['accepted_document_ids']) or '없음',
                    *[r[a]['rank'] if r[a]['rank'] is not None else '—' for a in ARMS],first[0]['doc_id'] if first else '없음',direction]
            lines.append('| '+' | '.join(escape(v) for v in values)+' |')
            if direction in ('개선','악화'):
                selected={*r['accepted_document_ids']}
                for arm in ARMS:
                    actual=r[arm]['response']['data']['results'] if r[arm]['execution_ok'] else []
                    if actual:selected.add(actual[0]['doc_id'])
                changes.append({'task_id':r['task_id'],'direction':direction,'query':r['query'],'kind':r['kind'],
                                'gold':r['accepted_document_ids'],'ranks':{a:r[a]['rank'] for a in ARMS},
                                'top1':{a:r[a]['response']['data']['results'][:1] for a in ARMS},
                                'improved_explanations':{d:r['improved']['candidate_explanations'][d] for d in sorted(selected)}})
        lines += ['', '## 모든 개선·악화 항목의 상태·시간 근거','',
                  '점수는 정답 확률이 아니다. 아래 판정은 검색 규칙의 출력이며 정답 판정과 다를 수 있다.','']
        for c in changes:
            lines += [f"### {c['task_id']} {c['direction']} — {c['query']}",'',
                      f"허용 정답: {', '.join(c['gold'])}. 순위: {c['ranks']['body']} → {c['ranks']['metadata']} → {c['ranks']['improved']}.",'',
                      '| 문서 | 점수 | 고유 일치 | 상태 판정 | 시간 판정 | 본문 근거 |','| --- | --- | --- | --- | --- | --- |']
            for d,e in c['improved_explanations'].items():
                snippets=[]
                for x in e['state']['evidence']+e['time']['evidence']:
                    value=x['clause'] if isinstance(x,dict) else x
                    if value not in snippets:snippets.append(value)
                lines.append('| '+' | '.join(escape(v) for v in [d,f"{e['score']:.6f}",e['lexical_unique_matches'],
                           e['state']['status'],e['time']['status'],' / '.join(snippets)])+' |')
            lines.append('')
        lines += ['## 원자료','',f'- [실제 원응답]({run}/responses.jsonl)',f'- [전체 순위와 후보 설명]({run}/paired-results.jsonl)',
                  f'- [전체·유형별·계정별 집계]({run}/summary.json)','']
        write_new(ROOT/f'reports/{dataset}-query-results.md','\n'.join(lines))
        outputs[dataset]={'run':run,'summary':summary,'first_result_changes':changes}
    write_new(ROOT/'reports/result-analysis.json',json.dumps(outputs,ensure_ascii=False,indent=2)+'\n')
    files=[p for run in ('dev-01','dev-02','dev-03','holdout-01','regression-01','regression-02','regression-03')
           for p in sorted((ROOT/'reports'/run).rglob('*')) if p.is_file()]
    manifest={'sealed_at_utc':datetime.now(timezone.utc).isoformat(),'files':[
        {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in files]}
    write_new(ROOT/'reports/raw-output-manifest.json',json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({'raw_files':len(files),'dev_queries':outputs['dev']['summary']['tasks'],
                      'holdout_queries':outputs['holdout']['summary']['tasks']}))


if __name__=='__main__':main()
