// Authored orchestration only; exact entrypoint/helper bytes, no production runtime import.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {R,here,W,world,reportFixture,json,limits,descriptor} from './test-support.mjs';
import {diagnosticFixture} from './diagnostic-fixture.mjs';
export async function executeScenario(scenario){
 const diagnostic=scenario.startsWith('diagnostic-'),w=world(),f=reportFixture(w,diagnostic||scenario==='partial'?'partial':scenario==='quality'?'violation':'complete');
 if(diagnostic){const [,quality,count]=scenario.split('-');diagnosticFixture(w,f,quality,count==='known'?6:null);}
 const directory=path.join(R,'wholeflow-observation-actual-v01'),driver=path.join(R,'execute-observation-wholeflow-v02.mjs');
 const execution=w.put(driver,fs.existsSync(driver)?fs.readFileSync(driver):Buffer.from('missing'));
 const adoption={adoptionRef:w.record('adoption',{}),prerequisiteRef:w.record('prerequisite',{}),boundaryRef:w.record('adoption-boundary',{}),refs:{summary:w.record('meaning-summary',{}),root_review:w.record('root-review',{})}};
 const scope={status:'passed',planRef:w.record('fixed-plan',f.plan),prerequisiteRef:w.record('scope-prerequisite',{}),boundaryRef:w.record('scope-boundary',{}),summaryRef:w.record('scope-summary',{}),continuityRef:w.record('scope-continuity',{})};
 const p=JSON.parse(w.read(f.args.planRef));p.preparation_source=scope.planRef;w.put(f.args.planRef.record_ref,json(p));f.args.planRef=w.readPath(f.args.planRef.record_ref).descriptor;
 f.evaluation.result.plan=f.args.planRef;f.reportValue.plan=f.args.planRef;f.reportValue.rows.forEach(r=>{});
 // Rebind the fixture evaluation to the new immutable plan without making a live file.
 f.evaluation.artifact=w.record('evaluation',f.evaluation.result);f.reportValue.evaluation=f.evaluation.artifact;f.report.json=w.record('report',f.reportValue);f.report.report=w.realm(f.reportValue);
 const contract=w.record('report-contract',{files:[w.record('report-source',{})],checks:[]});
 const provenance={execution_driver:execution,meaning_adoption:adoption.adoptionRef,meaning_adoption_prerequisites:adoption.prerequisiteRef,meaning_adoption_boundary:adoption.boundaryRef,meaning_actual_summary:adoption.refs.summary,meaning_root_reason_review:adoption.refs.root_review,checker_alignment_prerequisite:scope.prerequisiteRef,checker_alignment_boundary:scope.boundaryRef,checker_alignment_result:w.record('alignment',scope),report_contract:contract};
 f.args.controlFile=path.join(directory,'control.json');f.args.localProofRef=w.record('proof',{});
 const coordinates={planned_conversations:156,args:f.args,provenance,...limits};w.put(path.join(directory,'coordinates.json'),json(coordinates));
 if(scenario==='before-adoption-change')w.put(adoption.prerequisiteRef.record_ref,Buffer.from('changed'));
 const processStub={argv:['node',driver],once(){},exitCode:undefined};w.context.process=processStub;
 const final=await w.load(path.join(R,'wholeflow-observation-entrypoint-'+(process.env.M1_DIAGNOSTIC_HELPER_VERSION??'v02'),'final-report.mjs'),new Map([['../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts]]));
 const modules=new Map([
 ['./general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs',w.artifacts],
 ['./wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs',{inspectMeaningAdoption:async()=>{w.calls.push('adoption');if(scenario==='adoption-refusal')throw Error('Authored adoption refusal');await Promise.resolve();if(scenario==='through-adoption-change')w.put(provenance.report_contract.record_ref,Buffer.from('changed'));return w.realm(adoption);}}],
 ['./wholeflow-scope-expectation-alignment-v01/alignment-boundary.mjs',{inspectScopeExpectationAlignment:()=>{w.calls.push('scope');return w.realm(scope);}}],
 ['./wholeflow-observation-wiring-v02/bindings.mjs',{wiringRef:f.args.wiringRef,inspectWiring:()=>{w.calls.push('wiring');if(scenario==='wiring-refusal')throw Error('Authored wiring refusal');return {status:'passed'};}}],
 ['./wholeflow-observation-quality-v04/policy.mjs',{inspectObservationPolicy:()=>{w.calls.push('policy');return {status:'passed'};}}],
 ['./wholeflow-observation-proof-v02/proof-contract.mjs',{inspectExactProof:()=>{w.calls.push('exact-proof');return {checks:8};},inspectExactCheck:()=>({tests:1})}],
 ['./wholeflow-controller-proposal-v10/preflight.mjs',{inspectLocalChecks:()=>({checks:8}),currentControl:()=>({authorized:scenario!=='control-refusal',action:'none'})}],
 ['./wholeflow-observation-wiring-v02/inspection-worker.mjs',{inspectExecutionAsync:async()=>{w.calls.push('preflight');if(scenario==='preflight-refusal')throw Error('Authored preflight refusal');return {status:'passed'};}}],
 ['./wholeflow-observation-wiring-v02/environment.mjs',{prepareWholeflowEnvironment:async()=>{w.calls.push('environment');return w.realm({artifact:w.record('environment',{}),result:{status:scenario==='environment-refusal'?'unavailable':'passed',actual_model_calls:0,proof:w.record('environment-proof',{})}});}}],
 ['./wholeflow-observation-wiring-v02/runner.mjs',{runPairSchedule:async()=>{w.calls.push('runner');return w.realm(f.evaluation);}}],
 ['./wholeflow-observation-wiring-v02/report.mjs',{saveWholeflowReport:async()=>{w.calls.push('save-start');await Promise.resolve();if(scenario==='save-error')throw Error('Authored async save failure');if(scenario==='save-divergence')f.report.report.counts.valid=155;if(scenario==='source-through-save')w.put(provenance.report_contract.record_ref,Buffer.from('changed'));w.calls.push('save-end');return w.realm(f.report);}}],
 ['./wholeflow-observation-entrypoint-v02/final-report.mjs',{inspectFinalReport:args=>{w.calls.push('final-report');assert.ok(w.calls.includes('save-end'),'Save was not awaited');return final.inspectFinalReport(args);}}],
 ]);
 let error=null;try{await w.load(driver,modules);}catch(e){error={message:e.message};}
 const summary=w.files.has(path.join(directory,'driver-summary.json'))?JSON.parse(w.bytes(path.join(directory,'driver-summary.json'))):null;
 const result={scenario,error,summary,calls:w.calls,writes:w.writes,exit_code:processStub.exitCode??null,actual_model_calls:0,actual_auth_reads:0,actual_probe_calls:0,exact_source_executed_without_rewriting:true,real_actual_directory_created:false,source:fs.existsSync(driver)?descriptor(driver):null,...(diagnostic?{diagnostic_history:JSON.parse(w.read(f.evaluation.artifact)).rows[0]}:{})};
 if(process.env.M1_ENTRYPOINT_SEALED_OUTPUT)fs.writeFileSync(path.join(process.env.M1_ENTRYPOINT_SEALED_OUTPUT,'execute-'+scenario+'.json'),json(result),{flag:'wx'});
 return result;
}
