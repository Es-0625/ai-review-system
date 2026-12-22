// One fresh fixed156 observation run. Exit zero means complete trustworthy observations only.
import fs from 'node:fs';
import {routingHoldPolicyRef,inspectRoutingHoldPolicy} from '../../wholeflow-routing-boundary-proposal-v01/controller/routing-hold-policy.mjs';
import {inspectExecutionAuthorization} from '../../wholeflow-routing-boundary-proposal-v01/entrypoint/authorization.mjs';
import {policyRef as failurePolicyRef,inspectFailurePolicy} from '../../wholeflow-routing-boundary-proposal-v01/controller/policy.mjs';
import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {ArtifactStore,readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectMeaningAdoption} from '../../wholeflow-policy05-entrypoint-local-v01/adoption-boundary.mjs';
import {inspectScopeExpectationAlignment} from '../../wholeflow-scope-expectation-alignment-v01/alignment-boundary.mjs';
import {inspectLocalChecks,currentControl} from '../../wholeflow-controller-proposal-v10/preflight.mjs';
import {inspectExactProof,inspectExactCheck} from '../../wholeflow-observation-proof-v02/proof-contract.mjs';
import {inspectObservationPolicy} from '../../wholeflow-observation-quality-v04/policy.mjs';
import {inspectWiring,wiringRef} from '../../wholeflow-observation-wiring-v02/bindings.mjs';
import {inspectExecutionAsync} from '../../wholeflow-routing-boundary-proposal-v01/controller/inspection-worker.mjs';
import {prepareWholeflowEnvironment} from '../../wholeflow-routing-boundary-proposal-v01/entrypoint/environment.mjs';
import {runPairSchedule} from '../../wholeflow-routing-boundary-proposal-v01/controller/runner.mjs';
import {saveWholeflowReport} from '../../wholeflow-routing-boundary-proposal-v01/controller/report.mjs';
import {inspectFinalReport} from '../../wholeflow-routing-boundary-proposal-v01/entrypoint/final-report.mjs';
import {pathToFileURL} from 'node:url';
import {inspectExecutableCoordinates} from '../activation.mjs';
export {inspectExecutableCoordinates};

// Future driver: never invoked by importing this module or by preparation.
export async function executeActivated(){
const r=resolve(import.meta.dirname,'../..'),packageDirectory=resolve(import.meta.dirname,'..'),directory=join(packageDirectory,'actual-v01');
assert.equal(process.argv.length,2,'This fixed driver accepts no overrides');
const coordinates=JSON.parse(fs.readFileSync(join(directory,'coordinates.json')));inspectExecutableCoordinates(coordinates);const args=coordinates.args,roots=args.roots;
const read=ref=>JSON.parse(readArtifact(ref,{roots}));
assert.equal(args.executionMode,'live');assert.equal(coordinates.planned_conversations,156);assert.deepEqual(args.wiringRef,wiringRef);
const refs=Object.values(coordinates.provenance).filter(v=>v?.record_ref);
const recheckProvenance=()=>{for(const ref of refs)readArtifact(ref,{roots});};
recheckProvenance();assert.equal(coordinates.provenance.execution_driver.record_ref,resolve(import.meta.filename));
const adoption=await inspectMeaningAdoption(coordinates.provenance.meaning_adoption.record_ref);
recheckProvenance();
for(const [key,actual]of Object.entries({meaning_adoption:adoption.adoptionRef,meaning_adoption_prerequisites:adoption.prerequisiteRef,meaning_adoption_boundary:adoption.boundaryRef,meaning_actual_summary:adoption.refs.summary,meaning_root_reason_review:adoption.refs.root_review}))assert.deepEqual(coordinates.provenance[key],actual);
const alignment=inspectScopeExpectationAlignment();
assert.deepEqual(alignment.prerequisiteRef,coordinates.provenance.checker_alignment_prerequisite);assert.deepEqual(alignment.boundaryRef,coordinates.provenance.checker_alignment_boundary);assert.deepEqual(alignment,read(coordinates.provenance.checker_alignment_result));
const authorization=inspectExecutionAuthorization({authorizationPath:coordinates.provenance.execution_authorization.record_ref,roots,sourceManifestRef:args.sourceManifestRef,preparationSource:alignment.planRef});
assert.deepEqual(authorization.authorizationRef,coordinates.provenance.execution_authorization);assert.deepEqual(read(args.permissionRef).execution_authorization,authorization.authorizationRef);
const fixed=read(alignment.planRef),plan=read(args.planRef);assert.deepEqual(plan.execution_authorization,authorization.authorizationRef);assert.deepEqual(plan.preparation_source,alignment.planRef);assert.deepEqual(plan.cases,fixed.cases);assert.deepEqual(plan.schedule,fixed.schedule);
function control(){inspectExecutableCoordinates(coordinates);inspectFailurePolicy(args);inspectRoutingHoldPolicy(args);assert.deepEqual(coordinates.provenance.independent_failure_policy,failurePolicyRef);
 assert.deepEqual(inspectExecutionAuthorization({authorizationPath:authorization.authorizationRef.record_ref,roots,sourceManifestRef:args.sourceManifestRef,preparationSource:alignment.planRef}),authorization);const current=currentControl(args.controlFile,args);assert.equal(current.authorized,true,'Current control revoked');assert.equal(current.action,'none','Current control stopped');}
function reportContract(){
 recheckProvenance();const contract=read(coordinates.provenance.report_contract);for(const ref of contract.files)readArtifact(ref,{roots});
 const manifest=read(args.sourceManifestRef);for(const check of contract.checks)inspectExactCheck(check,manifest.files,roots);return contract;
}
control();inspectWiring(args);inspectObservationPolicy(args);inspectLocalChecks(args.localProofRef,args.sourceManifestRef,roots);inspectExactProof(args.localProofRef,args.sourceManifestRef,roots);reportContract();
await inspectExecutionAsync(args,{environmentRequired:false});
recheckProvenance();assert.deepEqual(inspectScopeExpectationAlignment(),alignment);control();inspectWiring(args);inspectObservationPolicy(args);reportContract();
// All adoption/source/scope/permission/Worker checks precede new driver output and auth.
const store=new ArtifactStore(join(directory,'driver-records'));
fs.writeFileSync(join(directory,'driver-started.json'),JSON.stringify({started_at:new Date().toISOString(),planned_conversations:156,automatic_retries:0},null,2)+'\n',{flag:'wx'});
const abort=new AbortController();process.once('SIGINT',()=>abort.abort(new Error('Operator interrupted observation evaluation')));
let environment=null,evaluation=null,report=null,validation={status:'not_run'},failure=null;
try{
 environment=await prepareWholeflowEnvironment({...args,signal:abort.signal});store.append('environment-return',environment);
 if(environment.result.status==='passed'){
  evaluation=await runPairSchedule({...args,environmentRef:environment.result.proof,signal:abort.signal});store.append('evaluation-return',evaluation);
  reportContract();validation={status:'pending'};
  report=await saveWholeflowReport({evaluationRef:evaluation.artifact,roots,directory:join(directory,'report-records')});
  // The async reporter supplies its own final evidence barrier. The driver additionally
  // verifies current bound report sources and exact returned/saved descriptors after await.
  reportContract();control();
  store.append('report-return',{json:report?.json??null,markdown:report?.markdown??null});
  validation=inspectFinalReport({args,evaluation,saved:report});store.append('report-validation',validation);
 }
}catch(error){failure={code:error.code??null,message:error.message,inspection:error.inspection??null};if(validation.status==='pending')validation={status:'failed',reason:error.message};store.append('driver-failure',failure);}
const observationsCompleted=!failure&&validation.status==='passed'&&validation.observations_completed===true;
const recordedCalls=evaluation?evaluation.result.actual_model_calls:environment?.result.actual_model_calls??null;
const summary={schema_version:'M1-WHOLEFLOW-OBSERVATION-DRIVER-0.1',status:observationsCompleted?'observations_complete':'unavailable',
 independent_failure_policy:failurePolicyRef,routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',planned_conversations:156,environment:environment?.artifact??null,evaluation:evaluation?.artifact??null,report:report?{json:report.json??null,markdown:report.markdown??null}:null,
 counts:validation.counts??null,quality_counts:validation.quality_counts??null,actual_model_calls:validation.status==='passed'?validation.actual_model_calls:evaluation?null:recordedCalls,
 recorded_actual_model_calls:recordedCalls,evaluation_status:evaluation?.result.status??null,
 evaluation_observations_completed:evaluation?.result.status==='valid'&&evaluation.result.rows?.length===156&&evaluation.result.rows.every(r=>r.status==='valid'),
 observations_completed:observationsCompleted,quality_status:validation.quality_status??'unavailable',overall_quality_pass:validation.overall_quality_pass??null,
 execution_success_claim:false,report_validation:validation,failure,automatic_retries:0,whole_execution_deadline_ms:null,budget_mode:'record_only',
 exit_semantics:'0 means all156 current observations and saved reports verified; 1 means incomplete or unavailable. Neither means quality, adoption, user approval or M1 success.',
 R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false};
fs.writeFileSync(join(directory,'driver-summary.json'),JSON.stringify(summary,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({phase:'driver_terminal',status:summary.status,counts:summary.counts,quality_status:summary.quality_status,actual_model_calls:summary.actual_model_calls,M1_complete:false}));
process.exitCode=observationsCompleted?0:1;

}
if(process.argv[1]&&pathToFileURL(resolve(process.argv[1])).href===import.meta.url)await executeActivated();
