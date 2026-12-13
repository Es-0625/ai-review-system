from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; candidate=ROOT/'candidate'
def sha(b):return hashlib.sha256(b).hexdigest()
changes=[]
def replace_file(p,transform):
 before=p.read_bytes(); after=transform(before.decode('utf-8')).encode('utf-8'); assert before!=after,str(p)
 p.write_bytes(after); changes.append({'path':p.relative_to(ROOT).as_posix(),'before_sha256':sha(before),'after_sha256':sha(after)})
old=candidate/'test/support/phase-observer.mjs'; data=old.read_bytes(); new=candidate/'observability/phase-observer.mjs'; new.parent.mkdir()
with new.open('xb') as f:f.write(data)
replace_file(old,lambda _:"// Compatibility path for existing tests; runtime code imports observability directly.\nexport * from '../../observability/phase-observer.mjs';\n")
expected={'preparation/readiness.mjs','evaluation/preflight.mjs','controller-v06/plan.mjs','controller-v06/environment-proof.mjs','controller-v06/conditions.mjs','controller-latency-v01/worker-host.mjs','controller-latency-v01/runner.mjs','controller-v05/fixed-read-scope.mjs','controller-latency-v01/monitor.mjs','controller-latency-v01/heavy-check.mjs','controller-latency-v01/evidence.mjs'}
found=set()
for p in candidate.rglob('*.mjs'):
 rel=p.relative_to(candidate).as_posix()
 if not rel.startswith('test/') and "../test/support/phase-observer.mjs" in p.read_text(encoding='utf-8'):
  found.add(rel);replace_file(p,lambda s:s.replace('../test/support/phase-observer.mjs','../observability/phase-observer.mjs'))
assert found==expected,(found,expected)
def plan(s):
 s="import {readHistoricalComparisonBundle,bindHistoricalVariant} from './comparison-bundle.mjs';\n"+s
 s=s.replace(" const pinned=f=>", " const historical=readHistoricalComparisonBundle(bundle);\n const pinned=f=>")
 s=s.replace("join(bundle,f.path),bytes:f.bytes,sha256:f.sha256};return {descriptor,bytes:readArtifact(descriptor,{roots:[bundle]})}","join(historical.directory,f.path),bytes:f.bytes,sha256:f.sha256};return {descriptor,bytes:readArtifact(descriptor,{roots:[bundle]})}")
 s=s.replace("variants[v.id]={...v,planDirectory:join(bundle,v.plan_directory),oracle,system,outputSchema};", "variants[v.id]=bindHistoricalVariant({...v,planDirectory:join(historical.directory,v.plan_directory),oracle,system,outputSchema},historical);")
 s=s.replace("return {directory,bundleDirectory:bundle,manifest,", "return {directory,bundleDirectory:bundle,historicalBundleDirectory:historical.directory,historical_bundle_sha256:historical.sha256,manifest,")
 assert 'join(bundle,f.path)' not in s and 'bindHistoricalVariant({...v' in s
 return s
replace_file(candidate/'evaluation/comparison-plan.mjs',plan)
def runner(s):
 s=s.replace("import {createMeaningProvider as createNew} from './meaning.mjs';\n", "import {loadHistoricalEvaluator} from './comparison-bundle.mjs';\n")
 s=s.replace("import {createMeaningProvider as createOld} from '../../legacy/candidate/evaluation/meaning.mjs';\n",'')
 s=s.replace("const binding={plan_sha256:plan.plan_sha256,", "const binding={historical_bundle_sha256:plan.historical_bundle_sha256,plan_sha256:plan.plan_sha256,")
 old="   if(candidateSnapshot(join(pre.bundleDirectory,'candidate')).sha256!==binding.candidate_sha256||loadComparisonPlan(options.planDirectory,{bundleDirectory:pre.bundleDirectory}).plan_sha256!==binding.plan_sha256)throw new EvidenceError('Code/plan changed after preflight');"
 new="   const currentPlan=loadComparisonPlan(options.planDirectory,{bundleDirectory:pre.bundleDirectory});\n   if(candidateSnapshot(join(pre.bundleDirectory,'candidate')).sha256!==binding.candidate_sha256||currentPlan.plan_sha256!==binding.plan_sha256||currentPlan.historical_bundle_sha256!==binding.historical_bundle_sha256)throw new EvidenceError('Code/plan/historical bundle changed after preflight');"
 assert old in s;s=s.replace(old,new)
 s=s.replace("   provider=(slot.evaluator==='OLD'?createOld:createNew)(", "   const evaluator=await loadHistoricalEvaluator(variant);\n   provider=evaluator.createMeaningProvider(")
 assert 'createOld' not in s and 'createNew' not in s
 return s
replace_file(candidate/'evaluation/comparison-runner.mjs',runner)
def evidence(s):
 s=s.replace("import {inspectSemantic as inspectNew} from '../src/semantic.mjs';", "import {loadHistoricalEvaluator} from './comparison-bundle.mjs';")
 s=s.replace("import {inspectSemantic as inspectOld} from '../../legacy/candidate/src/semantic.mjs';\n",'')
 s=s.replace(" const result=await (row.evaluator==='OLD'?inspectOld:inspectNew)(args);", " const evaluator=await loadHistoricalEvaluator(variant);\n const result=await evaluator.inspectSemantic(args);")
 assert 'inspectOld' not in s and 'inspectNew' not in s
 return s
replace_file(candidate/'evaluation/comparison-evidence.mjs',evidence)
replace_file(candidate/'evaluation/comparison-preflight.mjs',lambda s:s.replace("plan_sha256:plan?.plan_sha256??null,candidate_sha256:", "plan_sha256:plan?.plan_sha256??null,historical_bundle_sha256:plan?.historical_bundle_sha256??null,candidate_sha256:"))
result={'status':'applied','runtime_imports_relocated':len(found),'observer_implementation_sha256':sha(data),'observer_implementation_byte_equal':new.read_bytes()==data,'historical_plan_pins_changed':False,'changes':changes,'actual_model_calls':0}
with (HERE/'application-changes.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps({k:v for k,v in result.items() if k!='changes'}))
