from pathlib import Path
import json,hashlib,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];rows=[]
def sha(b):return hashlib.sha256(b).hexdigest()
def edit(rel,functions=(),replacements=()):
 p=ROOT/rel;b=p.read_bytes();s=b.decode('utf-8');ops=[]
 for name,stage in functions:
  old='export function '+name+'(';new='function '+name+'DetailBody(';assert s.count(old)==1,(rel,name)
  s=s.replace(old,new);ops.append((new,old))
  added='\nexport function '+name+'(...args){return detailSync('+repr(stage)+',()=>'+name+'DetailBody(...args));}\n';s+=added;ops.append((added,''))
 for old,new in replacements:assert s.count(old)==1,(rel,old);s=s.replace(old,new);ops.append((new,old))
 prefix="import {detailSync,detailRoot} from '../test/support/detail-observer-v01.mjs';\n";s=prefix+s;ops.append((prefix,''))
 restored=s
 for new,old in reversed(ops):assert restored.count(new)==1,(rel,new);restored=restored.replace(new,old)
 assert restored.encode('utf-8')==b,rel
 backup=HERE/'before-detail'/rel;backup.parent.mkdir(parents=True,exist_ok=True)
 with backup.open('xb') as f:f.write(b)
 p.write_bytes(s.encode('utf-8'));rows.append({'path':rel,'before_sha256':sha(b),'after_sha256':sha(p.read_bytes()),'reversible_to_original':True})
module=ROOT/'candidate/test/support/detail-observer-v01.mjs'
assert not module.exists();module.write_bytes((HERE/'detail-observer-source.mjs').read_bytes())
edit('candidate/controller-latency-v01/evidence.mjs',replacements=[("()=>readBatchPhaseBody(...args)","()=>detailRoot('evidence.read_batch',()=>readBatchPhaseBody(...args))")])
edit('candidate/controller-v06/evidence.mjs',[('readBatch','batch.legacy')])
edit('candidate/controller-v05/plan.mjs',[('loadControllerPlan','plan.controller_load')])
edit('candidate/controller-v05/evidence.mjs',[(n,s) for n,s in [('inspectControllerAccounting','wire.accounting'),('inspectControllerRequest','source.request'),('inspectControllerTransport','wire.validate'),('evaluateControllerAssessment','assessment.evaluate'),('inspectControllerEvidence','slot.evidence')]])
edit('candidate/v05/contracts.mjs',[('loadAssets','assets.load'),('loadSubject','subject.load')])
edit('candidate/v05/catalog.mjs',[('inspectCatalog','source.catalog')])
edit('candidate/v05/coverage.mjs',[('inspectPolicyCoverage','policy.coverage')])
edit('candidate/v05/validator.mjs',[('validateAssessment','assessment.relationships')])
edit('candidate/controller-latency-v01/finalization.mjs',[('inspectFinalizations','finalization.inspect')])
edit('candidate/src/contracts.mjs',[('strictParse','json.strict_parse'),('shapeErrors','schema.shape')])
edit('candidate/src/artifacts.mjs',[('checkedPath','artifact.path_check'),('readPath','artifact.read_path'),('readArtifact','artifact.read')],[("export const sha256=value=>createHash('sha256').update(value).digest('hex');","export const sha256=value=>detailSync('artifact.sha256',()=>createHash('sha256').update(value).digest('hex'));"),("bytes=readFileSync(path);","bytes=detailSync('artifact.read_bytes',()=>readFileSync(path));")])
checks=[]
for rel in [r['path'] for r in rows]+['candidate/test/support/detail-observer-v01.mjs']:
 r=subprocess.run(['node','--check',str(ROOT/rel)],capture_output=True,text=True);checks.append({'path':rel,'returncode':r.returncode,'stderr':r.stderr})
result={'status':'instrumented' if all(r['returncode']==0 for r in checks) else 'syntax_failed','changed_files':rows,'new_module':'candidate/test/support/detail-observer-v01.mjs','syntax_checks':checks,'test_file_bytes_changed':False,'timeout_changed':False,'semantic_rules_changed':False}
with (HERE/'detail-changes.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
print(json.dumps({'status':result['status'],'changed':len(rows),'syntax_passed':sum(r['returncode']==0 for r in checks)}));assert result['status']=='instrumented'
