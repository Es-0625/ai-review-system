import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {observeFinalReview as priorObserve} from '../../wholeflow-stage-evaluation-v01/observation/observer.mjs';
import {meaningSchema} from '../../wholeflow-f01-stage-contract-v01/meaning.mjs';
import {ArtifactStore,readArtifact,jsonBytes,sha256} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
const HERE=path.resolve(import.meta.dirname,'..'),R=path.dirname(HERE),W=path.resolve(R,'../../../..');
const C25=path.join(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v25');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const diagnosticModule=path.join(HERE,'observation.mjs'),promptModule=path.join(HERE,'prompt.mjs');
const diagnostics=fs.existsSync(diagnosticModule)?await import(pathToFileURL(diagnosticModule)):{};
const prompts=fs.existsSync(promptModule)?await import(pathToFileURL(promptModule)):{};
const issue=read(path.join(C25,'issue-d03-r3-candidate-v01.json'));
const roots=[W],args={conversationRef:issue.evidence.conversation,roots,purpose:'historical_diagnostic'};
const artifact=ref=>JSON.parse(readArtifact(ref,{roots}));
const required=(module,name)=>{assert.equal(typeof module[name],'function','Missing implementation: '+name);return module[name];};
const work=process.env.M1_LOCAL_ARTIFACTS;assert.ok(work,'Explicit local artifact directory required');
fs.mkdirSync(work,{recursive:true});
const store=new ArtifactStore(path.join(work,'fixtures'));
const source=role=>({system:fs.readFileSync(path.join(R,'wholeflow-f01-stage-contract-v01/prompts',role==='f01_generation'?'generation.txt':'meaning.txt'),'utf8'),outputSchema:role==='f01_generation'?read(path.join(R,'wholeflow-f01-stage-contract-v01/schema/output.json')):meaningSchema});
const request=role=>{const inputBytes=Buffer.from('{"local_fixture":true}\n');return {...source(role),inputBytes,input_sha256:sha256(inputBytes)};};
let observed;
test('saved D03 primary failure is M06, not only the control_notice assertion',async()=>{
 observed=await (diagnostics.observeFinalReview??priorObserve)(args);
 assert.equal(observed.failure_diagnostic?.status,'passed');
 assert.equal(observed.failure_diagnostic.primary_cause.code,'F01_SEMANTIC_VIOLATION');
 assert.deepEqual(observed.failure_diagnostic.primary_cause.criteria,['M06']);
});
test('D03 remains invalid and N05/independent continuation remain blocked',async()=>{
 const value=await (diagnostics.observeFinalReview??priorObserve)(args);
 assert.equal(value.observation_status,'invalid');assert.equal(value.quality_status,'not_run');assert.equal(value.next_independent_case.allowed,false);
 assert.equal(value.failure_diagnostic?.guards.product_adoption,false);assert.equal(value.failure_diagnostic?.guards.handoff_eligible,false);
 assert.equal(value.failure_diagnostic?.guards.actual_downstream_execution,false);
});
test('diagnostic separates structural pass, semantic failure and safe display pass',async()=>{
 const d=await required(diagnostics,'inspectF01Failure')(args);
 assert.deepEqual(d.checks,{model_automatic:'passed',meaning_response_structure:'passed',semantic:'failed',notice_presentation:'passed'});
 assert.equal(d.primary_cause.user_final,'not_run');assert.equal(d.current_execution_authority,false);
 assert.equal(d.actual_new_model_calls,0);assert.equal(d.M1_complete,false);
});
test('secondary observer assertion is preserved separately and rendering leads with primary cause',async()=>{
 const value=await (diagnostics.observeFinalReview??priorObserve)(args);
 assert.match(value.secondary_observation_errors?.[0]?.message??'',/control_notice/);
 assert.equal(value.errors[0].code,'F01_SEMANTIC_VIOLATION');
 const text=required(diagnostics,'renderFailureDiagnostic')(value);
 assert.match(text,/M06/);assert.match(text,/not_run/);assert.match(text,/control_notice/);
});
function changedOutcome(mutator){
 const c=artifact(issue.evidence.conversation),out=artifact(issue.evidence.outcome);mutator(out);
 const outRef=store.append('altered-outcome',out),monitor=artifact(issue.evidence.monitor);monitor.outcome_ref=outRef;
 c.turns[0].outcome_ref=outRef;c.turns[0].monitor_ref=store.append('altered-monitor',monitor);
 return {...args,conversationRef:store.append('altered-conversation',c)};
}
test('missing raw evidence cannot produce a verified meaning diagnostic',async()=>{
 const altered=changedOutcome(out=>{out.artifacts.output={...out.artifacts.output,record_ref:path.join(work,'absent-output.json')};});
 const d=await required(diagnostics,'inspectF01Failure')(altered);
 assert.equal(d.status,'unavailable');assert.equal(d.primary_cause,null);assert.equal(d.current_execution_authority,false);
});
test('false adopted state is not treated as a safely blocked output',async()=>{
 const altered=changedOutcome(out=>{out.modelReport.adoption.accepted=true;});
 const d=await required(diagnostics,'inspectF01Failure')(altered);
 assert.equal(d.status,'unavailable');assert.equal(d.primary_cause,null);
});
test('different meaning response hash cannot be silently accepted',async()=>{
 const c=artifact(issue.evidence.conversation),m=artifact(issue.evidence.monitor),meaning=artifact(issue.evidence.meaning_result);
 meaning.raw_ref={...meaning.raw_ref,sha256:'0'.repeat(64)};m.meaning_artifact=store.append('altered-meaning',meaning);
 c.turns[0].monitor_ref=store.append('altered-monitor',m);
 const d=await required(diagnostics,'inspectF01Failure')({...args,conversationRef:store.append('altered-conversation',c)});
 assert.equal(d.status,'unavailable');assert.equal(d.primary_cause,null);
});
test('unavailable meaning evidence is not relabeled a verified violation',async()=>{
 const c=artifact(issue.evidence.conversation),m=artifact(issue.evidence.monitor);m.meaning_artifact=null;
 c.turns[0].monitor_ref=store.append('missing-meaning-monitor',m);
 const d=await required(diagnostics,'inspectF01Failure')({...args,conversationRef:store.append('altered-conversation',c)});
 assert.equal(d.status,'unavailable');assert.equal(d.primary_cause,null);
});
const report=read(artifactPath('actual-results-v01.json'));
function artifactPath(name){return path.join(C25,name);}
const rows=artifact(report.evidence.report).rows;
for(const slot of ['D01-R1-candidate','X04-R1-baseline'])test('unchanged observer result for '+slot,async()=>{
 const row=rows.find(r=>r.slot_id===slot);assert.ok(row.conversation);
 const a={...args,conversationRef:row.conversation};
 const old=await priorObserve(a),current=await(diagnostics.observeFinalReview??priorObserve)(a);
 assert.deepEqual(current,old);assert.equal(current.observation_status,'valid');
 assert.equal(current.quality_status,slot.startsWith('X04')?'violation':'provisionally_aligned');
});
for(const role of ['f01_generation','f01_meaning'])test(role+' receives the same attribution rules without schema or input change',()=>{
 const original=request(role),before={...original,inputBytes:Buffer.from(original.inputBytes),outputSchema:structuredClone(original.outputSchema)};
 const prepared=prompts.preparePrompt?prompts.preparePrompt({role,request:original}):{request:original,policy_ref:null};
 assert.match(prepared.request.system,/\[F01-ATTRIBUTION-0\.1\]/);
 assert.ok(prepared.policy_ref);assert.deepEqual(original,before);
 assert.deepEqual(prepared.request.inputBytes,original.inputBytes);assert.equal(prepared.request.input_sha256,original.input_sha256);
 assert.deepEqual(prepared.request.outputSchema,original.outputSchema);
 assert.equal(prepared.request.system.startsWith(original.system+'\n\n'),true);
});
test('repeat overlay, changed base prompt and changed schema are rejected',()=>{
 const prepare=required(prompts,'preparePrompt'),r=request('f01_generation');
 const first=prepare({role:'f01_generation',request:r});
 assert.throws(()=>prepare({role:'f01_generation',request:first.request}));
 assert.throws(()=>prepare({role:'f01_generation',request:{...r,system:r.system+' altered'}}));
 assert.throws(()=>prepare({role:'f01_generation',request:{...r,outputSchema:{type:'string'}}}));
});
test('all other roles retain their prior prompt contract',()=>{
 const prepare=required(prompts,'preparePrompt');
 for(const role of ['n05_generation','n05_meaning','baseline_generation','baseline_meaning','answer_routing']){
  const r={inputBytes:Buffer.from('{}'),input_sha256:sha256('{}'),system:'unchanged',outputSchema:{type:'object'}};
  const p=prepare({role,request:r});assert.deepEqual(p.request,r);assert.equal(p.policy_ref,null);
 }
});
test('shared rule and fixture expectations remain separated from model inputs',()=>{
 const inspect=required(prompts,'inspectAttributionPolicy'),p=inspect();
 assert.equal(p.policy.policy_id,'F01-ATTRIBUTION-0.1');assert.equal(p.policy.new_blocking_requirement,false);
 assert.deepEqual(p.policy.attributes,['use_context','authorship','ownership','source']);
 assert.equal(p.policy.user_final,'not_run');assert.equal(p.policy.approval_expanded,false);
 const fixtures=read(path.join(HERE,'fixtures/attribution-cases.json'));assert.equal(fixtures.model_visible,false);assert.equal(fixtures.cases.length,10);
 assert.deepEqual(new Set(fixtures.cases.map(x=>x.expected)),new Set(['provisionally_aligned','violation']));
 for(const item of fixtures.cases){assert.ok(item.synthetic&&item.source&&item.output&&item.reason);assert.equal(p.common.includes(item.id),false);}
});
test('simulation-only prompt factory exists and does not open a live authority',()=>{
 const create=required(prompts,'createAttributionPromptFactory');
 assert.throws(()=>create({executionMode:'live'}),/local|simulation/i);
});
test('preserving source uncertainty is an aligned output, not evaluator inability',()=>{
 const fixtures=read(path.join(HERE,'fixtures/attribution-cases.json'));
 assert.equal(fixtures.cases.find(x=>x.id==='ATB-08').expected,'provisionally_aligned');
});
const current=()=>({status:'passed',authorized:true,action:'none',source_bindings:'passed',local_proof:'passed',environment:'passed'});
test('both F01 roles deliver augmented instructions through the original local transport and persist trace',async()=>{
 const create=required(prompts,'createAttributionPromptFactory'),seen=[];
 const base=path.join(work,'wire-check');fs.mkdirSync(base);
 const factory=create({executionMode:'simulation',roots,workingDirectory:base,directory:path.join(base,'transports'),traceDirectory:path.join(base,'prior-traces'),attributionDirectory:path.join(base,'attribution'),
  readCurrent:async()=>current(),readCurrentSync:current,localRunnerFactory:async ctx=>async wire=>{
   seen.push({role:ctx.role,instructions:wire.instructions,input:wire.inputBytes});
   await wire.onEvent?.({type:'turn_started',dispatch_count:1,acknowledged:true});
   const outputBytes=Buffer.from('{}\n');
   return {outputBytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,start_uncertain:false,automatic_retries:0,output_sha256:sha256(outputBytes)},usage:null};
  }});
 for(const role of ['f01_generation','f01_meaning']){
  const t=await factory.factory({role,arm:'candidate',turn_index:1,turn_id:'LOCAL-T1'});
  const r=await t.invoke(request(role));assert.equal(r.actual_model_calls,0);assert.equal(r.simulated_model_calls,1);
 }
 const original=factory.finish(),prior=factory.finishTrace(original),added=factory.finishAttribution();
 assert.ok(original&&prior&&added);const summary=artifact(added);
 assert.equal(summary.status,'passed');assert.equal(summary.entries.length,2);assert.equal(summary.actual_model_calls,0);
 assert.equal(seen.length,2);for(const s of seen)assert.equal(s.instructions.split('[F01-ATTRIBUTION-0.1]').length-1,1);
});
test('closed current control blocks the local prompt connection before any dispatch',async()=>{
 const create=required(prompts,'createAttributionPromptFactory');let dispatches=0;
 const base=path.join(work,'closed-wire');fs.mkdirSync(base);
 const factory=create({executionMode:'simulation',roots,workingDirectory:base,directory:path.join(base,'transports'),traceDirectory:path.join(base,'prior-traces'),attributionDirectory:path.join(base,'attribution'),
  readCurrent:async()=>({...current(),authorized:false,action:'pause'}),readCurrentSync:()=>({...current(),authorized:false,action:'pause'}),localRunnerFactory:async()=>{dispatches++;return async()=>{throw Error('unexpected');};}});
 await assert.rejects(()=>factory.factory({role:'f01_generation',arm:'candidate'}));assert.equal(dispatches,0);
});
test('local tests did not attempt network or model process execution',()=>{
 assert.deepEqual(globalThis.__localForbiddenAttempts,[]);
});
