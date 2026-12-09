"""Render observed evidence without creating semantic judgments or altering originals."""
from pathlib import Path
from hashlib import sha256
import json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
def esc(v):return str(v).replace('|','\\|').replace('\r',' ').replace('\n',' ')
def link(label,p):return '['+label+'](<'+Path(p).as_posix()+'>)'
def put(name,lines):
 with (ROOT/name).open('x',encoding='utf8',newline='\n') as f:f.write('\n'.join(lines)+'\n')
s=read(ROOT/'analysis/combined-results-v04.json')
models=[p for p in s['points'] if p['kind']=='model_checkpoint' and p.get('observed')]
controls=[p for p in s['points'] if p['kind']=='control_checkpoint' and p.get('observed')]
banner=f"진행 상태: 모델 출력 {len(models)}/66 · 실제 제어 {len(controls)}/12 · 저장 출력 재생 제어 12/12 (별도)."
lines=['# 실제 원출력·채택 경로 대조','',banner,'','전송 실패로 출력이 없는 시도는 원출력 표에서 제외한다. 원판단, 자동 검증, 실제 채택·인계를 구분한다.','',
'| 사례 | 지점 | 출처 | 범위 | C03 | C04 | 원판단 | 자동 검사 | AI 대조 | 인계 허용 | 원출력 |','|---|---|---|---|---|---|---|---|---|---|---|']
for p in models:
 d=read(p['result_ref']);o=read(p['output_ref']);c={x['id']:x['result'] for x in o['completion']};report=d.get('modelReport') or d.get('report') or {}
 values=[p['slot_id'],p['event_number'],p['observation_origin'],o['scope']['status'],c.get('F01-C03'),c.get('F01-C04'),o['decision']['status'],p.get('automatic'),p.get('ai_semantic'),report.get('handoff',{}).get('eligible'),link('원본',p['output_ref'])]
 lines.append('| '+' | '.join(map(esc,values))+' |')
put('raw-judgment-comparison.md',lines)
reviews=s['reviews']
lines=['# 실제 AI 의미 대조 기록','',f"의미 대조 {reviews['semantic']}건, 답변 연결 대조 {reviews['routing']}건, M01–M08 합계 {reviews['rows']}행이다. 연결 대조는 같은 원출력의 판정을 재사용하므로 독립 모델 출력 수와 다르다.",'',
'실제 AI가 작성한 원판정을 표시한다. 당시 사용자 최종 상태를 보존하며 '+link('별도 승인 원장',ROOT/'user-review-status.md')+'과 구분한다.','',
'| 사례·지점 | 단계 | 기준 | AI 결과 | 이유 | 당시 사용자 상태 | 원본 |','|---|---|---|---|---|---|---|']
for rec in s['review_records']:
 for row in rec['rows']:
  lines.append('| '+' | '.join(map(esc,[rec['slot_id']+' E'+str(rec['event']).zfill(3),rec['phase'],row['criterion_id'],row['ai_result'],row['reason'],row['user_final_status'],link('대조 원본',rec['response_ref'])]))+' |')
put('ai-semantic-comparison.md',lines)
comparability=[]
for c in s['cases']:
 ps=[p for p in models if p['case_id']==c['case_id'] and p['event_number']==1];normalized=[];raw=[];turns=[]
 for p in ps:
  i=read(p['input_ref']);turns.append(i.pop('turn_id'));raw.append(p['input_sha256']);normalized.append(sha256(json.dumps(i,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest())
 comparability.append({'case_id':c['case_id'],'observed':len(ps),'planned':3,'raw_identical':bool(raw) and len(set(raw))==1,'only_turn_id_excluded':True,'normalized_identical':bool(normalized) and len(set(normalized))==1,'normalized_hashes':normalized,'turn_ids':turns})
with (ROOT/'analysis/input-comparability-v04.json').open('x',encoding='utf8') as f:json.dump(comparability,f,ensure_ascii=False,indent=2)
lines=['# 판단 일관성·정확성 대조','',banner,'',
'범위·완료 기준 6개·decision·reason_code·next_action을 핵심 판단으로 비교한다. 문장 전체의 동일성이나 의미 정확성 100%를 뜻하지 않는다.','',
'| 사례 | 모델 관측/계획 | 제어 관측/계획 | 반복 핵심 판단 |','|---|---|---|---|']
for c in s['cases']:
 ps=[p for p in s['points'] if p['case_id']==c['case_id']];m=[p for p in ps if p['kind']=='model_checkpoint'];ctl=[p for p in ps if p['kind']=='control_checkpoint']
 verdict={'consistent':'3회 일치','different':'차이 있음','not_fully_observed':'관측 부족'}[c['combined_judgment_consistency']]
 lines.append(f"| {c['case_id']} {c['title']} | {sum(bool(p.get('observed')) for p in m)}/{len(m)} | {sum(bool(p.get('observed')) for p in ctl)}/{len(ctl)} | {verdict} |")
lines.extend(['','MT03 R1 E002는 원판단과 별개로 형식 검증에 실패해 채택·인계가 차단됐다. 이 실패를 일관성 표에서 숨기지 않는다. 첫 입력의 turn_id만 달라지는 재시도는 그 차이를 제외한 입력도 별도로 대조하며, 후속 입력은 실제 질문과 답을 이어받는다.','',
f"자동 검사 집계: {esc(s['observed_model_automatic'])}. AI 잠정 의미 집계: {esc(s['observed_model_ai'])}.",
f"고정 필드 {s['fixed_fields']['compared']}개 중 {s['fixed_fields']['passed']}개가 기대와 같다. 차이 {len(s['fixed_fields']['mismatches'])}개는 통합 JSON에 그대로 남긴다.",
'','| 실제 제어 지점 | 상태 | 추가 호출 | 추가 전달 | 버전 증가 | 인계 | 원본 |','|---|---|---|---|---|---|---|'])
for p in controls:
 d=read(p['result_ref']);n=d['notice'];lines.append('| '+' | '.join(map(esc,[p['slot_id']+' E'+str(p['event_number']),n['workflow_state'],p['new_model_calls'],p['new_deliveries'],p['revision_delta'],n['handoff_eligible'],link('결과',p['result_ref'])]))+' |')
lines.extend(['','저장 출력 재생 12/12는 위 실제 제어 관측에 합산하지 않는다. 원본 3개를 이용한 오프라인 분기 검증이며, 실제 후속 모델 답변 의미를 대신 검증하지 않는다.','',
'근거: '+link('통합 JSON',ROOT/'analysis/combined-results-v04.json')+', '+link('입력 비교',ROOT/'analysis/input-comparability-v04.json')+', '+link('AI 대조',ROOT/'ai-semantic-comparison.md')+'.'])
put('consistency-accuracy.md',lines)
print(json.dumps({'model_rows':len(models),'control_rows':len(controls),'AI_rows':reviews['rows'],'cases':len(s['cases'])}))
