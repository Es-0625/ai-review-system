"""Explicit development fixtures migrated from old outputs; never model experiment samples."""
from pathlib import Path
import copy, importlib.util, json
ROOT=Path(__file__).resolve().parent; OLD=ROOT.parent/'2026-11-02-06'
spec=importlib.util.spec_from_file_location('v06_builder',ROOT/'build-run.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
def quality(packet):
 result=[]
 for source in packet['evidence']:
  if source['id'] not in ['E2-A','E2-B']:continue
  masks=source['records'].get('success_masks',{'candidate':source['records'].get('candidate_success_mask')})
  for arm,mask in masks.items():
   n=mask.count('1');d=len(source['records']['task_ids']);q=b.protocol['quality_metric']
   item={k:q[k] for k in ['metric_id','population_ref','method','numerator_unit','denominator_unit','rate_unit']}
   item.update(source_ref=source['id'],arm=arm,status='calculated',numerator=n,denominator=d,rate=n/d,reason_code=None,reason=None,display=f"{source['id']}/{arm}: {n}/{d} tasks; rate={n/d:.6f} ratio")
   result.append(item)
 return result
for case in ['a','b']:
 base=ROOT/'development-fixture'/f'case-{case}';c=b.read(ROOT/f'case-{case}/run-config.json');c['runDir']=base.as_posix()
 b.save(base/'run-config.json',c)
 plan=b.read(OLD/f'round-1/case-{case}/outputs/01-plan.json');plan.update(schema_version='0.3',prompt_revision='0.6')
 reports=[];metrics=quality(c['packet']);conflicts=[] if case=='a' else [{'source_refs':['E2-A','E2-B'],'arm':'candidate','comparison':'same_record_different_task_outcomes','status':'unresolved'}]
 for i in range(1,7):
  r=b.read(OLD/f'round-1/case-{case}/outputs/02-C{i}.json');r.update(schema_version='0.3',prompt_revision='0.6',quality_calculations=copy.deepcopy(metrics),quality_conflicts=copy.deepcopy(conflicts));reports.append(r)
 summary=b.read(OLD/f'round-1/case-{case}/outputs/03-synthesize.json');summary.update(schema_version='0.3',prompt_revision='0.6',quality_calculations=copy.deepcopy(metrics),quality_conflicts=copy.deepcopy(conflicts))
 b.save(base/'outputs/01-plan.json',plan);b.save(base/'outputs/03-synthesize.json',summary)
 p={'phase':'plan','case_packet':c['packet'],**b.catalogs(c)};b.save(base/'payloads/01-plan.json',p);b.write(base/'inputs/01-plan.md',b.input_text(c,'plan',p))
 for r in reports:
  ident=r['criterion_id'];a=next(a for a in plan['assignments'] if a['criterion_id']==ident);role=next(x for x in c['roles'] if x['criterion_id']==ident)
  p={'phase':'review','case_packet':c['packet'],'assignment':a,'criterion_catalog':[x for x in c['criteria'] if x['criterion_id']==ident],'role_catalog':b.catalogs(c)['role_catalog']}
  b.save(base/f'outputs/02-{ident}.json',r);b.save(base/f'payloads/02-{ident}.json',p);b.write(base/f'inputs/02-{ident}.md',b.input_text(c,'review',p,role))
 p={'phase':'synthesize','case_packet':c['packet'],**b.catalogs(c),'review_plan':plan,'review_results':reports,'execution_records':[{'assignment_id':a['assignment_id'],'context_version':c['packet']['context_version'],'state':'응답 수신','reason':'DEVELOPMENT fixture only, not model response'} for a in plan['assignments']]}
 b.save(base/'payloads/03-synthesize.json',p);b.write(base/'inputs/03-synthesize.md',b.input_text(c,'synthesize',p))
 files=['outputs/01-plan.json']+[f'outputs/02-C{i}.json' for i in range(1,7)];b.save(base/'handoff-ledger.json',{'files':[{'path':f,'sha256':b.sha(base/f)} for f in files]})
 b.write(base/'validate-run.mjs',"import {validateRun} from '../../stage-validator.mjs';\nimport {fileURLToPath} from 'node:url';\nvalidateRun(fileURLToPath(new URL('.',import.meta.url)),process.argv[2]||'all');\n")
print(json.dumps({'development_cases':2,'model_samples':0}))
