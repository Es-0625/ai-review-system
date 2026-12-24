from pathlib import Path
import re,os,json,shutil
H=Path(__file__).resolve().parent;W=H.parents[2];R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01'
E=R/'wholeflow-stage-evaluation-v01';S=R/'wholeflow-f01-stage-contract-v01';B=R/'wholeflow-f01-n05-stage-wiring-v01';O=R/'wholeflow-routing-boundary-proposal-v01';M=R/'general-m07-candidate-proposal-v02/candidate'
def write(p,t):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(t,encoding='utf-8',newline='\n')
def read(p):return p.read_text(encoding='utf-8')
def rel(p,q):
 s=Path(os.path.relpath(q,p.parent)).as_posix();return s if s.startswith('.') else './'+s
def imports(p,m):
 t=read(p)
 for old,new in m.items():t=t.replace("'"+rel(p,old)+"'","'"+rel(p,new)+"'")
 write(p,t)
def change(p,a,b):
 t=read(p);assert a in t,(p,a);write(p,t.replace(a,b))
# Full N05 receiver/schema copies, while retaining the previous component as immutable input.
for f in ['src/artifacts.mjs','src/contracts.mjs','src/intake.mjs','schema/contract.json']:
 src=B/'n05'/f;dst=E/'n05'/f;t=read(src)
 if src.suffix=='.mjs':
  t=re.sub(r"((?:from\s+|import\(|new URL\()\s*['\"])(\.[^'\"]+)(['\"])",lambda m:m[1]+rel(dst,(src.parent/m[2]).resolve() if not (src.parent/m[2]).resolve().is_relative_to(B/'n05') else E/'n05'/(src.parent/m[2]).resolve().relative_to(B/'n05'))+m[3],t)
 write(dst,t)
for p in E.rglob('*.mjs'):
 if 'tests' in p.relative_to(E).parts:continue
 imports(p,{M/'src'/n:E/'n05/src'/n for n in ['artifacts.mjs','contracts.mjs','intake.mjs','review-validator.mjs','render.mjs']})
 imports(p,{M/'vendor/f01'/n:S/'vendor/f01'/n for n in ['contract.mjs','review-record.mjs']})
 imports(p,{O/'routing/f01-reply.mjs':B/'reply-bridge.mjs',R/'wholeflow-f01-session-proposal-v04/session.mjs':B/'session.mjs',R/'wholeflow-bridge-proposal-v02/f01-bridge.mjs':B/'n05-bridge.mjs'})
# Candidate meaning payload uses the new schema. The existing M07 policy/response stays unchanged.
for name in ['provider.mjs','semantic.mjs']:
 p=E/'n05'/name;t=read(p)
 old=rel(p,R/'d07-meaning-policy-v05/index.mjs')
 if name=='provider.mjs':
  t=t.replace('prepareMeaningPayload,commonInstructions,outputSchema as policySchema,validateM07Policy, POLICY_VERSION','outputSchema as policySchema,validateM07Policy, POLICY_VERSION')
 else:t=t.replace('prepareMeaningPayload, POLICY_VERSION','POLICY_VERSION')
 t="import {prepareMeaningPayload} from './evaluator.mjs';\n"+t
 if name=='provider.mjs':t="import {meaningInstructions as commonInstructions} from './stage-prompts.mjs';\n"+t
 write(p,t)
# Keep the baseline on its original conversation implementation; shared plumbing only is copied.
p=E/'conversation/conversations.mjs';t=read(p);start=t.index('export async function runBaselineConversation')
t=t[:start]+"export {runBaselineConversation} from '../../wholeflow-routing-boundary-proposal-v01/conversation/conversations.mjs';\n"
t="import {prepareLocalBundle} from '../../wholeflow-f01-stage-contract-v01/index.mjs';\n"+t
t=t.replace("const session=createMonitoredF01Session({directory:","const session=createMonitoredF01Session({contractVersion:'F01-CONTRACT-0.4',bundle:prepareLocalBundle({contractVersion:'F01-CONTRACT-0.4',executionMode:'local_replay'}),directory:")
write(p,t)
p=E/'controller/runner.mjs';change(p,"contract_version:'F01-CONTRACT-0.3'","contract_version:'F01-CONTRACT-0.4'")
change(p,"{questions:a.questions,actual_user_delivery:false}","{status:'sent',request_id:a.requestId,turn_id:a.turnId,questions:a.questions,actual_user_delivery:false}")
# A report can retain the whole inherited task without inventing a second model-produced stage field.
plan=E/'n05/plan';plan.mkdir()
for p in (R/'general-m07-candidate-proposal-v02/plan/prompts').iterdir():
 if p.is_file():write(plan/'prompts'/p.name,read(p))
write(plan/'evaluation-manifest.json',read(R/'general-m07-candidate-proposal-v02/plan/evaluation-manifest.json'))
# Bind the old overlay protocol to the new candidate material, keeping baseline instructions byte identical.
p=E/'prompt-overlay/materials.mjs';change(p,"resolve(directory,'..')","resolve(directory,'../..')")
change(p,"join(originalRoot,'general-m07-candidate-proposal-v02/plan/prompts')","join(directory,'../n05/plan/prompts')")
t=read(p);t="import {meaningInstructions} from '../n05/stage-prompts.mjs';\n"+t;t=t.replace('n05_meaning:{system:commonInstructions,outputSchema}','n05_meaning:{system:meaningInstructions,outputSchema}');write(p,t)
# Scope confirmation and independence/failure policies keep their original meaning.
for n in ['contract.json','runtime-dependencies.json']:write(E/'wiring'/n,read(R/'wholeflow-observation-wiring-v02'/n))
change(E/'wiring/bindings.mjs',"resolve(import.meta.dirname,'..')","resolve(import.meta.dirname,'../..')")
# New planned source fields are compared to one fixed local profile, never silently accepted from the caller.
p=E/'wiring/bindings.mjs';t=read(p);t="import {inspectStageProfile} from './stage-profile.mjs';\n"+t
t=t.replace(" const scope=inspectScopeExpectationAlignment(),prompt=inspectPromptBindings();"," const scope=inspectScopeExpectationAlignment(),prompt=inspectPromptBindings();\n inspectStageProfile(args,plan);")
t=t.replace("const fixed=read(scope.planRef,args.roots);","const fixed=JSON.parse(readPath(join(import.meta.dirname,'../prepared-plan.json'),{roots:args.roots}).bytes);")
write(p,t)
# Local authored fixtures are copied; their inputs/outputs remain explicitly synthetic.
p=E/'tests/fixtures/conversation-fixtures.mjs';t=read(p)
t=t.replace("planDirectory:join(root,'records/m1-v01/general-m07-candidate-proposal-v02/plan')","planDirectory:resolve(import.meta.dirname,'../../n05/plan')")
write(p,t)
p=E/'tests/fixtures/routing-fixture.mjs';t=read(p)
t=t.replace("resolve(import.meta.dirname,'../source-manifest.json')","resolve(import.meta.dirname,'../../source-manifest.json')")
write(p,t)
# The copied fixture's failure policy has a location-based reference; point it to the new identical policy.
p=E/'tests/fixtures/failure-fixture.mjs';t=read(p).replace("join(import.meta.dirname,'policy.json')","join(import.meta.dirname,'../../controller/policy.json')");write(p,t)
print(json.dumps({'new_candidate_profile_applied':True,'baseline_conversation_delegated_to_original':True,'actual_model_calls':0}))
