from pathlib import Path
import json,subprocess,sys,time,os,re,shutil
H=Path(__file__).resolve().parent;W=H.parents[2]
B=W/'ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-integration-v01'
assert len(sys.argv)==3 and re.fullmatch('[a-zA-Z0-9-]+',sys.argv[1]) and sys.argv[2] in ['all','core','quality','malformed']
name,group=sys.argv[1:];P=H/'checks'/name;P.mkdir(parents=True,exist_ok=False)
env=dict(os.environ)
for key in ['M1_OBSERVATION_PROOF','STAGE_EVALUATION_PROOF','ATTRIBUTION_INTEGRATION_PROOF']:env[key]=str(P/'artifacts')
env['ATTRIBUTION_TEST_GROUP']=group
command=['node','--test-reporter=tap','--import',(B/'tests/no-model.mjs').as_uri(),str(B/'tests/integration.test.mjs')]
for p in B.rglob('*'):
 if p.is_file():
  target=P/'source-attempt'/p.relative_to(B);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
(P/'command.json').write_text(json.dumps({'argv':command,'cwd':str(W),'test_group':group,'expected_tests':{'all':15,'core':14,'quality':1,'malformed':1}[group],'network':'forbidden','models':'forbidden'},indent=2)+'\n',encoding='utf-8')
start=time.monotonic()
with (P/'stdout.tap').open('wb') as out,(P/'stderr.txt').open('wb') as err:r=subprocess.run(command,cwd=W,env=env,stdout=out,stderr=err)
text=(P/'stdout.tap').read_text('utf-8');counts={k:int(m[1]) for k in ['tests','pass','fail','cancelled','skipped','todo'] if (m:=re.search(r'^# '+k+r' (\d+)\s*$',text,re.M))}
summary={'phase':name,'test_group':group,'exit_code':r.returncode,'counts':counts,'elapsed_seconds':round(time.monotonic()-start,3),'actual_model_calls':0,'actual_probe_calls':0,'R3_B':'undetermined','user_final':'not_run','approval_expanded':False,'M1_complete':False}
(P/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps(summary))
if r.returncode:print(text[-12000:]);print((P/'stderr.txt').read_text('utf-8')[:2000])
