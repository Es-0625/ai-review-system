"""Pin only consumed original sources and the previous preservation index."""
from pathlib import Path
import hashlib,json
H=Path(__file__).resolve().parent;W=H.parents[2];P=H.parent
R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01'
refs={}
def ref(p):
 p=Path(p);raw=p.read_bytes();row={'record_ref':str(p.resolve()),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
 refs[str(p.resolve())]=row;return row
def read(r):
 p=Path(r['record_ref']);got=ref(p);assert got==r,(p,'original reference mismatch')
 return json.loads(p.read_text(encoding='utf-8'))
terminal=ref(P/'m1-completion-continuation-v17/terminal-result-v01.json')
t=read(terminal);slot=next(s for s in t['actual_slots'] if s['slot']=='D13-R1-candidate')
v=read(slot['validation']);c=read(v['conversation']);turn=c['turns'][0]
o=read(turn['outcome_ref']);m=read(turn['monitor_ref']);meaning=read(m['meaning_artifact']);request=read(meaning['request_ref'])
for key in ['input','output','runtimeBefore']:read(o['artifacts'][key])
assert request['input']==read(o['artifacts']['input']) and request['output']==read(o['artifacts']['output'])
old=R/'general-m07-candidate-proposal-v02/candidate'
for folder in [old/'vendor/f01',old/'vendor/basis']:
 for p in sorted(folder.glob('*')):
  if p.is_file():ref(p)
for relative in ['schema/contract.json','src/contracts.mjs']:ref(old/relative)
for relative in ['wholeflow-f01-meaning-proposal-v02/f01-generation-prompt.txt','wholeflow-f01-meaning-proposal-v03/semantic-review-rules.txt']:
 ref(R/relative)
for name in ['confirmation-v01.json','USER-CONFIRMATION-v01.md','BOUNDARY-v02.md','example-output-v01.json','example-check-v01.json','verification-summary-v01.json','preservation-before.json']:
 ref(P/'m1-completion-continuation-v18'/name)
context={'source_output':o['artifacts']['output'],'source_input':o['artifacts']['input'],'runtime_before':o['artifacts']['runtimeBefore'],
 'meaning_request':meaning['request_ref'],'source_outcome':turn['outcome_ref'],'prior_example':ref(P/'m1-completion-continuation-v18/example-output-v01.json'),
 'original_slot':'D13-R1-candidate','synthetic_development_changes_not_user_final':True,'actual_model_calls':0}
preservation={'status':'pinned_consumed_sources','files':list(refs.values()),'prior_expanded_index_referenced':True,
 'entire_raw_archive_rehashed':False,'prior_trial_counts':{'valid':24,'invalid':1,'unavailable':0,'not_run':131},
 'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
for name,value in [('development-context-v01.json',context),('preservation-before.json',preservation)]:
 with (H/name).open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'pinned_sources':len(refs),'entire_raw_archive_rehashed':False,'actual_model_calls':0}))
