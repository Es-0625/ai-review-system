from pathlib import Path
from collections import Counter
import json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];d=HERE/'actual-formal-01/full'
c=json.loads((d/'collected.json').read_text(encoding='utf-8'));common=json.loads((d/'common-report.json').read_text(encoding='utf-8'))
groups=Counter();files=[];selection_messages=[]
for f in c['files']:
 name=Path(f['file']).name
 if f['status']!='passed':files.append({'file':name,'counts':f['counts']})
 for t in f['cases']:
  if t['status']=='passed':continue
  error=t.get('details',{}).get('error') or {};message=error.get('message','')
  if name.startswith('comparison-'):groups['historical_comparison_package_or_follow_on_assertion']+=1
  elif name=='test-selection.test.mjs':
   groups['selection_fixture_missing_observer_module']+=1;selection_messages.append('ERR_MODULE_NOT_FOUND' in message and 'phase-observer.mjs' in message)
  elif error.get('failureType')=='testTimeoutFailure':groups['native_timeout']+=1
  elif name=='m07-latency-test-lifecycle.test.mjs' and 'ETIMEDOUT' in message:groups['lifecycle_child_spawn_timeout_assertion']+=1
  else:groups['unclassified']+=1
assert sum(groups.values())==c['counts']['failed']+c['counts']['cancelled']==43
assert all(selection_messages) and len(selection_messages)==16
assert groups=={'historical_comparison_package_or_follow_on_assertion':23,'native_timeout':3,'lifecycle_child_spawn_timeout_assertion':1,'selection_fixture_missing_observer_module':16}
codes=Counter(e['code'] for e in c['errors'])
report={'status':'read_only_classification_completed','not_a_rerun':True,'native_counts':c['counts'],'required_files':128,'reported_files':len(c['files']),'native_success_files':sum(f['status']=='passed' for f in c['files']),'native_unsuccessful_files':files,'nonpassing_cases':dict(groups),'selection_errors_all_name_missing_phase_observer':True,'selection_fixture_observation':'Fixture copies candidate excluding candidate/test, while evaluation/preflight.mjs imports test/support/phase-observer.mjs. Selection logic is not reached in these sixteen cases.','comparison_observation':'One preflight.mjs pin differs in the current and preceding candidate; package loading fails before comparison. Follow-on assertions share this setup path; not forty-three independent product defects.','collector_error_counts':dict(codes),'record_integrity':common['record_integrity'],'functional':common['functional']['status'],'performance':common['performance']['status'],'safety':common['safety']['status'],'owned_processes':c['job']['total_processes'],'active_processes':c['job']['active_processes'],'external_interventions':len(c['job']['interventions']),'evidence_gaps_are_separate_from_native_failure_counts':True,'all_root_causes_proven':False,'timeout_cause_under_concurrency_proven':False,'inputs_modified':False,'actual_model_calls':0,'R3_B':'undetermined','approval_expanded':False}
with (HERE/'failure-analysis.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in report.items() if k not in ['native_unsuccessful_files','comparison_observation','selection_fixture_observation']},ensure_ascii=False))
