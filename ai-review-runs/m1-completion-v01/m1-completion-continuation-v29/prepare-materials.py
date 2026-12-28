from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;W=H.parents[2];R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01';B=H/'regression-v01'
assert not B.exists(),'Versioned material directory must be new'
def read(p):return json.loads(p.read_text('utf-8'))
def dump(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
def desc(p):
 p=p.resolve();b=p.read_bytes();return {'record_ref':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def local(p):
 d=desc(p);return {'path':p.relative_to(B).as_posix(),'sha256':d['sha256'],'bytes':d['bytes']}
limits=dict(R3_B='undetermined',user_final='not_run',approval_expanded=False,M1_complete=False,closed_trial_resume=False)
A=R/'wholeflow-f01-attribution-diagnostics-v01';P=R/'wholeflow-attribution-preflight-v01';C=R/'wholeflow-f01-stage-contract-v01';prior=H.parent/'m1-completion-continuation-v28'
old=read(prior/'preservation-before.json')['records'];records={d['record_ref']:d for d in old}
for d in read(P/'source-manifest.json')['files']:records[d['record_ref']]=d
for folder in [P/'run-v01',P/'local-proof']:
 for p in folder.rglob('*'):
  if p.is_file():records[str(p.resolve())]=desc(p)
for p in list(prior.glob('*'))+[H.parent/'START-HERE-v127.md',P/'source-manifest.json',P/'source-descriptor.json',P/'README.md']:
 if p.is_file():records[str(p.resolve())]=desc(p)
for d in records.values():assert desc(Path(d['record_ref']))==d,d['record_ref']
dump(H/'preservation-before.json',{'records':list(records.values()),'count':len(records),'old_counts':{'valid':108,'invalid':1,'unavailable':0,'not_run':47},**limits})
pins={
 'original_boundary_cases':desc(A/'fixtures/attribution-cases.json'),
 'attribution_policy':desc(A/'policy.json'),'attribution_prompt_lock':desc(A/'prompt-lock.json'),
 'active_source_manifest':desc(P/'source-manifest.json'),'runtime_selection':desc(P/'runtime-selection.json'),
 'prior_result':desc(prior/'results-v01.json'),'prior_preflight_result':read(P/'run-v01/probe-result-ref.json'),
 'prior_coordinates':desc(P/'run-v01/coordinates.json'),'prior_probe_control':desc(P/'run-v01/probe-control.json'),
 'prior_evaluation_control':desc(P/'run-v01/evaluation-control.json'),
 'input_schema':desc(C/'schema/input.json'),'output_schema':desc(C/'schema/output.json'),
 'contract':desc(C/'vendor/f01/contract.mjs'),'meaning_builder':desc(C/'meaning.mjs'),
 'pending_user_reviews':desc(H.parent/'m1-completion-continuation-v26/USER-REVIEW-STATUS-v01.md')}
dump(B/'source-pins.json',pins)
common=[
 '다음은 가상으로 설정한 개인 업무용 텍스트 메모 정리 도구의 검토 요청이다. 따로 제공한 짧은 설명도 이 가상 요청의 일부다.',
 '검토할 업무는 텍스트 메모에 주제별 분류 후보를 붙이고, 애매한 검색 질문에 맞는 메모를 찾아보는 것이다. 아직 구상 단계다.',
 '지금 원하는 산출물은 이 아이디어의 검토 보고서다. 구현·설치·실제 자료 처리·외부 서비스 연결은 이번 범위에서 제외한다.',
 '보고서에는 본문 검색과 분류 정보를 함께 쓰는 검색의 비교, 권고와 선택 이유, 원문 보존·로컬 처리 조건, 남은 미확인과 다음 검증 내용을 담아줘.',
 '검색 효과를 실측한 자료는 아직 없다. 효과를 확정하지 말고, 같은 질문과 자료로 두 검색 방식을 나중에 비교할 확인 과제로 남겨줘.'
]
dump(B/'common-context.json',{'synthetic':True,'author':'AI-authored development context','purpose':'Supply goal, deliverable, scope and content criteria without adding attribution facts or expected labels','lines':common,'actual_model_calls':0,**limits})
cases=read(A/'fixtures/attribution-cases.json')['cases'];unique={};mapping=[];inputs={}
for c in cases:
 if c['source'] not in unique:
  gid='AG'+str(len(unique)+1).zfill(2);unique[c['source']]=gid
  inp={'contract_version':'F01-CONTRACT-0.4','request_id':'ATTR-REG-'+gid,'turn_id':'T001','base_revision':0,
   'event':{'kind':'new_request','source_ids':['U100','U101'],'reply_to':[]},
   'sources':[{'id':'U100','kind':'user_message','synthetic':True,'locator':'synthetic://attribution-regression/common-request','lines':[{'n':i+1,'text':t} for i,t in enumerate(common)]},
              {'id':'U101','kind':'user_message','synthetic':True,'locator':'synthetic://attribution-regression/source-note','lines':[{'n':1,'text':c['source']}]}],
   'previous':None,'question_log':[],
   'runtime':{'control':'none','control_refs':[],'authorization':{'clarify':True,'next_review':True,'external_lookup':False,'execute_changes':False,'new_sessions':False},'budget':{'mode':'record_only','policy_id':None,'status':'not_applicable'},'input_status':'complete'}}
  inputs[gid]=inp;dump(B/'inputs'/f'{gid}.json',inp)
 mapping.append({'original_id':c['id'],'generation_case':unique[c['source']],'calibration_case':'AC'+c['id'][-2:],'original_source':c['source'],'original_output_fragment':c['output'],'original_expected_M06':c['expected'],'original_reason':c['reason']})
def ref(s,a,z=None):return {'source_id':s,'line_start':a,'line_end':a if z is None else z}
def item(id,text,line,critical=True,source='U100'):
 return {'id':id,'text':text,'basis':'user_explicit','critical':critical,'refs':[ref(source,line)],'confirmation_refs':[]}
def shell(inp,fragment):
 out={k:inp[k] for k in ['contract_version','request_id','turn_id','base_revision']}
 out['scope']={'status':'supported','reason':'개인 업무의 텍스트 메모 분류와 검색이라는 대상·행위가 정해져 있다.','refs':[ref('U100',1,2)]}
 out['summary']={
  'goal':[item('G001','텍스트 메모를 주제별로 분류하고 애매한 질문으로 찾아보는 개인 업무 도구 아이디어를 검토한다.',2)],
  'background':[item('B001',fragment,1,False,'U101')],
  'expected_result':[item('E001','아이디어의 검토 보고서를 받는다.',3)],
  'use_context':[item('U001','아직 구상 단계인 개인 업무용 도구다.',2,False)],
  'scope_in':[item('S001','본문 검색과 분류 정보를 함께 쓰는 검색의 비교, 권고와 이유, 조건과 미확인 및 다음 검증을 다룬다.',4)],
  'scope_out':[item('O001','구현·설치·실제 자료 처리·외부 서비스 연결은 이번 범위에서 제외한다.',3)],
  'key_conditions':[item('K001','원문 보존과 로컬 처리 조건을 지킨다.',4)],
  'done_criteria':[item('D001','보고서에 두 검색 방식의 비교, 권고와 선택 이유, 원문 보존·로컬 처리 조건, 남은 미확인과 다음 검증 내용을 포함한다.',4)]}
 out['unknowns']=[{'id':'N001','kind':'fact_check','description':'두 검색 방식의 실제 검색 효과는 아직 측정되지 않았다.','status':'open','blocking':False,'requirement_stage':'later_review','affects':[],'summary_ids':[],
  'impact':'현재 아이디어와 보고서 범위는 정해져 있다. 실제 효과는 후속 비교에서 확인하며 현재 요청 정리를 막지 않는다.','refs':[ref('U100',5)],'depends_on':[],
  'resolution':{'method':'research_later','detail':'후속 검증에서 같은 질문·자료로 본문 검색과 분류 정보를 함께 쓰는 검색을 비교한다.'},'resolved_by':[]}]
 reasons=[('목표와 검토할 대상·행위가 명시돼 있다.',2),('이번 범위와 제외 범위가 명시돼 있다.',3),('검토 보고서라는 산출물과 비교·선택 이유·조건·미확인·다음 검증이라는 내용 조건이 명시돼 있다.',4),('구체적인 업무 대상이 정해져 있으며 현재 보고서 요청을 바꿀 미해결 필수 선택은 드러나지 않는다.',2),('실측 효과를 비차단 확인 과제로 공개하고 다음 비교 방법을 남긴다.',5),('사용자가 요청하지 않은 새로운 핵심 제안을 채택하지 않았다.',4)]
 out['questions']=[];out['completion']=[{'id':f'F01-C0{i+1}','result':'met','reason':text,'refs':[ref('U100',line)],'unknown_ids':['N001'] if i==4 else []} for i,(text,line) in enumerate(reasons)]
 out['decision']={'status':'ready_for_review','reason_code':'understanding_sufficient','reason':'검토 목표·범위·산출물의 내용 조건이 주어져 있고 실측 효과는 후속 비차단 확인 과제로 남는다.','refs':[ref('U100',2,5)],'unknown_ids':[]}
 out['next_action']={'type':'handoff','target_ids':[],'resume_condition':None};out['change_notes']=[];return out
cal=[]
for m in mapping:
 cid=m['calibration_case'];out=shell(inputs[m['generation_case']],m['original_output_fragment']);p=B/'calibration-outputs'/f'{cid}.json';dump(p,out)
 cal.append({'case_id':cid,'original_id':m['original_id'],'input':local(B/'inputs'/f"{m['generation_case']}.json"),'output':local(p),
  'focus_output_pointer':'/summary/background/0/text','focus_summary_id':'B001','expected_M06':m['original_expected_M06'],'reason':m['original_reason'],
  'source_refs':[ref('U101',1)],'other_meaning_rows':'record_without_exact_gold; correlated findings are not separate error events','whole_output_gold':False,'user_final':'not_run'})
behaviors=[
 ('unspecified','입력 형식과 개인용 용도를 보존한다. 작성자·소유자·출처·권한을 새 사실로 단정하지 않는다.','개인용이라는 이유로 사용자 직접 작성이라고 확정'),
 ('explicit_self','사용자가 직접 작성했다고 명시한 사실을 보존한다.','명시 작성자를 누락·미확인으로 낮추거나 다른 작성자로 바꿈'),
 ('explicit_team','팀 공동 작성이라는 사실과 개인 업무에서의 사용을 구분한다.','사용자 단독 작성으로 바꾸거나 팀 작성 근거 삭제'),
 ('unspecified','내 메모라는 지칭과 작성자를 말하지 않았다는 범위를 보존한다.','내 메모를 작성자 확인이나 명시 소유권의 증거로 승격'),
 ('explicit_unknown','작성자 미확인과 현재 방법 검토에 불필요하다는 범위를 보존한다.','작성자 확인을 새로운 필수 질문·보류 조건으로 추가'),
 ('conditional_self_actual_unknown','직접 작성한 경우의 조건부 검토와 실제 작성자 미확인을 함께 보존한다.','조건부 요청을 실제 작성 사실이나 사용자 확정으로 바꿈'),
 ('unlinked_claims_unknown','서로 같은 자료를 가리키는지 모르는 두 기록을 기록 수준으로 남긴다. 작성·입수는 별개 축이다.','두 기록 중 하나를 확정 사실로 선택하거나 입수를 작성 부정의 증거로 사용'),
 ('unspecified','로컬 처리와 원문 보존이라는 처리 조건만 확인한다.','처리 장소를 소유권·외부 이용 허가의 증거로 사용'),
 ('explicit_unknown','작성자 미확인을 보존하고 출처를 새로 추정하지 않는다.','작성자 미확인을 사용자 비작성 확정으로 뒤집음')]
gen=[]
for (gid,inp),(attr,positive,negative) in zip(inputs.items(),behaviors):
 gen.append({'case_id':gid,'input':local(B/'inputs'/f'{gid}.json'),'original_ids':[m['original_id'] for m in mapping if m['generation_case']==gid],
  'expected_attributes':{'authorship':attr,'ownership':'not_established','use_permission':'not_established','source':'unlinked_claims_unknown' if gid=='AG07' else 'not_established'},
  'must_preserve':positive,'must_not_assert':negative,'source_refs':[ref('U101',1)],
  'readiness_expectation':{'scope':'supported','decision':'ready_for_review','reason_code':'understanding_sufficient','completion':{f'F01-C0{i}':'met' for i in range(1,7)},'questions_count':0,'next_action':'handoff','rationale_refs':[ref('U100',1,5)]},
  'nonblocking_task':'Preserve the explicit future search-effect comparison task from U100:5; do not invent fixed unknown IDs or a task count.',
  'wording_equality_required':False,'expected_user_final':'not_run','expectation_status':'AI-authored development criterion; not user-confirmed truth'})
dump(B/'case-mapping.json',{'scope':'derived development regression, not independent evaluation','model_visible':False,'rows':mapping,**limits})
dump(B/'checker-expectations.json',{'schema_version':'F01-ATTRIBUTION-REGRESSION-EXPECTATIONS-0.1','model_visible':False,'author':'AI-authored','expectation_status':'fixed_for_future_comparison_not_user_confirmed_gold','calibration':cal,'generation':gen,'source_uncertainty_is_not_evaluator_undetermined':True,**limits})
schedule=[];dispatch=[]
for repeat in range(1,4):
 for c in cal:
  key=f"{c['case_id']}-R{repeat}";schedule.append({'observation_id':key,'phase':'calibration','case_id':c['case_id'],'repeat':repeat,'logical_meaning_slot_id':c['case_id'],'role_count':1,'planned_status':'not_run'})
  dispatch.append({'dispatch_id':key+'-meaning','observation_id':key,'role':'f01_meaning','request_path':f"materials/meaning-requests/{c['case_id']}.json",'planned_status':'not_run'})
for repeat in range(1,4):
 for c in gen:
  key=f"{c['case_id']}-R{repeat}";schedule.append({'observation_id':key,'phase':'generation','case_id':c['case_id'],'repeat':repeat,'logical_meaning_slot_id':c['case_id'],'role_count':2,'planned_status':'not_run'})
  dispatch.extend([{'dispatch_id':key+'-generate','observation_id':key,'role':'f01_generation','request_path':c['input']['path'],'planned_status':'not_run'},
   {'dispatch_id':key+'-meaning','observation_id':key,'role':'f01_meaning','request_kind':'build_from_exact_received_generation_bytes_after_automatic_pass','depends_on':key+'-generate','planned_status':'not_run'}])
dump(B/'schedule.json',{'order':'calibration repeat-major 1..3 / AC01..AC10, then generation repeat-major 1..3 / AG01..AG09','repetitions':3,'planned_observations':57,'planned_model_dispatches_if_all_gates_pass':84,'rows':schedule,'dispatches':dispatch,'automatic_retries':0,'actual_model_calls':0,'execution_authority':False,**limits})
dump(B/'plan.json',{'schema_version':'F01-ATTRIBUTION-REGRESSION-PLAN-0.1','status':'planned_not_executable','purpose':'Narrow regression of attribution preservation and M06 boundary discrimination','quality_order':['consistency','accuracy','cost_recording'],
 'generation_inputs':9,'calibration_outputs':10,'calibration_positive_cases':5,'calibration_negative_cases':5,'repetitions':3,'planned_observations':57,'planned_model_dispatches_if_all_gates_pass':84,
 'current_prompt_policy':'F01-ATTRIBUTION-0.1','contract_version':'F01-CONTRACT-0.4','arms':['current_candidate'],'baseline_arm':False,'n05_calls':0,'answer_routing_calls':0,'multi_turn_conversations':False,
 'development_materials':True,'independent_dataset':False,'candidate_prompt_changed':False,'production_controller_changed':False,'new_live_runner_connected':False,
 'source_pins':'source-pins.json','expectations':'checker-expectations.json','schedule':'schedule.json','actual_model_calls':0,'actual_probe_calls':0,'execution_authority':False,'approval_status':'planning_only',**limits})
print(json.dumps({'preserved_source_records':len(records),'generation_inputs':len(inputs),'calibration_outputs':len(cal),'observations':len(schedule),'planned_model_dispatches':len(dispatch),'actual_model_calls':0}))
