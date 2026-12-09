"""Render evidence tables from actual preserved outputs and AI-authored reviews."""
from pathlib import Path
from hashlib import sha256
import json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
def esc(x):return str(x).replace('|','\\|').replace('\r',' ').replace('\n',' ')
def link(label,p):return '['+label+'](<'+Path(p).as_posix()+'>)'
def write(name,lines):
 with (ROOT/name).open('x',encoding='utf-8',newline='\n') as f:f.write('\n'.join(lines)+'\n')
s=read(ROOT/'analysis/combined-results-v03.json')
comparability=[]
for c in s['cases']:
 ps=[p for p in s['points'] if p['case_id']==c['case_id'] and p['event_number']==1 and p.get('observed')]
 normalized=[];raw=[];turns=[]
 for p in ps:
  i=read(p['input_ref']);turns.append(i.pop('turn_id'));raw.append(p['input_sha256'])
  normalized.append(sha256(json.dumps(i,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest())
 comparability.append({'case_id':c['case_id'],'observed_initial_inputs':len(ps),'planned':3,'raw_hashes_identical_among_observed':bool(ps) and len(set(raw))==1,'only_turn_id_excluded':True,'excluding_turn_id_hashes':normalized,'normalized_identical_among_observed':bool(ps) and len(set(normalized))==1,'three_repetitions_observed':len(ps)==3,'turn_ids':turns})
with (ROOT/'analysis/input-comparability-v03.json').open('x',encoding='utf-8') as f:json.dump(comparability,f,ensure_ascii=False,indent=2);f.write('\n')
observed=[p for p in s['points'] if p['kind']=='model_checkpoint' and p.get('observed')]
lines=['# 실제 원출력·채택 경로 대조','',
'**진행 상태: 모델 출력 51/66 · 제어 검사 0/12.**','',
'전송 실패로 출력이 없는 시도는 출력 표에 포함하지 않는다. 원출력의 준비 판정과 검증기가 허용한 인계는 별개다.','',
'| 사례·회차 | 지점 | 출처 | 범위 | C03 | C04 | 원출력 판단 | 자동 검사 | AI 대조 | 실제 인계 허용 | 원본 |','|---|---|---|---|---|---|---|---|---|---|---|']
for p in observed:
 d=read(p['result_ref']);o=read(p['output_ref']);comp={x['id']:x['result'] for x in o['completion']};report=d.get('modelReport') or d.get('report') or {}
 vals=[p['slot_id'],p['event_number'],p['observation_origin'],o['scope']['status'],comp.get('F01-C03'),comp.get('F01-C04'),o['decision']['status'],p.get('automatic'),p.get('ai_semantic'),report.get('handoff',{}).get('eligible'),link('원출력',p['output_ref'])]
 lines.append('| '+' | '.join(map(esc,vals))+' |')
write('raw-judgment-comparison.md',lines)
lines=['# 실제 AI 의미 대조 기록','',
'기존 584행과 이번 32행을 합한 616행이다. 의미 대조 50건과 답변 연결 대조 27건에 각각 M01–M08이 있다. 답변 연결은 같은 원출력의 대조를 재사용하므로 616개의 독립 모델 출력을 뜻하지 않는다.','',
'이 표는 실제 AI가 작성한 판정을 표시한다. 원본의 당시 사용자 최종 상태 not_run을 보존했다. 이전 대표 권고 6개의 승인과 아직 확인하지 않은 새 항목은 '+link('사용자 의미 확인 상태',ROOT/'user-review-status.md')+'에서 구분한다.','',
'| 사례·회차·지점 | 단계 | 기준 | AI 결과 | 판단 이유 | 당시 사용자 상태 | 검토 원본 |','|---|---|---|---|---|---|---|']
for rec in s['review_records']:
 for row in rec['rows']:
  vals=[rec['slot_id']+' E'+str(rec['event']).zfill(3),rec['phase'],row['criterion_id'],row['ai_result'],row['reason'],row['user_final_status'],link('원본',rec['response_ref'])]
  lines.append('| '+' | '.join(map(esc,vals))+' |')
write('ai-semantic-comparison.md',lines)
lines=['# 판단 일관성·정확성 대조','',
'**진행 상태: 모델 출력 51/66 · 제어 검사 0/12 · F01 미완료.**','',
'핵심 판단은 범위, 여섯 완료 기준, decision, reason_code, next_action으로 비교했다. 문장 전체의 동일성이나 의미 정확도 100%를 의미하지 않는다. 실패한 형식 출력도 원판단 관측에 포함하되 실제 채택·인계 성공과 분리한다.','',
'| 사례 | 모델 관측 / 계획 | 핵심 판단 3회 비교 | 실제 경로·한계 |','|---|---|---|---|']
for c in s['cases']:
 ps=[p for p in s['points'] if p['case_id']==c['case_id'] and p['kind']=='model_checkpoint'];obs=sum(bool(p.get('observed')) for p in ps)
 consistent=c['combined_judgment_consistency']=='consistent'
 verdict='일치' if consistent else '미확인' if c['combined_judgment_consistency']=='not_fully_observed' else '차이'
 note='각 단계의 핵심 원판단 일치' if consistent else '출력을 확보하지 못해 반복 일관성 미확인'
 if c['case_id']=='MT03':note='R1 E002 형식 실패로 실제 채택·인계 경로는 불일치'
 if c['case_id']=='MT07':note='선택 전 충돌 보류, 선택·철회 뒤 준비 판정 일치; 해결 항목 blocking 표현 편차는 별도'
 if c['case_id']=='MT08':note='확인 질문 뒤 정보 제공·확인 불가 답을 받으면 재질문 없이 보류: 3회 일치'
 if c['case_id']=='MT09':note='R1 첫 요청에서 HTTP 429, 출력 없음; 제어 구간 미도달'
 lines.append('| '+c['case_id']+' '+c['title']+' | '+str(obs)+'/'+str(len(ps))+' | '+verdict+' | '+note+' |')
lines.extend(['','MT01–MT08의 8종은 단계별 핵심 원판단이 3회 일치했다. MT08의 C03·C04는 세 반복 모두 처음과 답변 뒤에 not_met이며, decision은 clarifying에서 on_hold / required_answer_unknown으로 바뀌었다. MT09–MT11을 일치한 것으로 세지 않았다.',
'','MT07의 첫 입력은 T001-A02 재개 시도 ID 때문에 원시 해시가 다르지만 turn_id만 제외한 나머지는 세 번 동일하다. MT08의 세 첫 입력은 원시 해시도 같다. 후속 입력은 각 회차의 실제 출력·질문·답변 기록을 이어받아 평가했다.',
'','| 구분 | 실제 결과 | 한계 |','|---|---|---|',
'| 새 출력 자동 검사 | 3/3 통과 | 규약의 기계적 검사 범위만 확인 |',
'| 누적 출력 자동 검사 | 50/51 통과 | 기존 MT03 형식 실패 1 유지 |',
'| 새 의미 대조 | 모델 출력 3개 잠정 일치 | 사용자 최종 의미 확인과 별개 |',
'| 새 답변 연결 대조 | 1건 잠정 일치 | 실제 질문과 답을 연결 |',
'| 새 표시·인계 검사 | 실패 안내 포함 4/4 통과 | 새 인계 준비 0, 비차단 과제 포함 출력 0 |',
'| 고정 필드 비교 | 429개 중 427개 일치 | 두 불일치는 기존 MT03 상태·인계 허용 |',
'| 제어 검사 | 0/12 | 중단·취소·새 답 없는 대기의 실제 경로 미검증 |',
'','기존 MT03 원출력은 ready를 선택했으나 형식 검사가 거부해 waiting_user·인계 불허를 유지했다. 따라서 실패한 출력을 제외하는 검증기 동작과 모델 출력의 형식 오류를 각각 기록한다.',
'','근거: '+link('통합 JSON',ROOT/'analysis/combined-results-v03.json')+', '+link('입력 비교',ROOT/'analysis/input-comparability-v03.json')+', '+link('원출력 표',ROOT/'raw-judgment-comparison.md')+', '+link('AI 대조 표',ROOT/'ai-semantic-comparison.md')+'.'])
write('consistency-accuracy.md',lines)
print(json.dumps({'rendered_model_outputs':len(observed),'rendered_ai_rows':s['reviews']['rows'],'case_judgments':{c['case_id']:c['combined_judgment_consistency'] for c in s['cases']},'mt08_input_comparability':next(x for x in comparability if x['case_id']=='MT08')},ensure_ascii=False))

