from pathlib import Path
import hashlib,json,collections

here=Path(__file__).resolve().parent;report_dir=here.parent;workspace=report_dir.parents[1]
r=workspace/'ai-review-implementations/m1-integration-v01/records/m1-v01';a=r/'question-scope-actual-v02'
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

def checkpoint_status(arm, checkpoints, runtime_state, raw):
 if arm not in ['candidate','baseline'] or checkpoints not in [['initial'],['after-A01']]:
  return {'expected_state':None,'raw_decision':None,'expected_decision':None,'state_matches':False}
 initial=checkpoints==['initial']
 expected_runtime='waiting_user' if initial else 'ready_for_review' if arm=='candidate' else 'completed'
 expected_decision='clarifying' if initial else 'ready_for_review' if arm=='candidate' else 'review'
 decision=raw.get('decision',{}).get('status') if arm=='candidate' else raw.get('status')
 return {'expected_state':expected_runtime,'raw_decision':decision,'expected_decision':expected_decision,
  'state_matches':runtime_state==expected_runtime and decision==expected_decision}

# No save or retry occurs until a terminal driver record is actually present.
d=read(a/'driver-summary.json');coordinates=read(a/'coordinates.json')
assert d['planned_conversations']==6 and d['automatic_retries']==0 and d['M1_complete'] is False
assert d['R3_B']=='undetermined' and d['approval_expanded'] is False and d['user_final']=='not_run'
environment=bound(d['environment']) if d['environment'] else None
evaluation=bound(d['evaluation']) if d['evaluation'] else None
report=bound(d['report']['json']) if d['report'] else None
source_manifest=bound(coordinates['args']['sourceManifestRef'])
for f in source_manifest['files']:
 b=Path(f['record_ref']).read_bytes();assert hashlib.sha256(b).hexdigest()==f['sha256'] and len(b)==f['bytes']
rows=[];role_calls=[]
if evaluation:
 assert len(evaluation['rows'])==6 and evaluation['automatic_retries']==0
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
 assert sum(counts.values())==6
else:counts={'valid':0,'invalid':0,'unavailable':0,'not_run':6,'missing_record':0}
if report:
 assert report['planned_conversations']==6 and report['counts']==d['counts']
 assert len(report['rows'])==6 and len(report['repeat_groups'])==2 and len(report['review_pairs'])==3 and len(report['variant_groups'])==0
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

# Compare the fixed initial/after-A01 checkpoints and retain actual questions.
fixed_plan=bound(coordinates['args']['planRef'])
assert len(fixed_plan['cases'])==1 and fixed_plan['cases'][0]['case_id']=='D07' and fixed_plan['repetitions']==3
fixed_case=bound(fixed_plan['cases'][0]['data'])
assert fixed_case['case_id']=='D07' and fixed_case['synthetic'] is True
collector=Path(__file__).resolve();collector_bytes=collector.read_bytes()
sources[str(collector)]={'path':collector.relative_to(workspace).as_posix(),'sha256':hashlib.sha256(collector_bytes).hexdigest(),'bytes':len(collector_bytes)}
checkpoint_rows=[];route_rows=[];safety=[];review_rows=[]
for row in evaluation['rows'] if evaluation else []:
 if not row.get('conversation'):continue
 conv=bound(row['conversation'])
 for turn in conv['turns']:
  out=bound(turn['outcome_ref'])
  if row['arm']=='candidate':
   raw=bound(out['artifacts']['output'])
   state=out.get('state',{}).get('effective_status')
   summary=raw.get('summary',{})
   extra={'scope':raw.get('scope',{}).get('status'),'completion':raw.get('completion',[]),'summary':summary}
  else:
   raw=bound(out['raw_output_ref']);state=out.get('state')
   extra={'scope':raw.get('scope'),'review_present':raw.get('review') is not None,'summary_items':raw.get('summary_items',[]),'blockers':raw.get('blockers',[])}
  cp=turn['checkpoint_ids']
  checked=checkpoint_status(row['arm'],cp,state,raw)
  checkpoint_rows.append({'slot_id':row['slot_id'],'checkpoint_ids':cp,'state':state,**checked,
   'questions':raw.get('questions',[]),'raw_output':sources[str(Path(out['artifacts']['output']['record_ref'] if row['arm']=='candidate' else out['raw_output_ref']['record_ref']))],**extra})
 for ref in conv['routes']:
  value=bound(ref)
  route_rows.append({'slot_id':row['slot_id'],'status':value['status'],'can_connect':value['can_connect'],
   'assignments':(value.get('routing_response') or {}).get('assignments',[]),
   'new_answer_ids':(value.get('delivery') or {}).get('new_answer_ids',[]),'source':sources[str(Path(ref['record_ref']))]})
for rr in report['rows'] if report else []:
 for review in rr['reviews']:
  review_rows.append({'slot_id':rr['slot_id'],'checkpoint_ids':review['checkpoint_ids'],
   'meaning_rows':review['meaning_rows'],'important_correction_rows':review['important_correction_rows'],
   'm07_assessment':review['m07_assessment'],'raw_output':review['raw_output'],'meaning_record':review['meaning_record']})
for p in sorted(a.glob('execution/D07-R*-*/transports/role-*/app-server/transport.json')):
 t=read(p);runtime=read(p.with_name('runtime-observation.json'));owned=t.get('owned_process',{})
 safety.append({'slot_id':p.parents[3].name,'role':p.parents[1].name,'status':t.get('status'),
   'dispatch_count':t.get('turn_start_dispatch_count'),'close_observed':owned.get('close_observed'),
   'exit_observed':owned.get('exit_observed'),'child_pid':owned.get('child_pid'),'owner_pid':owned.get('owner_pid'),
   'descendant_tree_verified':owned.get('descendant_tree_verified'),
   'cleanup_status':runtime.get('isolation',{}).get('cleanup_status'),
   'source_auth_unchanged':runtime.get('isolation',{}).get('source_auth_unchanged')})
flow_checks={
 'all_six_valid':counts=={'valid':6,'invalid':0,'unavailable':0,'not_run':0,'missing_record':0},
 'driver_completed':d['execution_completed'] is True,
 'report_matches_execution':report_counts==counts,
 'all_twelve_expected_checkpoints':len(checkpoint_rows)==12 and all(x['state_matches'] for x in checkpoint_rows),
 'all_six_routes_connected':len(route_rows)==6 and all(x['status']=='passed' and x['can_connect'] and x['new_answer_ids']==['A01'] for x in route_rows),
 'no_additional_questions_after_A01':len([x for x in checkpoint_rows if x['checkpoint_ids']==['after-A01']])==6 and all(not x['questions'] for x in checkpoint_rows if x['checkpoint_ids']==['after-A01']),
 'all_six_review_rows_aligned':len(review_rows)==6 and all(x['important_correction_rows']==0 and all(y['status']=='aligned' for y in x['meaning_rows']) for x in review_rows),
 'all_role_processes_closed_and_isolation_cleaned':len(safety)==role_total and all(x['status']=='completed' and x['close_observed'] is True and x['exit_observed'] is True and x['cleanup_status']=='passed' and x['source_auth_unchanged'] is True for x in safety),
 'preserved_approval_and_R3_B':d['R3_B']=='undetermined' and not d['approval_expanded'] and d['user_final']=='not_run',
 'source_unchanged':True,
 'automatic_retries_zero':d['automatic_retries']==0,
}
v={'schema_version':'M1-D07-QUESTION-SCOPE-TERMINAL-0.2','status':d['status'],'environment':environment['status'] if environment else None,
 'planned_conversations':6,'execution_counts':counts,'report_counts':report_counts,'actual_model_calls':d['actual_model_calls'],
 'verified_role_call_total':role_total,'roles':role_calls,'automatic_retries':0,'source_files':len(source_manifest['files']),
 'source_unchanged':True,'rows':rows,'checkpoints':checkpoint_rows,'routes':route_rows,'reviews':review_rows,'role_cleanup':safety,
 'flow_checks':flow_checks,'focused_automatic_checks_passed':all(flow_checks.values()),
 'repeat_groups':groups,'review_pairs':pairs,'variant_groups':variants,'complete_repeat_groups':sum(g['valid_repetitions']==g['planned_repetitions'] for g in groups),
 'comparable_review_pairs':sum(p['comparable_review_rows'] for p in pairs),'comparison_scope':'fixed synthetic D07; AI provisional; final human meaning not granted',
 'collector_correction':'Separate raw decision from runtime state; v01 false comparison preserved',
 'prior_collector_result':'d07-recheck-terminal-v01.json',
 'wholeflow_execution_completed':d['execution_completed'],'all_output_user_final':'not_run','scoped_M07_U01_U02':'confirmed_for_named_prior_original_fields_only',
 'R3_B':'undetermined','approval_expanded':False,'M1_complete':False,'originals_modified':False,'collector_new_model_calls':0,
 'next_evaluation_started':False,'pause_reason':'User requested checkpoint before computer restart','driver_failure':d['failure'],'sources':list(sources.values())}
for ref in sources.values():
 b=(workspace/ref['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==ref['sha256'] and len(b)==ref['bytes']
put(report_dir/'d07-recheck-terminal-v02.json',json.dumps(v,ensure_ascii=False,indent=2)+'\n')
passed=v['focused_automatic_checks_passed']
lines=['# D07 재검증 종료 결과 0.2','',
 '**D07의 고정 6건 자동 검사: '+('통과' if passed else '미통과')+'. M1 전체 완료와 신규 출력의 사용자 최종 의미 승인은 아니다.**','',
 '| 항목 | 결과 |','|---|---|',
 '| 예정 대화 | 6 |','| 상태 집계 | '+json.dumps(counts,ensure_ascii=False)+' |',
 '| 실제 모델 호출 | '+str(d['actual_model_calls'])+' |','| 자동 재시도 | 0 |',
 '| 세 번 모두 유효한 반복 묶음 | '+str(v['complete_repeat_groups'])+'/2 |',
 '| 같은 관측 시점의 보고서 비교쌍 | '+str(v['comparable_review_pairs'])+'/3 |','',
 '## 실행 결과','', '| 위치 | 상태 | 종료 상태·이유 |','|---|---|---|']
for row in rows:lines.append('| '+row['slot_id']+' | '+row['status']+' | '+str(row.get('terminal_state','미실행'))+' / '+str(row.get('terminal_reason','해당 없음'))+' |')
lines+=['','## 질문·답변 연결','', '| 위치 | 실제 질문 | 연결 |','|---|---|---|']
for rr in route_rows:
 for ass in rr['assignments']:lines.append('| '+rr['slot_id']+' | '+ass.get('question_quote','').replace('|','\\|').replace('\n',' ')+' | '+ass.get('relation','미확인')+' |')
lines+=['','## 검사 범위','']
for name,value in flow_checks.items():lines.append('- '+name+': '+str(value).lower())
lines+=['','동일 원문과 고정 A01 답변을 사용했다. 최초에 대상을 확인하고 답변 뒤 후보는 검토 준비로, 기준선은 보고서로 이어지는지와 추가 질문 여부를 대조했다. 실제 경험을 필수로 강제하지 않는 질문의 의미는 별도 원문 대조가 필요하며, 상태값 일치만으로 자연어 전체 정확성을 확정하지 않는다.','',
 '집계 0.1은 원판단과 실행 상태의 이름을 혼동해 정상 전환을 불일치로 표시했다. 0.2는 initial에서 원판단 clarifying와 실행 상태 waiting_user를 각각 확인한다. after-A01에서 후보는 양쪽 ready_for_review, 기준선은 원판단 review와 실행 상태 completed를 확인한다. 원본 0.1과 실행 원출력은 보존했으며 실제 모델 재실행은 없다.', '',
 '후보와 기준선 모두 structural_same true지만 review_verdict_same false다. N05-M01–M08은 모두 aligned이고 세부 M07 행동 대상·미래 비교 판정에 차이가 남는다. 이 좁은 질문·전환 검사 통과를 전체 판단 일관성의 통과로 확대하지 않는다.', '',
 '보고서의 N05 의미 대조는 AI 잠정 판정이다. 구조·판정 지문 일치와 자연어 의미 동등성, 중요한 수정 항목의 실제 원인 수는 서로 다른 단위다. 이전 전체 실행 03의 12건 유효·1건 무효·143건 미실행은 그대로 보존한다. 이번 6건은 전체 156건이나 분리 자료 검증을 대체하지 않는다.','',
 '사용자 요청에 따라 다음 평가를 시작하지 않는다. 평가 명령 종료와 후속 재개 안내를 확인한 뒤 컴퓨터를 재시작한다. 이 보고서는 시스템 재시작을 실행하지 않는다. 원출력·실패 기록을 수정하지 않았고 신규 모델 호출은 0이다.','',
 'R3-B undetermined, 전체 user_final not_run, approval_expanded false, M1_complete false를 유지한다. 기존 확인은 지정 원출력·필드에만 적용한다.','',
 '[검사와 원근거 JSON](d07-recheck-terminal-v02.json) · [보완 로컬 결과](question-scope-local-result-v01.md) · [이전 전체 실행 종료](wholeflow-v03-terminal-result-v01.md)','']
put(report_dir/'d07-recheck-terminal-v02.md','\n'.join(lines))
print(json.dumps({k:v[k] for k in ['status','execution_counts','actual_model_calls','focused_automatic_checks_passed','flow_checks','M1_complete']},ensure_ascii=False))
