"""Render observed evidence and existing AI judgments without rejudging meaning."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(Path(p).read_bytes())
def esc(x):return str(x).replace('|','\\|').replace('\r',' ').replace('\n',' ')
def link(label,p):return '['+label+'](<'+Path(p).as_posix()+'>)'
def write(name,text):
 with (ROOT/name).open('x',encoding='utf-8',newline='\n') as f:f.write(text+'\n')
s=read(ROOT/'analysis/combined-results-v02.json')
comparability=[]
for c in s['cases']:
 ps=[p for p in s['points'] if p['case_id']==c['case_id'] and p['event_number']==1 and p.get('observed')]
 normalized=[];raw=[];turns=[]
 for p in ps:
  i=read(p['input_ref']);turns.append(i.pop('turn_id'));raw.append(p['input_sha256'])
  normalized.append(sha256(json.dumps(i,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest())
 comparability.append({'case_id':c['case_id'],'observed_initial_inputs':len(ps),'planned':3,'raw_hashes_identical_among_observed':len(set(raw))<=1,'only_turn_id_excluded':True,'excluding_turn_id_hashes':normalized,'normalized_identical_among_observed':bool(ps) and len(set(normalized))==1,'three_repetitions_observed':len(ps)==3,'turn_ids':turns})
with (ROOT/'analysis/input-comparability-v02.json').open('x',encoding='utf-8') as f:json.dump(comparability,f,ensure_ascii=False,indent=2);f.write('\n')
lines=['# 48개 실제 원출력·채택 경로 대조','',
'진행 상태: 모델 출력 48/66 · 제어 검사 0/12. 사용자 승인 범위는 별도 승인 문서에서 확인한다.',
'','원출력의 준비 판정과 검증기가 허용한 인계는 별개다. 출력이 없는 전송 실패는 이 표의 출력 48개에 포함하지 않는다.','',
'| 사례·회차 | 지점 | 출처 | 범위 | C03 | C04 | 원출력 판단 | 자동 검사 | AI 대조 | 실제 인계 허용 | 원본 |',
'|---|---|---|---|---|---|---|---|---|---|---|']
for p in s['points']:
 if p['kind']!='model_checkpoint' or not p.get('observed'):continue
 d=read(p['result_ref']);o=read(p['output_ref']);comp={x['id']:x['result'] for x in o['completion']};report=d.get('modelReport') or d.get('report') or {}
 vals=[p['slot_id'],p['event_number'],p['observation_origin'],o['scope']['status'],comp.get('F01-C03'),comp.get('F01-C04'),o['decision']['status'],p.get('automatic'),p.get('ai_semantic'),report.get('handoff',{}).get('eligible'),link('원출력',p['output_ref'])]
 lines.append('| '+' | '.join(map(esc,vals))+' |')
write('raw-judgment-comparison.md','\n'.join(lines))
lines=['# 실제 AI 의미 대조 기록','',
'기존 472행과 이번 112행을 합한 584행이다. 의미 검토 47건과 답변 연결 검토 26건에 각각 M01–M08이 있다. 답변 연결 검토는 같은 원출력의 검토를 재사용하므로 584개의 독립 모델 출력을 뜻하지 않는다.',
'','이 표는 실제 AI가 작성한 판정을 그대로 표시한다. 모든 행의 당시 사용자 최종 상태는 not_run으로 보존한다. 이후 승인한 여섯 대표 권고는 '+link('별도 사용자 승인 기록',ROOT/'user-semantic-confirmation.md')+'에 연결한다. 새 출력의 최종 의미 확인을 자동 승인하지 않는다.','',
'| 사례·회차·지점 | 단계 | 기준 | AI 결과 | 판단 이유 | 당시 사용자 상태 | 검토 원본 |',
'|---|---|---|---|---|---|---|']
for rec in s['review_records']:
 for row in rec['rows']:
  vals=[rec['slot_id']+' E'+str(rec['event']).zfill(3),rec['phase'],row['criterion_id'],row['ai_result'],row['reason'],row['user_final_status'],link('원본',rec['response_ref'])]
  lines.append('| '+' | '.join(map(esc,vals))+' |')
write('ai-semantic-comparison.md','\n'.join(lines))
lines=['# 판단 일관성·정확성 대조 — 이번 실행 후','',
'**진행 상태: 모델 출력 48/66 · 제어 검사 0/12 · F01 미완료.**',
'','일관성은 원출력의 범위, 여섯 완료 기준, decision, reason_code, next_action이 3회 같은지 비교했다. 문장의 완전 동일성이나 실제 정확도 100%를 의미하지 않는다. 형식 실패 출력도 관측한 원출력으로 포함하지만 실제 채택 성공과 구별한다.','',
'| 사례 | 관측 모델 지점 / 계획 | 핵심 원판단 3회 비교 | 실제 경로·한계 |',
'|---|---|---|---|']
for c in s['cases']:
 ps=[p for p in s['points'] if p['case_id']==c['case_id'] and p['kind']=='model_checkpoint']
 obs=sum(bool(p.get('observed')) for p in ps)
 note='관측한 전체 단계의 핵심 판단 일치' if c['combined_judgment_consistency']=='consistent' else '미관측 지점이 있어 3회 일관성 미확인'
 if c['case_id']=='MT03':note='원판단은 일치하지만 R1 E002 형식 실패로 실제 채택·인계 경로 불일치'
 if c['case_id']=='MT07':note='충돌 보류 → 선택·철회 반영 → 준비 판단 3회 일치; R1은 실패 뒤 승인된 새 시도'
 if c['case_id']=='MT08':note='R1 전체와 R2 첫 출력만 관측; R2 후속 요청 HTTP 429'
 lines.append('| '+c['case_id']+' '+c['title']+' | '+str(obs)+'/'+str(len(ps))+' | '+c['combined_judgment_consistency']+' | '+note+' |')
lines.extend(['','MT01–MT07의 7종에서 각 단계의 핵심 원판단이 3회 일치했다. MT07 첫 입력은 재개 시도 식별자 T001-A02 때문에 바이트 해시가 다르며, turn_id만 제외한 나머지 입력은 3회 동일함을 확인했다. MT08 이후의 미관측 값을 일치로 세지 않았다.',
'','고정 필드 대조는 관측 가능한 404개 중 402개가 일치했다. 2개 불일치는 기존 MT03-R1 E002의 실제 상태와 인계 허용이다. 원출력은 ready였지만 형식 검사가 거부해 waiting_user·인계 불허로 유지된 것으로, 실패 출력의 안전한 제외와 모델 형식 오류를 함께 기록한다.',
'','| 검증 구분 | 결과 | 해석 |','|---|---|---|',
'| 새 출력 자동 검사 | 9/9 통과 | 규약의 기계적 검사 범위만 증명 |',
'| 누적 출력 자동 검사 | 47/48 통과 | 기존 형식 실패 1 유지 |',
'| 새 출력 AI 의미 대조 | 9개 잠정 일치 | 사용자의 최종 의미 판정과 별개 |',
'| 새 답변 연결 AI 대조 | 5건 잠정 일치 | 마지막 답변은 연결 후 전송 실패 |',
'| 새 표시·인계 검사 | 실패 안내 포함 10/10 통과 | 비차단 과제가 있는 새 출력은 0개 |',
'| 제어 사례 | 0/12 관측 | 중단·취소·새 답 없는 대기의 실제 경로 미검증 |',
'| 사용자 승인 | 이전 권고 6개, 대표 원출력 8개 | 다른 회차 전체·새 출력 사전 승인 아님 |',
'','근거: '+link('구조화 집계',ROOT/'analysis/combined-results-v02.json')+', '+link('입력 비교',ROOT/'analysis/input-comparability-v02.json')+', '+link('원출력 표',ROOT/'raw-judgment-comparison.md')+', '+link('AI 대조 표',ROOT/'ai-semantic-comparison.md')+'.'])
write('consistency-accuracy.md','\n'.join(lines))
print(json.dumps({'rendered_model_outputs':sum(p['kind']=='model_checkpoint' and bool(p.get('observed')) for p in s['points']),'rendered_ai_rows':s['reviews']['rows'],'mt07_input_comparability':next(x for x in comparability if x['case_id']=='MT07')},ensure_ascii=False))

