"""Index original AI checker rows after termination; no new meaning adjudication."""
from pathlib import Path
from collections import Counter
import hashlib
import json

H=Path(__file__).resolve().parent
W=H.parents[2]
def sha(raw):return hashlib.sha256(raw).hexdigest()
def descriptor(p):
    raw=p.read_bytes()
    return {'path':p.relative_to(W).as_posix(),'sha256':sha(raw),'bytes':len(raw)}
result_path=H/'terminal-result-v01.json'
r=json.loads(result_path.read_text(encoding='utf-8'))
assert r['status'].startswith('closed_') and r['M1_complete'] is False
slots={s['slot']:s for s in r['actual_slots']}
counts={};candidates=[];outputs=[];unreadable=[]
def walk(v,pointer=''):
    if isinstance(v,dict):
        if 'check_id' in v and 'status' in v:yield pointer,v['check_id'],v['status'],v
        elif 'criterion_id' in v and 'ai_result' in v:yield pointer,v['criterion_id'],v['ai_result'],v
        for k,x in v.items():yield from walk(x,pointer+'/'+str(k).replace('~','~0').replace('/','~1'))
    elif isinstance(v,list):
        for i,x in enumerate(v):yield from walk(x,pointer+'/'+str(i))
for role in r['roles']:
    if not role['role'].endswith('_meaning') or role['status']!='completed' or role['output_present'] is not True:continue
    wire_path=W/role['transport']['path'];wire_raw=wire_path.read_bytes()
    assert sha(wire_raw)==role['transport']['sha256'] and len(wire_raw)==role['transport']['bytes']
    wire=json.loads(wire_raw)
    output_path=wire_path.parent/'output.raw.json';raw=output_path.read_bytes()
    assert sha(raw)==wire['output_sha256']
    output_ref=descriptor(output_path);outputs.append(output_ref)
    try:value=json.loads(raw)
    except (json.JSONDecodeError,UnicodeDecodeError) as e:
        unreadable.append({'slot':role['slot'],'role':role['role'],'role_index':role['index'],'output':output_ref,'kind':'meaning_output_not_parseable_json','error_type':type(e).__name__})
        continue
    for pointer,check_id,status,row in walk(value):
        family=role['role'];counts.setdefault(family,Counter())[status]+=1
        if status in ['aligned','provisionally_aligned','not_applicable']:continue
        candidates.append({'slot':role['slot'],'arm':role['arm'],'role':family,'role_index':role['index'],
            'slot_observation_status':slots[role['slot']]['status'],'slot_quality_status':slots[role['slot']]['quality_status'],
            'check_id':check_id,'original_status':status,'pointer':pointer,'original_row':row,'output':output_ref,
            'transport':role['transport'],'new_meaning_adjudication':False,'user_confirmation_expanded':False})
v={'schema_version':'M1-ORIGINAL-MEANING-REVIEW-INDEX-0.1','status':'indexed_original_checker_rows',
   'terminal_source':descriptor(result_path),'checker_outputs_read':len(outputs),'counts_by_checker_role':{k:dict(v) for k,v in counts.items()},
   'rows_requiring_source_comparison':candidates,'output_refs':outputs,'unreadable_outputs':unreadable,'intermediate_and_final_rows_not_combined_as_accuracy':True,
   'completed_transport_does_not_imply_accepted_meaning':True,'new_model_calls':0,'new_meaning_adjudication':False,
   'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
def put(p,s):
    with p.open('x',encoding='utf-8',newline='\n') as f:f.write(s)
put(H/'meaning-review-candidates-v01.json',json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def esc(x):return str(x).replace('|','\\|').replace('\n',' ')
md='''# 실제 의미 검사에서 추가 대조가 필요한 행

[결과 보고서](RESULT.md) · [원 판정과 근거 위치](meaning-review-candidates-v01.json)

종료된 시험의 실제 AI 검사에서 `aligned`·`provisionally_aligned`·`not_applicable` 이외의 판정 행만 추렸다. 이 목록 자체가 오류 확정이나 사용자 의미 승인은 아니다. 중간 F01 검사와 최종 N05·기준선 검사는 분리하며, 전송 완료만으로 검사 유효성을 인정하지 않는다. `undetermined`가 허용된 미확정인지 새로운 누락인지는 해당 원문과 규칙을 대조해야 한다.

| 항목 | 검사 역할·호출 | 기준 | 원 판정 | 대화 관측 | 원 검사 이유 |
|---|---|---|---|---|---|
'''
for x in candidates:
    md+='| '+' | '.join(esc(z) for z in [x['slot'],x['role']+' #'+str(x['role_index']),x['check_id'],x['original_status'],x['slot_observation_status'],x['original_row'].get('reason','원 JSON 참조')])+' |\n'
if not candidates:md+='| 해당 판정 행 없음 | — | — | — | — | 원문에 대한 정확성이 최종 승인됐다는 뜻은 아님 |\n'
if unreadable:
    md+='\nJSON 판독 불가로 의미 행 대조에서 제외한 원출력:\n\n'
    for x in unreadable:md+=f'- {x["slot"]} / {x["role"]} #{x["role_index"]}: {x["kind"]}. 원본과 해시는 JSON 목록에 보존.\n'
md+='\nR3-B 미확정·기존 승인 범위·원출력·원판정을 유지한다. 이 목록을 근거로 실패 역할을 재호출하거나 판정을 덮어쓰지 않는다.\n'
put(H/'meaning-review-candidates-v01.md',md)
print(json.dumps({'outputs':len(outputs),'candidate_rows':len(candidates),'unreadable_outputs':len(unreadable),'counts_by_role':v['counts_by_checker_role'],'new_model_calls':0}))
