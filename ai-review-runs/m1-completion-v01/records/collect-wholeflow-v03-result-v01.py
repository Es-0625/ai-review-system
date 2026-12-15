from pathlib import Path
import hashlib,json,collections

here=Path(__file__).resolve().parent;report_dir=here.parent;workspace=report_dir.parents[1]
r=workspace/'ai-review-implementations/m1-integration-v01/records/m1-v01';a=r/'wholeflow-actual-v03'
sources={}
def read(p):
 b=p.read_bytes();sources[str(p)]={'path':p.relative_to(workspace).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
 return json.loads(b)
def bound(ref):
 p=Path(ref['record_ref']);b=p.read_bytes()
 assert hashlib.sha256(b).hexdigest()==ref['sha256'] and len(b)==ref['bytes'],str(p)
 return read(p)
def put(p,s):
 with p.open('x',encoding='utf-8',newline='\n') as f:f.write(s)

# No save or retry occurs until a terminal driver record is actually present.
d=read(a/'driver-summary.json');coordinates=read(a/'coordinates.json')
assert d['planned_conversations']==156 and d['automatic_retries']==0 and d['M1_complete'] is False
assert d['R3_B']=='undetermined' and d['approval_expanded'] is False and d['user_final']=='not_run'
environment=bound(d['environment']) if d['environment'] else None
evaluation=bound(d['evaluation']) if d['evaluation'] else None
report=bound(d['report']['json']) if d['report'] else None
source_manifest=bound(coordinates['args']['sourceManifestRef'])
for f in source_manifest['files']:
 b=Path(f['record_ref']).read_bytes();assert hashlib.sha256(b).hexdigest()==f['sha256'] and len(b)==f['bytes']
rows=[];role_calls=[]
if evaluation:
 assert len(evaluation['rows'])==156 and evaluation['automatic_retries']==0
 for row in evaluation['rows']:
  item={k:row[k] for k in ['slot_id','case_id','repeat','arm','status','actual_model_calls']}
  if row.get('conversation'):
   conv=bound(row['conversation']);validation=bound(row['validation']) if row.get('validation') else None
   item.update({'terminal_state':conv['status'],'terminal_reason':conv['terminal_reason'],'protocol_error':conv['protocol_error'],
    'turn_count':len(conv['turns']),'route_count':len(conv['routes']),'n05_or_baseline_review_count':len(conv['reviews']),
    'conversation_source':sources[str(Path(row['conversation']['record_ref']))],'turns':[],'n05_reviews':[]})
   assert conv['user_final']=='not_run' and conv['approval_expanded'] is False
   if validation:
    item['validity_errors']=validation['validity']['errors']
    for x in validation['validity']['audit']['rows']:
     role_calls.append({'slot_id':row['slot_id'],**{k:x[k] for k in ['role','status','actual_model_calls','simulated_model_calls']}})
   for turn in conv['turns']:
    out=bound(turn['outcome_ref']);entry={'checkpoint_ids':turn['checkpoint_ids'],'source':sources[str(Path(turn['outcome_ref']['record_ref']))]}
    if row['arm']=='candidate':
     entry.update({'kind':out['kind'],'state':out.get('state',{}).get('effective_status'),
      'automatic':out.get('report',{}).get('automatic',{}).get('status'),
      'ai_meaning':out.get('report',{}).get('review_status',{}).get('ai',{}).get('status')})
    else:entry.update({'state':out.get('state'),'accepted':out.get('accepted'),'ai_meaning':out.get('semantic_review',{}).get('ai_status')})
    item['turns'].append(entry)
   if row['arm']=='candidate':
    for review in conv['reviews']:
     link=bound(review['artifact']);entry={'connection_status':link['status'],'checkpoint_ids':review['checkpoint_ids']}
     if link.get('run'):
      actual=bound(link['run']['artifact']);assert actual==link['run']['result']
      entry.update({'execution_status':actual['execution_status'],'reason_code':actual.get('reason_code'),
       'ai_meaning':actual.get('semantic_review',{}).get('ai',{}).get('status'),
       'user_final':actual.get('semantic_review',{}).get('user_final',{}).get('status'),
       'published_report_present':actual.get('published_report') is not None,
       'source':sources[str(Path(link['run']['artifact']['record_ref']))]})
     item['n05_reviews'].append(entry)
  rows.append(item)
 counts={k:sum(row['status']==k for row in rows) for k in ['valid','invalid','unavailable','not_run','missing_record']}
 assert sum(counts.values())==156
else:counts={'valid':0,'invalid':0,'unavailable':0,'not_run':156,'missing_record':0}
if report:
 assert report['planned_conversations']==156 and report['counts']==d['counts']
 assert len(report['rows'])==156 and len(report['repeat_groups'])==52 and len(report['review_pairs'])==78 and len(report['variant_groups'])==48
 assert report['user_final']=='not_run' and report['approval_expanded'] is False and report['R3_B']=='undetermined'
 assert report['M1_complete'] is False and report['actual_new_model_calls']==0 and report['originals_modified'] is False
 for row in report['rows']:
  if row['status']=='not_run':assert row['actual_model_calls']==0 and not row['turns'] and not row['reviews']
 for pair in report['review_pairs']:
  if not pair['comparable_review_rows']:assert pair['candidate_correction_rows'] is None and pair['baseline_correction_rows'] is None
 report_counts=report['counts'];groups=report['repeat_groups'];pairs=report['review_pairs'];variants=report['variant_groups']
else:report_counts=None;groups=[];pairs=[];variants=[]
known_roles=all(x['actual_model_calls'] is not None for x in role_calls)
role_total=sum(x['actual_model_calls'] for x in role_calls) if known_roles else None
if d['actual_model_calls'] is not None and evaluation and all(x['status'] not in ['unavailable','missing_record'] for x in rows):assert role_total==d['actual_model_calls']
v={'schema_version':'M1-WHOLEFLOW-V03-TERMINAL-REPORT-0.1','status':d['status'],'environment':environment['status'] if environment else None,
 'planned_conversations':156,'execution_counts':counts,'report_counts':report_counts,'actual_model_calls':d['actual_model_calls'],
 'verified_role_call_total':role_total,'roles':role_calls,'automatic_retries':0,'source_files':len(source_manifest['files']),
 'source_unchanged':True,'rows':rows,'repeat_groups':groups,'review_pairs':pairs,'variant_groups':variants,
 'complete_repeat_groups':sum(g['valid_repetitions']==g['planned_repetitions'] for g in groups),
 'comparable_review_pairs':sum(p['comparable_review_rows'] for p in pairs),'comparison_scope':'AI provisional structured data only',
 'wholeflow_execution_completed':d['execution_completed'],'all_output_user_final':'not_run',
 'scoped_M07_U01_U02':'confirmed_for_named_prior_original_fields_only',
 'R02_output_approval':False,'R3_B':'undetermined','approval_expanded':False,'M1_complete':False,
 'originals_modified':False,'collector_new_model_calls':0,'driver_failure':d['failure'],'sources':list(sources.values())}
for ref in sources.values():
 b=(workspace/ref['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==ref['sha256'] and len(b)==ref['bytes']
put(report_dir/'wholeflow-v03-terminal-result-v01.json',json.dumps(v,ensure_ascii=False,indent=2)+'\n')
observed=[x for x in rows if x['status']!='not_run']
lines=['# 전체 대화 실행 03 종료 결과 0.1','',
 '**M1 미완료. 전체 대화 실행 상태는 '+d['status']+'이며, 결과를 원근거와 분리해 집계했다.**','',
 '| 항목 | 결과 |','|---|---|',
 '| 계획 대화 | 156 |','| 실행 근거 상태 | '+json.dumps(counts,ensure_ascii=False)+' |',
 '| 보고기 재검사 상태 | '+json.dumps(report_counts,ensure_ascii=False)+' |',
 '| 실제 모델 호출 | '+str(d['actual_model_calls'])+' |','| 자동 재시도 | 0 |',
 '| 세 번 모두 유효한 반복 묶음 | '+str(v['complete_repeat_groups'])+'/52 |',
 '| 같은 검토 시점의 유효 보고서 비교쌍 | '+str(v['comparable_review_pairs'])+'/78 |','',
 '## 실행된 위치','',
 '| 위치 | 상태 | 마지막 상태·종료 이유 |','|---|---|---|']
for row in observed:
 why=' / '.join(str(row.get(k,'미확인')) for k in ['terminal_state','terminal_reason'])
 lines.append('| '+row['slot_id']+' | '+row['status']+' | '+why.replace('|','\\|').replace('\n',' ')+' |')
lines+=['','구조화 판단 일치와 AI 대조는 자연어 전체의 사용자 승인이나 독립 자료 성능을 증명하지 않는다. 유효 반복·비교쌍이 없으면 일관성·정확성·오류 감소를 산정하지 않는다. 미실행·확인 불가·보류는 수정 필요 0으로 채우지 않는다.','',
 '사용자가 확인한 M07-U01/U02는 과거 지정 원출력의 필드에 한정된다. R02의 네 쌍 확인도 입력 동등성만 뜻한다. 현재 새 실행의 출력 전체, other 분류, 실제 변환·실물 동일성·R3-B·M1 승인은 포함하지 않는다.','',
 '실행 01·02의 실패와 원자료를 보존했고 실행 03의 원출력도 변경하지 않았다. 새 698파일 동결 소스의 불변과 종료 자료 해시를 확인했다. 전체 user_final not_run, approval_expanded false, R3-B undetermined, M1_complete false다.','',
 '[상세 집계와 원근거 해시](wholeflow-v03-terminal-result-v01.json) · [권한 연결 보완](wholeflow-authorization-result-v01.md) · [한정 사용자 확인](s08-user-confirmation-v01.md)','']
put(report_dir/'wholeflow-v03-terminal-result-v01.md','\n'.join(lines))
print(json.dumps({k:v[k] for k in ['status','execution_counts','report_counts','actual_model_calls','complete_repeat_groups','comparable_review_pairs','M1_complete']}))
