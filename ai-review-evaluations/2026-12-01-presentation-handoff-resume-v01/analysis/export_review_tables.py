"""Render already-authored comparison records; never assigns semantic judgments."""
from pathlib import Path
import json, hashlib, collections
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def link(label,p): return f'[{label}](<{Path(p).as_posix()}>)'
def cell(v): return str(v).replace('|','\\|').replace('\n','<br>')
def save(name,text):
    with (ROOT/name).open('x',encoding='utf-8') as f:f.write(text+'\n')
d=read(ROOT/'analysis/combined-results-v02.json')
rows=['# F01 원출력 판단·실제 처리 대조표','',
'2026-12-01 · Asia/Seoul. 출력 39/66, 제어 관측 0/12. 원출력을 다시 호출하거나 수정하지 않았다.',
'표의 원출력 판단이 같아도 형식 실패로 채택이 차단될 수 있다. AI 상태는 집계의 기본값 대신 실제 결합된 검토 기록을 읽었다. 사용자 최종 확인은 전부 미실시다.','',
'| 사례·회차·지점 | 출처 | 범위 | C01–C06 | 원출력 결정 | 자동 검사 | 실제 AI 대조 | 실제 상태 / 채택 | 원자료 |',
'|---|---|---|---|---|---|---|---|---|']
states=[]
for p in d['points']:
    if p['kind']!='model_checkpoint' or not p.get('observed'):continue
    r=read(p['result_ref']);o=read(p['output_ref']);rep=r.get('modelReport') or r.get('report') or {}
    ai=(rep.get('review_status') or {}).get('ai',{}).get('status','not_run')
    user=(rep.get('review_status') or {}).get('user_final',{}).get('status','not_run')
    cs='/'.join(x['result'] for x in o.get('completion',[]))
    states.append({'slot_id':p['slot_id'],'event':p['event_number'],'origin':p['observation_origin'],'controller_ai_semantic':p.get('ai_semantic'),'bound_ai_review_status':ai,'bound_user_final_status':user,'automatic':p.get('automatic'),'result_ref':p['result_ref']})
    refs=' · '.join([link('입력',p['input_ref']),link('출력',p['output_ref']),link('처리',p['result_ref'])])
    rows.append('| '+' | '.join(map(cell,[f"{p['slot_id']} E{p['event_number']:03}",p['observation_origin'],o.get('scope',{}).get('status'),cs,o.get('decision',{}).get('status'),p.get('automatic'),ai,f"{r['state'].get('effective_status')} / {p.get('adopted')}",refs]))+' |')
rows+=['','MT03-R1 E002의 undetermined 집계값은 실제 AI 의미 판단이 아니다. 해당 모델 보고서와 표시의 review_status.ai.status는 not_run이며, 대응 AI 검토 요청·응답도 없다. 원집계는 보존하고 이 파생 대조표에서 구분했다.',
'MT07-R1 E001은 호출했으나 출력이 없어 위 원출력 표에 포함하지 않았다. 나머지 미관측 계획도 정확도 분모에서 누락시킨 성공으로 취급하지 않는다.']
save('raw-judgment-comparison.md','\n'.join(rows))
status={'date':'2026-12-01','kind':'actual_bound_review_status_derived','source_analysis_sha256':hashlib.sha256((ROOT/'analysis/combined-results-v02.json').read_bytes()).hexdigest(),'observed_outputs':len(states),'bound_ai_review_counts':dict(collections.Counter(x['bound_ai_review_status'] for x in states)),'bound_user_final_counts':dict(collections.Counter(x['bound_user_final_status'] for x in states)),'controller_vs_bound_discrepancies':[x for x in states if x['controller_ai_semantic']!=x['bound_ai_review_status']],'rows':states,'originals_unchanged':True}
with (ROOT/'analysis/actual-review-status-derived.json').open('x',encoding='utf-8') as f:json.dump(status,f,ensure_ascii=False,indent=2);f.write('\n')
rows=['# 실제 AI 의미 대조 기록 전체 색인','',
'2026-12-01 · Asia/Seoul. 의미 대조 38건과 답 연결 대조 21건, 총 59개 요청·응답 쌍의 472행을 그대로 옮긴 파생 문서다. 이번 41쌍·328행, 이전 18쌍·144행이다.',
'AI 대조는 잠정 판단이다. 사용자 최종 확인은 모든 행에서 not_run이다. 답 연결 검토는 같은 출력의 일부 의미 행을 재사용하므로 472행을 독립 표본 수 또는 정확도 점수로 쓰지 않는다.',
'기계는 아래 검토 내용을 새로 판단하지 않았으며 이미 작성된 이유·라벨·근거만 표시한다. 초기 자동 검사 실패 출력 1개와 출력 없는 전송 실패에는 의미 대조를 생성하지 않았다.']
for rev in sorted(d['review_records'],key=lambda x:(x['slot_id'],x['event'],x['phase'])):
    response=read(rev['response_ref'])
    rows+=['',f"## {rev['slot_id']} E{rev['event']:03} · {rev['phase']} · {rev['origin']}",'',
    link('실제 검토 요청: 원문·출력 포함',rev['request_ref'])+' · '+link('실제 검토 응답',rev['response_ref']),'',
    '| 기준 | 연결 기대 항목 | AI 잠정 판단 | 사용자 최종 확인 | 근거 | 실제 AI 판단 이유 |',
    '|---|---|---|---|---|---|']
    for r in rev['rows']:
        refs=', '.join(f"{q['source_id']}:L{q['line_start']}-{q['line_end']}" for q in r['source_refs'])
        rows.append('| '+' | '.join(map(cell,[r['criterion_id'],','.join(r['expected_item_ids']),r['ai_result'],r['user_final_status'],refs,r['reason']]))+' |')
    if response.get('routing'):rows+=['','답 연결 원기록:',chr(96)*3+'json',json.dumps(response['routing'],ensure_ascii=False,indent=2),chr(96)*3]
    if response.get('ordinal_binding'):rows+=['','실제 선택지 순번 원기록:',chr(96)*3+'json',json.dumps(response['ordinal_binding'],ensure_ascii=False,indent=2),chr(96)*3]
save('ai-semantic-comparison.md','\n'.join(rows))
print(json.dumps({'observed_model_rows':len(states),'review_pairs':len(d['review_records']),'review_rows':sum(len(r['rows']) for r in d['review_records']),'bound_ai_statuses':status['bound_ai_review_counts'],'controller_vs_bound_discrepancies':len(status['controller_vs_bound_discrepancies']),'target_model_calls':0},ensure_ascii=False))

