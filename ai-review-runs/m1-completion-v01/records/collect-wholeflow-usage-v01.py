from pathlib import Path
import hashlib,json,math

here=Path(__file__).resolve().parent;report=here.parent;workspace=report.parents[1]
r=workspace/'ai-review-implementations/m1-integration-v01/records/m1-v01'
sources={};rows=[];attempts=[];issues=[]
token_fields=['input_tokens','cached_input_tokens','output_tokens','reasoning_output_tokens','total_tokens']
def read(p):
 b=p.read_bytes();sources[str(p)]={'path':p.relative_to(workspace).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
 return json.loads(b)
def bound(ref):
 p=Path(ref['record_ref']);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==ref['sha256'] and len(b)==ref['bytes'];return read(p)
def numeric(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) and v>=0
def put(p,s):
 with p.open('x',encoding='utf-8',newline='\n') as f:f.write(s)

# A final usage report cannot be issued while the current evaluation is running.
assert (r/'wholeflow-actual-v03/driver-summary.json').is_file()
for version in ['v01','v02','v03']:
 a=r/('wholeflow-actual-'+version);d=read(a/'driver-summary.json');complete=True;start=len(rows)
 assert d['automatic_retries']==0 and d['M1_complete'] is False and d['approval_expanded'] is False
 e=a/'execution'
 if e.exists():
  for slot in sorted(p for p in e.iterdir() if p.is_dir() and p.name!='records'):
   folder=slot/'transports/records';finals=sorted(folder.glob('*transport-factory-result.json')) if folder.exists() else []
   assert len(finals)<=1
   if finals:
    factory=read(finals[0]);assert factory['execution_mode']=='live';roles=factory['roles']
   else:
    complete=False;issues.append({'attempt':version,'slot_id':slot.name,'issue':'missing_factory_terminal_receipt'})
    roles=[read(p) for p in sorted(folder.glob('*role-final.json'))] if folder.exists() else []
   assert len({x['index'] for x in roles})==len(roles)
   for role in roles:
    row={'attempt':version,'slot_id':slot.name,'role':role['role'],'arm':role['arm'],'index':role['index'],
     'invoked':role['invoked'],'status':role['status'],'actual_model_calls':role['actual_model_calls'],
     'usage':{k:None for k in token_fields},'role_elapsed_ms':None,'reported_processing_elapsed_ms':None,
     'measured_charge':None,'charge_unavailable_reason':'No verified per-inference measured charge',
     'usage_unavailable_reason':None,'token_total_relation':'unavailable'}
    if role.get('transport_record'):
     wire=bound(role['transport_record']);assert wire['actual_model_calls']==role['actual_model_calls']
     assert wire['automatic_retries']==0
     usage=wire.get('usage') or {}
     for k in token_fields:
      value=usage.get(k)
      if value is not None:assert isinstance(value,int) and not isinstance(value,bool) and value>=0
      row['usage'][k]=value
     row['role_elapsed_ms']=wire.get('elapsed_ms') if numeric(wire.get('elapsed_ms')) else None
     row['reported_processing_elapsed_ms']=usage.get('elapsed_ms') if numeric(usage.get('elapsed_ms')) else None
     row['charge_unavailable_reason']=usage.get('cost_unavailable_reason') or 'Measured charge/currency not established by this collector'
     row['usage_unavailable_reason']=usage.get('usage_unavailable_reason')
     row['transport_source']=sources[str(Path(role['transport_record']['record_ref']))]
     if all(row['usage'][k] is not None for k in ['input_tokens','output_tokens','total_tokens']):
      row['token_total_relation']='matched' if row['usage']['input_tokens']+row['usage']['output_tokens']==row['usage']['total_tokens'] else 'mismatch_preserved'
      if row['token_total_relation']!='matched':issues.append({'attempt':version,'slot_id':slot.name,'role_index':role['index'],'issue':'provider_token_total_relation_mismatch'})
    elif role['invoked']:
     complete=False;row['usage_unavailable_reason']='invoked_without_bound_transport';issues.append({'attempt':version,'slot_id':slot.name,'role_index':role['index'],'issue':'missing_transport'})
    rows.append(row)
 attempt_rows=rows[start:]
 calls=sum(x['actual_model_calls'] for x in attempt_rows) if complete and all(numeric(x['actual_model_calls']) for x in attempt_rows) else None
 if calls is not None and d['actual_model_calls'] is not None:assert calls==d['actual_model_calls']
 attempts.append({'attempt':version,'status':d['status'],'driver_model_calls':d['actual_model_calls'],'observed_role_model_calls':calls,'role_evidence_complete':complete})

def aggregate(selected,complete):
 actual=[x for x in selected if x['actual_model_calls'] is None or x['actual_model_calls']>0]
 unknown_calls=any(x['actual_model_calls'] is None for x in selected)
 totals={}
 for field in token_fields:
  known=[x['usage'][field] for x in actual if x['usage'][field] is not None]
  totals[field]={'observed_subtotal':sum(known),'observed_roles':len(known),'expected_roles':len(actual),
   'complete_total':sum(known) if complete and not unknown_calls and len(known)==len(actual) else None}
 return {'roles':len(selected),'model_calls':sum(x['actual_model_calls'] for x in selected) if complete and not unknown_calls else None,
  'tokens':totals,'observed_role_elapsed_ms':sum(x['role_elapsed_ms'] for x in selected if x['role_elapsed_ms'] is not None),
  'observed_reported_processing_ms':sum(x['reported_processing_elapsed_ms'] for x in selected if x['reported_processing_elapsed_ms'] is not None),
  'measured_charge':None,'charge_reason':'The observed App Server records do not establish measured per-inference charges with currency; no tariff estimate was added.'}
groups={}
for attempt in attempts:
 for arm in ['candidate','baseline']:
  chosen=[x for x in rows if x['attempt']==attempt['attempt'] and x['arm']==arm]
  groups[attempt['attempt']+'-'+arm]=aggregate(chosen,attempt['role_evidence_complete'])
v={'schema_version':'M1-WHOLEFLOW-USAGE-0.1','scope':'wholeflow actual attempts v01-v03 only; historical S08 and all earlier project evaluations excluded',
 'mode':'record_only','attempts':attempts,'groups':groups,'total':aggregate(rows,all(x['role_evidence_complete'] for x in attempts)),
 'roles':rows,'issues':issues,'cached_and_reasoning_tokens_are_subsets_not_additions':True,
 'elapsed_scope':'Observed sums of role wrapper elapsed_ms and provider processing elapsed_ms; neither is total wall time or user waiting time.',
 'actual_call_scope':'Recorded turn/start dispatch observations; not an independent backend billing audit.',
 'quality_or_completion_decision_changed':False,'new_model_calls':0,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False,'sources':list(sources.values())}
for ref in sources.values():assert hashlib.sha256((workspace/ref['path']).read_bytes()).hexdigest()==ref['sha256']
put(report/'wholeflow-usage-v01.json',json.dumps(v,ensure_ascii=False,indent=2)+'\n')
lines=['# 전체 대화 실행 01–03 사용량 기록 0.1','','**사용량 기록이며 품질 통과나 M1 완료 판정이 아니다. 실패 실행을 포함하고 관측 불가는 null로 남겼다.**','',
 '| 실행·비교군 | 관측 호출 | 입력 토큰 | 출력 토큰 | 합계 토큰 |','|---|---|---|---|---|']
for key,g in groups.items():lines.append('| '+key+' | '+str(g['model_calls'])+' | '+' | '.join(str(g['tokens'][k]['complete_total']) for k in ['input_tokens','output_tokens','total_tokens'])+' |')
lines+=['','cached_input_tokens와 reasoning_output_tokens는 각각 입력·출력의 부분 수치이므로 합계에 다시 더하지 않는다. 토큰 관계가 어긋나면 원값과 문제 표시를 보존한다. 부분 합계와 모든 역할을 확인한 합계도 JSON에서 구분한다.','',
 '실행 01의 모델 호출 전 환경 실패와 실행 02의 실패 호출을 포함했다. 이 문서의 범위는 전체 대화 실행 01–03이며 이전 S08 또는 프로젝트 전체 비용 합계가 아니다. 실제 요금이 제공되지 않아 금액이나 절감률을 추정하지 않았다.','',
 '역할별 경과 시간의 합과 제공자가 반환한 처리 시간은 전체 벽시계 시간이나 사용자 답변 대기 시간이 아니다. 질문 생성·의미 대조·답변 연결·보고서 생성의 역할별 원관측을 보존한다. 실제 호출 수는 turn/start 전송 관측 기준이며 독립 청구 감사가 아니다.','',
 '질문·호출·비용·전체 시간 상한을 새로 추가하거나 품질 기준을 바꾸지 않았다. R3-B 미확정과 사용자 확인 범위를 유지한다.','',
 '[역할별 관측·부분 합계·원근거](wholeflow-usage-v01.json)','']
put(report/'wholeflow-usage-v01.md','\n'.join(lines))
print(json.dumps({'attempts':len(attempts),'roles':len(rows),'model_calls':v['total']['model_calls'],'issues':len(issues),'M1_complete':False}))
