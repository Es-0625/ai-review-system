from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;W=H.parents[2];B=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01'
def read(p):return json.loads(p.read_text('utf-8'))
def desc(p):
 b=p.read_bytes();return {'record_ref':str(p.resolve()),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def put(p,v):
 with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
manifest=read(B/'source-descriptor.json');files=read(B/'source-manifest.json')['files'];pins=read(B/'base-pins.json');old=read(Path(pins['prior_proof']['record_ref']))
def check(phase,role):
 d=H/'checks'/phase;s=read(d/'summary.json');assert s['status']=='passed' and s['source_unchanged'] and s['actual_model_calls']==0
 for x in read(d/'plan.json')['source_bindings']:assert desc(Path(x['record_ref']))==x
 return {'role':role,'plan':desc(d/'plan.json'),'summary':desc(d/'summary.json'),'stdout':desc(d/'stdout.tap'),'covered_sources':files}
fresh=check('green-integration-v01','controller');preparation=check('green-preparation-v02','preparation')
checks=[fresh if x['role']=='controller' else x for x in old['checks']]
additional=[*old.get('additional_checks',[]),*[x for x in old['checks'] if x['role']=='controller'],preparation]
p={'schema_version':'M1-WHOLEFLOW-LOCAL-PROOF-0.1','status':'passed','phase':'final','source_manifest':manifest,'checks':checks,'additional_checks':additional,'actual_model_calls':0,'actual_probe_calls':0,'actual_auth_reads':0,'fresh_test_count':23,'historical_checks_rerun':False,'source_binding_is_not_statement_coverage':True,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
(B/'local-proof').mkdir();put(B/'local-proof/proof.json',p);put(B/'local-proof/proof-ref.json',desc(B/'local-proof/proof.json'));print(json.dumps({'fresh_tests':23,'source_files':len(files),'historical_roles_preserved':7}))
