import {resolve,join} from 'node:path';
import {readPath,readArtifact,ArtifactStore,EvidenceError} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {candidateSnapshot} from './preflight.mjs';
import {inspectEnvironmentBundle} from './environment.mjs';
import {loadComparisonPlan} from './comparison-plan.mjs';
const requireValue=(ok,message)=>{if(!ok)throw new EvidenceError(message,'unavailable');};
export async function preflightComparison(options){
 const directory=resolve(options.directory),bundleDirectory=resolve(options.bundleDirectory??join(import.meta.dirname,'../..'));
 const roots=[bundleDirectory,directory,...(options.roots??[])],checks=[];
 const check=(id,fn)=>{try{const value=fn();checks.push({id,status:'passed'});return value;}catch(e){checks.push({id,status:e.status??'failed',reason:e.message});return null;}};
 const plan=check('FIXED_PLAN',()=>loadComparisonPlan(options.planDirectory,{bundleDirectory}));
 const snapshot=candidateSnapshot(join(bundleDirectory,'candidate'));
 let environment=null;
 if(options.executionMode==='live'){
  check('LIVE_AUTHORIZATION',()=>{
   requireValue(options.authorizationRef,'Current comparison authorization missing');
   const a=strictParse(readArtifact(options.authorizationRef,{roots}));
   requireValue(a.schema_version==='N05-COMPARISON-AUTHORIZATION-0.1'&&a.source_kind==='user_message'&&a.live_evaluation===true&&a.scope==='fixed_output_meaning_only'&&a.planned===36&&a.generation_calls===0,'Comparison scope/authority mismatch');
   requireValue(plan&&a.plan_sha256===plan.plan_sha256&&a.candidate_sha256===snapshot.sha256&&resolve(a.directory??'')===directory,'Comparison authorization bindings differ');readArtifact(a.user_message,{roots});
  });
  check('LOCAL_CHECK',()=>{
   requireValue(options.localCheckRef,'Current full local proof missing');
   const proof=strictParse(readArtifact(options.localCheckRef,{roots})),raw=strictParse(readArtifact(proof.raw_test_record,{roots}));
   requireValue(proof.candidate_sha256===snapshot.sha256&&proof.exit_code===0&&proof.failed===0&&proof.actual_model_calls===0&&proof.test_count>=585,'Local proof differs');
   requireValue(raw.full_suite===true&&raw.candidate_sha256===snapshot.sha256&&raw.candidate_sha256_after===snapshot.sha256&&raw.exit_code===0&&raw.failed===0&&raw.actual_model_calls===0&&raw.test_count===proof.test_count,'Raw local proof differs');
  });
  check('LIVE_ENVIRONMENT',()=>{
   requireValue(options.environmentEvidenceRef&&plan,'Current environment evidence missing');
   environment=strictParse(readArtifact(options.environmentEvidenceRef,{roots}));
   const rows=inspectEnvironmentBundle({environment,runDirectory:directory,planHash:plan.plan_sha256,codeHash:snapshot.sha256,roots});checks.push(...rows);requireValue(rows.length>0&&rows.every(x=>x.status==='passed'),'Current environment checks not passed');
  });
  check('LIVE_CONTROL',()=>{requireValue(options.controlFile,'Explicit current user control file required');readPath(options.controlFile,{roots});});
  check('LIVE_TRANSPORT',()=>requireValue(options.transportFactory===undefined,'Live comparisons use the pinned transport, not an injected factory'));
 }
 const status=checks.some(x=>x.status==='failed')?'failed':checks.some(x=>x.status!=='passed')?'unavailable':'passed';
 const record={schema_version:'N05-COMPARISON-PREFLIGHT-0.1',status,execution_mode:options.executionMode,plan_sha256:plan?.plan_sha256??null,historical_bundle_sha256:plan?.historical_bundle_sha256??null,candidate_sha256:snapshot.sha256,checks,actual_model_calls:0};
 const artifact=new ArtifactStore(join(directory,'records')).append('comparison-preflight',record);
 return {plan,environment,roots,bundleDirectory,record,artifact};
}
