"""Create an isolated copy after the red test; never modify old implementations."""
from pathlib import Path
import copy,json
H=Path(__file__).resolve().parent;W=H.parents[2];R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01'
I=R/'wholeflow-f01-stage-contract-v01';old=R/'general-m07-candidate-proposal-v02/candidate'
def put(p,text):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8',newline='\n') as f:f.write(text)
def replace(text,before,after):
 assert text.count(before)==1,(before,text.count(before));return text.replace(before,after)
for source in sorted((old/'vendor/f01').glob('*.mjs')):
 text=source.read_text(encoding='utf-8')
 if source.name=='contract.mjs':
  text="import {STAGE_POLICY,STAGE_VALUES,unknownStageErrors,c03StageErrors} from '../../stage-policy.mjs';\n"+text
  text=replace(text,"export const CONTRACT_VERSION = 'F01-CONTRACT-0.3';","export const CONTRACT_VERSION = STAGE_POLICY.contract_version;")
  text=replace(text,"const Unknown = { id:","const Unknown = { requirement_stage: enumeration(...STAGE_VALUES), id:")
  text=replace(text,"if (!u.affects.length) v02.push(`${u.id}: affects empty`);","v02.push(...unknownStageErrors(u, output.summary));")
  text=replace(text,"['blocking', 'kind', 'affects', 'summary_ids', 'depends_on']","['blocking', 'kind', 'affects', 'summary_ids', 'depends_on', 'requirement_stage']")
  text=replace(text,'const v06 = [];','const v06 = c03StageErrors(output);')
 if source.name=='display.mjs':
  text="import {stageLabel} from '../../stage-policy.mjs';\n"+text
  text=replace(text,'`미확인(필수): ${line(unknown.description)}','`미확인(필수·${stageLabel(unknown.requirement_stage)}): ${line(unknown.description)}')
 if source.name=='handoff.mjs':
  text="import {STAGE_POLICY,stageLabel} from '../../stage-policy.mjs';\n"+text
  text=replace(text,'`확인 과제 ${line(u.id)} (비차단·미확인):','`확인 과제 ${line(u.id)} (비차단·미확인·${stageLabel(u.requirement_stage)}):')
  text=replace(text,"return {schema_version:'F01-HANDOFF-0.1',eligible,","return {schema_version:'F01-HANDOFF-0.2',contract_version:STAGE_POLICY.contract_version,requirement_stage_policy:STAGE_POLICY.policy_id,eligible,")
 if source.name=='review-record.mjs':
  text="import {assertStageReviewRequest} from '../../stage-policy.mjs';\n"+text
  text=replace(text,'export function validateReview(request,response) {','export function validateReview(request,response) {\n  if(request.phase===\'semantic\')assertStageReviewRequest(request);')
 put(I/'vendor/f01'/source.name,text)
put(I/'vendor/basis/f01-rules-v07.json',(old/'vendor/basis/f01-rules-v07.json').read_text(encoding='utf-8'))
base=json.loads((old/'schema/contract.json').read_text(encoding='utf-8'))['definitions']
defs={k:copy.deepcopy(base[k]) for k in ['OldRef','F01SummaryItem','F01Unknown','F01Source','F01Output']}
policy=json.loads((I/'stage-policy.json').read_text(encoding='utf-8'));version=policy['contract_version']
unknown=defs['F01Unknown'];unknown['properties']['requirement_stage']={'enum':list(policy['stages'])};unknown['required'].append('requirement_stage')
unknown['allOf']=[
 {'if':{'properties':{'requirement_stage':{'const':'current_result'}},'required':['requirement_stage']},'then':{'properties':{'affects':{'minItems':1}}}},
 {'if':{'properties':{'requirement_stage':{'const':'later_review'},'affects':{'const':[]}},'required':['requirement_stage','affects']},'then':{'properties':{'summary_ids':{'const':[]},'refs':{'minItems':1}}}},
]
defs['F01Output']['properties']['contract_version']={'const':version}
text={'type':'string','minLength':1,'pattern':'\\S'};string={'type':'string'};integer={'type':'integer','minimum':0};positive={'type':'integer','minimum':1}
def obj(properties):return {'type':'object','properties':properties,'required':list(properties),'additionalProperties':False}
def arr(items):return {'type':'array','items':items,'minItems':0}
def enum(*values):return {'enum':list(values)}
def nullable(value):return {'anyOf':[value,{'type':'null'}]}
refs=arr({'$ref':'#/definitions/OldRef'});states=base['F01Output']['properties']['decision']['properties']['status']
runtime=obj({'control':enum('none','pause','cancel'),'control_refs':refs,'authorization':obj({k:{'type':'boolean'} for k in ['clarify','next_review','external_lookup','execute_changes','new_sessions']}),
 'budget':obj({'mode':enum('record_only','enforced'),'policy_id':nullable(text),'status':enum('not_applicable','available','exhausted','unconfigured','required_cap_unobservable')}),'input_status':enum('complete','missing','over_limit')})
defs['F01Input']=obj({'contract_version':{'const':version},'request_id':text,'turn_id':text,'base_revision':integer,
 'event':obj({'kind':enum('new_request','user_reply','user_change','resume','no_new_input'),'source_ids':arr(text),'reply_to':arr(text)}),
 'sources':arr({'$ref':'#/definitions/F01Source'}),'previous':nullable(obj({'revision':positive,'effective_status':states,'accepted_output':{'$ref':'#/definitions/F01Output'}})),
 'question_log':arr(obj({'id':{'type':'string','pattern':'^Q[0-9]+$'},'unknown_ids':arr(text),'text':text,'delivery':enum('sent','not_sent'),'answer_refs':refs})),'runtime':runtime})
for name,definition in [('input','F01Input'),('output','F01Output')]:
 root={'$schema':'http://json-schema.org/draft-07/schema#','title':version+' '+name,'$ref':'#/definitions/'+definition,'definitions':defs}
 put(I/'schema'/(name+'.json'),json.dumps(root,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':'isolated_copy_created','contract_version':version,'old_sources_modified':False,'actual_model_calls':0}))
