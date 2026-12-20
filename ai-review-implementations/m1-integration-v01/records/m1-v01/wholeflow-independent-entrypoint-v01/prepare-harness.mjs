import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {R,here,W,world,json,descriptor,limits} from './test-support.mjs';import {loadScope} from './scope-harness.mjs';
export async function prepareScenario(scenario){
 const w=world(),s=await loadScope(w),driver=path.join(R,'prepare-independent-wholeflow-v01.mjs'),directory=path.join(R,'wholeflow-independent-actual-v01');
 const input=JSON.parse(w.bytes(path.join(R,'wholeflow-input-contract-v05/summary.json')));
 const load=p=>w.put(p,fs.readFileSync(p));
 for(const f of ['wholeflow-independent-failure-v01/report.mjs','wholeflow-observation-quality-v04/report-base.mjs','wholeflow-report-proposal-v04/expectations.mjs','wholeflow-independent-entrypoint-v01/final-report.mjs','execute-independent-wholeflow-v01.mjs','formal-run-09/full-local-proof.json','d07-runtime-observation-v01/selection.json'])load(path.join(R,f));
 if(fs.existsSync(driver))load(driver);
 const proofSources=['wholeflow-independent-failure-v01/report.mjs','wholeflow-observation-quality-v04/report-base.mjs','wholeflow-report-proposal-v04/expectations.mjs','wholeflow-independent-entrypoint-v01/final-report.mjs'].map(f=>w.readPath(path.join(R,f)).descriptor);
 const sourceRef=w.record('source-manifest',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:proofSources});
 const checkPlan=w.record('sealed-check-plan',{expected_tests:1,repetitions:1,automatic_retry:false,source_sha256:Object.fromEntries(proofSources.map(f=>[f.record_ref,f.sha256])),source_bindings:proofSources});
 const raw=w.put(path.join(R,'sealed-artifacts/check.tap'),Buffer.from('TAP version 13\n# Subtest: authored\nok 1 - authored\n1..1\n# tests 1\n# suites 0\n# pass 1\n# fail 0\n# cancelled 0\n# skipped 0\n# todo 0\n'));
 const checkSummary=w.record('sealed-check-summary',{status:'passed',exit_code:0,source_unchanged:true,actual_model_calls:0,counts:{tests:1,suites:0,pass:1,fail:0,cancelled:0,skipped:0,todo:0},artifacts:{'plan.json':checkPlan,'stdout.tap':raw}});
 const check={plan:checkPlan,summary:checkSummary,stdout:raw,covered_sources:proofSources};
 const proof=w.record('local-proof',{schema_version:'M1-WHOLEFLOW-LOCAL-PROOF-0.1',source_manifest:sourceRef,checks:['conversation','accounting','dispatch','dispatch_factory','dispatch_coupling','controller','inspection','environment'].map(role=>({...check,role})),additional_checks:[{...check,kind:'runtime_wiring'}]});
 w.put(path.join(R,'wholeflow-independent-source-v01/descriptor.json'),json(sourceRef));
 const proofSummary={status:'passed',source_manifest:sourceRef,source_files:proofSources.length,proof,entrypoint_check:{...check,role:'controller'},runtime_check:{...check,kind:'runtime_wiring'}};
 w.put(path.join(R,'wholeflow-independent-proof-v01/summary.json'),json(proofSummary));
 w.put(path.join(R,'wholeflow-independent-source-v01/manifest.json'),w.read(sourceRef));
 const adoption={adoptionRef:w.record('adoption',{}),prerequisiteRef:w.record('adoption-prerequisites',{}),boundaryRef:w.record('adoption-boundary',{}),refs:{summary:w.record('meaning-summary',{}),root_review:w.record('meaning-review',{})}};
 const bindingRef=w.record('prompt-binding',{}),sourceLockRef=w.record('prompt-source-lock',{}),prompt={bindingRef,sourceLockRef,consumed_refs:[bindingRef,sourceLockRef]};
 const wiringRef=w.record('wiring-contract',{}),choiceRef=w.record('A-choice',{});
 const preflight=await w.load(path.join(R,'wholeflow-controller-proposal-v10/preflight.mjs'),new Map([
  ['../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts],
  ['../../../candidate/evaluation/preflight.mjs',{candidateSnapshot:()=>{throw Error('Formal engine must remain sealed');}}],['../../../candidate/acceptance-v02/pipeline.mjs',{inspectFrozen:()=>{throw Error('Formal engine must remain sealed');}}],['../../../candidate/acceptance-v02/collect.mjs',{collectShard:()=>{throw Error('Formal engine must remain sealed');}}],['../../../candidate/acceptance-v03/report.mjs',{buildCommonReport:()=>{},formalReportGate:()=>{}}]]));
 const exact=await w.load(path.join(R,'wholeflow-observation-proof-v02/proof-contract.mjs'),new Map([['../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts]]));
 if(scenario==='missing-proof')w.put(path.join(R,'wholeflow-independent-proof-v01/summary.json'),json({...proofSummary,status:'failed'}));
 if(scenario==='wrong-r02')w.put(path.join(R,'wholeflow-input-contract-v05/summary.json'),json({...input,R02_confirmations:3}));
 if(scenario==='existing-run')w.put(directory,Buffer.from('exists'));
 if(scenario==='missing-continuity')w.files.delete(s.metadata.P03_continuity.record_ref);
 const authorizationRef=w.record('execution-authorization',{test_only:true});
 const failurePolicyRef=w.record('failure-policy',{schema_version:'M1-INDEPENDENT-FAILURE-POLICY-0.1'});
 const processStub={argv:['node',driver,'--meaning-adoption',adoption.adoptionRef.record_ref,'--execution-authorization',authorizationRef.record_ref]};w.context.process=processStub;
 const modules=new Map([
 ['./wholeflow-independent-entrypoint-v01/authorization.mjs',{inspectExecutionAuthorization:()=>{w.calls.push('authorization');if(scenario==='authorization-refusal')throw Error('Explicit future execution authorization required');return {authorizationRef,userMessageRef:authorizationRef,quote:'Authored future execution approval; test only'};}}],
 ['./wholeflow-independent-failure-v01/policy.mjs',{policyRef:failurePolicyRef,inspectFailurePolicy:args=>{w.calls.push('failure-policy');if(scenario==='failure-policy-refusal')throw Error('Independent failure policy refused');assert.deepEqual(JSON.parse(w.read(args.planRef)).independent_failure_policy,JSON.parse(JSON.stringify(failurePolicyRef)));assert.deepEqual(JSON.parse(w.read(args.permissionRef)).independent_failure_policy,JSON.parse(JSON.stringify(failurePolicyRef)));return {policy_ref:failurePolicyRef};}}],
 ['./general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts],
 ['./wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs',{inspectMeaningAdoption:async()=>{w.calls.push('adoption');if(scenario==='adoption-refusal')throw Error('Authored adoption refusal');return w.realm(adoption);}}],
 ['./wholeflow-scope-expectation-alignment-v01/alignment-boundary.mjs',{inspectScopeExpectationAlignment:()=>{w.calls.push('scope');return s.inspect();}}],
 ['./wholeflow-prompt-overlay-v03/index.mjs',{inspectPromptBindings:()=>{w.calls.push('prompt');for(const ref of prompt.consumed_refs)w.read(ref);return w.realm(prompt);}}],
 ['./wholeflow-controller-proposal-v10/preflight.mjs',{inspectFormalCore:()=>{w.calls.push('formal-seam');return {candidate_sha256:'sealed-formal-boundary-only'};},inspectSourceManifest:preflight.inspectSourceManifest,inspectLocalChecks:preflight.inspectLocalChecks,inspectPlan:preflight.inspectPlan}],
 ['./wholeflow-observation-proof-v02/proof-contract.mjs',Object.fromEntries(Object.keys(exact).map(k=>[k,exact[k]]))],
 ['./wholeflow-observation-quality-v04/policy.mjs',{POLICY:'M1-FINAL-REVIEW-OBSERVATION-A-0.1',CHECKPOINT:'raw_final_review_before_adoption',choiceRef,inspectObservationPolicy:args=>{w.calls.push('policy');const p=w.realm(JSON.parse(w.read(args.policyRef)));assert.deepEqual(p.plan,args.planRef);assert.deepEqual(p.permission,args.permissionRef);assert.equal(p.choice,'A');return {status:'passed'};}}],
 ['./wholeflow-observation-wiring-v02/bindings.mjs',{wiringRef,inspectWiring:args=>{w.calls.push('wiring');assert.deepEqual(w.realm(JSON.parse(w.read(args.planRef))).wiring,wiringRef);assert.deepEqual(w.realm(JSON.parse(w.read(args.permissionRef))).wiring,wiringRef);return {status:'passed'};}}],
 ['./wholeflow-dispatch-proposal-v01/runtime.mjs',{verifyRuntimeSelection:async v=>{w.calls.push('runtime-selection');await Promise.resolve();if(scenario==='through-runtime-scope')w.put(s.metadata.P03_continuity.record_ref,Buffer.from('changed'));if(scenario==='through-runtime-prompt')w.put(bindingRef.record_ref,Buffer.from('changed'));if(scenario==='through-runtime-source')w.put(proofSources[0].record_ref,Buffer.from('changed'));return w.realm(v);}}],
 ['./wholeflow-independent-failure-v01/inspection-worker.mjs',{inspectExecutionAsync:async(args,options)=>{w.calls.push('worker');assert.equal(options.environmentRequired,false);return w.realm({status:'passed',authored_seam_only:true});}}],
 ]);
 let error=null;try{await w.load(driver,modules);}catch(e){error={message:e.message};}
 const coordinates=w.files.has(path.join(directory,'coordinates.json'))?JSON.parse(w.bytes(path.join(directory,'coordinates.json'))):null;
 const result={scenario,error,calls:w.calls,writes:w.writes,coordinates,plan:coordinates?JSON.parse(w.read(coordinates.args.planRef)):null,actual_model_calls:0,actual_auth_reads:0,actual_probe_calls:0,exact_source_executed_without_rewriting:true,original_scope_plan_source_local_proof_readers:true,formal_and_worker_runtime_seams:'authored_no_live_authority',real_actual_directory_created:false,source:fs.existsSync(driver)?descriptor(driver):null};
 if(process.env.M1_ENTRYPOINT_SEALED_OUTPUT)fs.writeFileSync(path.join(process.env.M1_ENTRYPOINT_SEALED_OUTPUT,process.pid+'-prepare-'+scenario+'.json'),json(result),{flag:'wx'});
 return result;
}
