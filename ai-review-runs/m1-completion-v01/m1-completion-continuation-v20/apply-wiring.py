from pathlib import Path
import json,hashlib
H=Path(__file__).resolve().parent;W=H.parents[2];R=W/'ai-review-implementations/m1-integration-v01/records/m1-v01'
I=R/'wholeflow-f01-n05-stage-wiring-v01';S=R/'wholeflow-f01-stage-contract-v01'
def replace(t,a,b):
 assert a in t,a
 return t.replace(a,b)
def write(p,t):p.write_text(t,encoding='utf-8',newline='\n')
def read(p):return p.read_text(encoding='utf-8')
profile={'contract_version':'F01-CONTRACT-0.4','handoff_version':'F01-HANDOFF-0.2','policy_id':'F01-REQUIREMENT-STAGE-0.1','policy_sha256':hashlib.sha256((S/'stage-policy.json').read_bytes()).hexdigest()}
write(I/'profile.json',json.dumps(profile,indent=2)+'\n')
x=json.loads(read(I/'n05/schema/contract.json'));d=x['definitions']
d.update(json.loads(read(S/'schema/output.json'))['definitions'])
for key in ['contract','checks']:d['Versions']['properties'][key]['const']=d['Versions']['properties'][key]['const'].replace('0.1','0.2')
for key,version in [('ReceiveInput','N05-RECEIVE-0.2'),('ModelInput','N05-INPUT-0.2')]:
 d[key]['properties']['schema_version']['const']=version
 d[key]['properties']['f01_profile']={'const':profile};d[key]['required'].append('f01_profile')
write(I/'n05/schema/contract.json',json.dumps(x,ensure_ascii=False,indent=2)+'\n')
t=read(I/'n05/src/intake.mjs').replace('../../../general-m07-candidate-proposal-v02/candidate/vendor/f01/','../../../wholeflow-f01-stage-contract-v01/vendor/f01/')
t="import {unknownStageErrors,c03StageErrors} from '../../../wholeflow-f01-stage-contract-v01/stage-policy.mjs';\nimport {PROFILE,verifyWiringSources} from '../../binding.mjs';\n"+t
t=replace(t," const rows=[],subjects=[],bundle={manifest:clone(manifest)},raw={};", " verifyWiringSources();\n const rows=[],subjects=[],bundle={manifest:clone(manifest)},raw={};")
t=t.replace('F01-CONTRACT-0.3','F01-CONTRACT-0.4').replace('F01-HANDOFF-0.1','F01-HANDOFF-0.2')
t=replace(t," g3.push(...shapeErrors('F01Output',output));", """ const outputShape=shapeErrors('F01Output',output);g3.push(...outputShape);
 if(handoff.contract_version!==PROFILE.contract_version||handoff.requirement_stage_policy!==PROFILE.policy_id)g3.push('Handoff stage profile mismatch');
 if(!outputShape.length)g3.push(...output.unknowns.flatMap(u=>unknownStageErrors(u,output.summary)),...c03StageErrors(output));""")
t=replace(t," const g4=[],returned=checker?.returned_report;", " const g4=[],returned=checker?.returned_report;\n if(returned?.contract_version!==PROFILE.contract_version)g4.push('Checker contract version mismatch');")
t=replace(t,"['undetermined','unavailable'].includes(inspected.ai.status)","['not_run','undetermined','unavailable'].includes(inspected.ai.status)")
t=replace(t,"schema_version:'N05-INPUT-0.1'","schema_version:'N05-INPUT-0.2',f01_profile:clone(PROFILE)")
write(I/'n05/src/intake.mjs',t)
t=read(I/'n05-bridge.mjs');t="import {PROFILE,verifyWiringSources} from './binding.mjs';\n"+t
t=replace(t,"  assert.ok(['local_replay','simulation','live'].includes(executionMode));", "  verifyWiringSources();\n  assert.ok(['local_replay','simulation','live'].includes(executionMode));")
t=replace(t,"schema_version:'N05-RECEIVE-0.1'","schema_version:'N05-RECEIVE-0.2',f01_profile:structuredClone(PROFILE)")
t=t.replace("schema_version:'M1-F01-BRIDGE-0.1'","schema_version:'M1-F01-BRIDGE-0.2'")
write(I/'n05-bridge.mjs',t)
t=read(I/'meaning-validator.mjs').replace('../general-m07-candidate-proposal-v02/candidate/vendor/f01/','../wholeflow-f01-stage-contract-v01/vendor/f01/')
start=t.index('const clone=');end=t.index('const count=',start)
t=t[:start]+"""import {meaningSchema,makeReviewRequest} from '../wholeflow-f01-stage-contract-v01/meaning.mjs';
import {verifyLocalBundle} from '../wholeflow-f01-stage-contract-v01/index.mjs';
import {verifyWiringSources} from './binding.mjs';
export {meaningSchema};
const clone=structuredClone;
const system=readFileSync(new URL('../wholeflow-f01-stage-contract-v01/prompts/meaning.txt',import.meta.url),'utf8');
"""+t[end:]
start=t.index('export function makeRequest(');end=t.index('// One exact',start)
t=t[:start]+"""export function makeRequest(args,context,bundle){
 verifyWiringSources();verifyLocalBundle(bundle);
 assert.ok(Array.isArray(context?.mandatory_semantics)&&context.mandatory_semantics.every(x=>typeof x.item_id==='string'&&x.item_id.trim()&&typeof x.description==='string'&&x.description.trim()));
 assert.equal(new Set(context.mandatory_semantics.map(x=>x.item_id)).size,context.mandatory_semantics.length);
 return makeReviewRequest(args,context,bundle);
}

"""+t[end:]
t=replace(t,'assertCurrentSync,context,signal})','assertCurrentSync,context,signal,bundle})')
t=replace(t," assert.ok(['simulation','live'].includes(executionMode));", " verifyWiringSources();verifyLocalBundle(bundle);\n assert.ok(['simulation','live'].includes(executionMode));")
t=replace(t,'makeRequest({...args,automaticReport:report},context)','makeRequest({...args,automaticReport:report},context,bundle)')
t=replace(t,'const verify=()=>{','const verify=()=>{verifyWiringSources();verifyLocalBundle(bundle);')
t=t.replace("schema_version:'M1-F01-MEANING-RESULT-0.1'","schema_version:'M1-F01-MEANING-RESULT-0.2'")
write(I/'meaning-validator.mjs',t)
t=read(I/'session.mjs').replace('../general-m07-candidate-proposal-v02/candidate/vendor/f01/','../wholeflow-f01-stage-contract-v01/vendor/f01/')
t=replace(t,"'../wholeflow-f01-meaning-proposal-v03/validator.mjs'","'./meaning-validator.mjs'")
t=replace(t,"const prompt=readFileSync(new URL('../wholeflow-f01-meaning-proposal-v02/f01-generation-prompt.txt',import.meta.url),'utf8');", """import {verifyLocalBundle,buildGenerationRequest} from '../wholeflow-f01-stage-contract-v01/index.mjs';
import {verifyWiringSources,PROFILE} from './binding.mjs';
const prompt=readFileSync(new URL('../wholeflow-f01-stage-contract-v01/prompts/generation.txt',import.meta.url),'utf8');
const schema=JSON.parse(readFileSync(new URL('../wholeflow-f01-stage-contract-v01/schema/output.json',import.meta.url),'utf8'));""")
t=replace(t,'runtimeProvider,finalRuntimeProvider,deliverySink,signal})','runtimeProvider,finalRuntimeProvider,deliverySink,signal,contractVersion,bundle,checkpoint})')
t=replace(t," assert.ok(['simulation','live'].includes(executionMode));", " verifyWiringSources();verifyLocalBundle(bundle);assert.equal(contractVersion,PROFILE.contract_version);\n assert.ok(['simulation','live'].includes(executionMode));")
t=replace(t," assert.ok(outputSchema&&typeof outputSchema==='object');", " assert.deepEqual(outputSchema,schema,'Output schema must match the pinned stage contract');")
t=replace(t,"const workflow=createWorkflow({store:new F01Store(join(directory,'product')),", "const workflow=createWorkflow({store:new F01Store(join(directory,'product')),checkpoint,")
t=replace(t,'model:args=>{assert.ok(active);return', 'model:args=>{assert.ok(active);verifyWiringSources();buildGenerationRequest({inputBytes:args.inputBytes,bundle});return')
t=replace(t,"  assert.equal(active,null,'Concurrent F01 turns cannot share one state machine');", "  verifyWiringSources();verifyLocalBundle(bundle);\n  assert.equal(active,null,'Concurrent F01 turns cannot share one state machine');")
t=replace(t,'   a.assertSync();const t=await transportFactory','   verifyWiringSources();verifyLocalBundle(bundle);a.assertSync();const t=await transportFactory')
t=replace(t,'context,signal:a.monitor.signal});','context,signal:a.monitor.signal,bundle});')
t=replace(t,"schema_version:'M1-MONITORED-F01-TURN-0.1'","schema_version:'M1-MONITORED-F01-TURN-0.2',f01_profile:copy(PROFILE)")
write(I/'session.mjs',t)
print(json.dumps({'applied':True,'actual_model_calls':0,'old_sources_modified':False}))
