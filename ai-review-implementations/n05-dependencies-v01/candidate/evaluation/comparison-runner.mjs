import {readFileSync,readdirSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readPath,readArtifact,EvidenceError,clone} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {loadHistoricalEvaluator} from './comparison-bundle.mjs';
import {createN05Transport} from '../transport/n05.mjs';
import {createControlMonitor} from './control-monitor.mjs';
import {runSchedule} from './controller.mjs';
import {preflightComparison} from './comparison-preflight.mjs';
import {checkComparisonEvidence,readComparisonTransport} from './comparison-evidence.mjs';
import {summarizeComparison,renderComparison} from './comparison-report.mjs';
import {candidateSnapshot} from './preflight.mjs';
import {loadComparisonPlan} from './comparison-plan.mjs';
import {readSavedComparison} from './comparison-cache.mjs';

function controlMonitor(options,plan,roots,store){
 const neutral={schema_version:'N05-COMPARISON-CONTROL-0.1',action:'none',authorized:true,plan_sha256:plan.plan_sha256,revision:1};
 let latest=neutral;
 const read=()=>{
  if(options.signal?.aborted)return {...latest,action:'cancel'};
  const value=options.controlFile?strictParse(readPath(options.controlFile,{roots}).bytes):clone(neutral);
  if(value.schema_version!==neutral.schema_version||!['none','pause','cancel','change'].includes(value.action)||typeof value.authorized!=='boolean'||value.plan_sha256!==plan.plan_sha256||value.revision!==1)throw new EvidenceError('Current comparison control malformed or stale','unavailable');
  latest=value;return value;
 };
 const inspect=c=>({row:{status:c.action==='none'&&c.authorized?'passed':'unavailable'},reason_code:c.action==='cancel'?'user_cancelled':c.action!=='none'?'user_'+c.action:'authorization_revoked'});
 const monitor=createControlMonitor({signal:options.signal,enabled:!!options.controlFile,readCurrent:read,readPriority:read,updateCurrent:async()=>null,applyUpdate:()=>{},inspect});
 return {...monitor,snapshot:monitor.snapshot,observe:monitor.observe,track:monitor.track,dispose:monitor.dispose,signal:monitor.signal,isInterrupted:()=>monitor.interrupted,
  gate(checkpoint){const c=monitor.snapshot(),ok=inspect(c).row.status==='passed';store.append('comparison-control',{checkpoint,control:c,status:ok?'passed':'unavailable'});return ok;},
  terminal(){try{const c=monitor.snapshot();return c.action==='cancel'?'cancelled':'on_hold';}catch{return 'on_hold';}}};
}
const counts=(rows,key,mode)=>{
 if(key===(mode==='simulation'?'actual_model_calls':'simulated_model_calls'))return 0;
 if(rows.some(r=>r[key]===null||r.status!=='not_run'&&!Object.hasOwn(r,key)))return null;
 return rows.reduce((n,r)=>n+(r[key]??0),0);
};
export async function runMeaningComparison(options){
 if(options.protocol==='m07-0.3')return (await import('../controller-v03/runner.mjs')).runControllerV03(options);
 if(Object.hasOwn(options,'protocol'))throw new TypeError('Unknown explicit comparison protocol');
 if(options.bundleDirectory&&resolve(options.bundleDirectory)!==resolve(import.meta.dirname,'../..'))throw new TypeError('Runner must use its loaded comparison code bundle');
 if(!['simulation','live'].includes(options.executionMode))throw new TypeError('Explicit simulation/live execution mode required');
 if(['slotIds','sourceIds','repetitions'].some(k=>Object.hasOwn(options,k)))throw new TypeError('Fixed 36 schedule cannot be filtered');
 if(options.executionMode==='simulation'&&typeof options.transportFactory!=='function')throw new TypeError('Simulation requires an explicit local transport factory');
 const root=resolve(options.directory),store=new ArtifactStore(join(root,'records'));
 const pre=await preflightComparison(options),{plan,roots}=pre;
 const result={schema_version:'N05-MEANING-COMPARISON-RUN-0.1',execution_mode:options.executionMode,preflight:pre.record,preflight_record:pre.artifact,status:'on_hold',rows:[],actual_model_calls:0,simulated_model_calls:0,user_final:'not_run',model_accuracy:options.executionMode==='simulation'?'not_evaluated_simulation_only':'pending_user_confirmation',generation_model_calls:0};
 if(pre.record.status!=='passed'){result.artifact=store.append('comparison-result',result);return result;}
 const binding={historical_bundle_sha256:plan.historical_bundle_sha256,plan_sha256:plan.plan_sha256,candidate_sha256:pre.record.candidate_sha256,execution_mode:options.executionMode,authorization:options.authorizationRef??null,control_file:options.controlFile?resolve(options.controlFile):null};
 const createTransport=options.transportFactory??(({directory})=>createN05Transport({executionMode:'live',artifactDirectory:directory,workingDirectory:root,runtimeSelection:pre.environment.runtime_selection,liveAuthorized:true}));
 const saved=()=>readSavedComparison({schedule:plan.schedule,directory:join(root,'execution'),binding,roots,store,executionMode:options.executionMode});
 const cache=saved();let rawRows=cache.rows;
 if(cache.issues.length)result.cache_failures=cache.issues;
 else try{rawRows=await runSchedule({slots:plan.schedule,directory:join(root,'execution'),binding,signal:options.signal,execute:async(slot,directory)=>{
  const source=plan.sources.find(s=>s.source_id===slot.source_id),variant=plan.variants[slot.evaluator],events=new ArtifactStore(join(directory,'events')),actors=[];
  const monitor=controlMonitor(options,plan,roots,events),meaningDirectory=join(directory,'meaning');
  let provider=null,evidence=null,row={...slot,status:'failed',validity:'unavailable',verdicts:null,m07_assessment:null,evidence:null,trusted_actors:actors,dependency_refs:[],original_output_sha256:source.outputRef.sha256,common_input_sha256:source.common_input_sha256,actual_model_calls:0,simulated_model_calls:0,user_final:'not_run',halt_remaining:false,halt_reason:null};
  try{
   if(!monitor.gate('before_evaluator'))throw new EvidenceError('Current user control blocks comparison','unavailable');
   const currentPlan=loadComparisonPlan(options.planDirectory,{bundleDirectory:pre.bundleDirectory});
   if(candidateSnapshot(join(pre.bundleDirectory,'candidate')).sha256!==binding.candidate_sha256||currentPlan.plan_sha256!==binding.plan_sha256||currentPlan.historical_bundle_sha256!==binding.historical_bundle_sha256)throw new EvidenceError('Code/plan/historical bundle changed after preflight');
   const base=createTransport({slot,role:'meaning',directory:join(directory,'transport'),executionMode:options.executionMode});
   if(base?.kind!==(options.executionMode==='live'?'live_model':'local_simulation'))throw new EvidenceError('Comparison transport kind differs');
   const observeTransport=response=>{
    try{
     if(!response?.transport_record)throw new EvidenceError('Transport completion evidence unavailable','unavailable');
     const observation=readComparisonTransport(response.transport_record,{roots});
     row.transport_terminal_unknown=observation.terminal_unknown;row.dependency_refs.push(...observation.refs);
    }catch(e){row.transport_terminal_unknown=true;row.transport_observation_error=e.message;}
   };
   const transport={...base,invoke:args=>monitor.track(async()=>{
    try{const response=await base.invoke(args);observeTransport(response);return response;}
    catch(e){observeTransport(e.response);throw e;}
   })};
   const evaluator=await loadHistoricalEvaluator(variant);
   provider=evaluator.createMeaningProvider({planDirectory:variant.planDirectory,oracle:variant.oracle,transport,directory:meaningDirectory,roots,trustedActors:actors,executionMode:options.executionMode,signal:monitor.signal,beforeRequest:async()=>monitor.gate('before_request'),beforeDispatch:()=>monitor.gate('before_dispatch'),onEvent:event=>options.onEvent?.({slot,event})});
   evidence=await provider({request_identity:source.inputValue.request_identity,inputRef:source.inputRef,outputRef:source.outputRef,reportRef:null});
   row.evidence=evidence;Object.assign(row,await checkComparisonEvidence({row,source,variant,roots,executionMode:options.executionMode}));row.status='completed';
   if(!monitor.gate('after_evaluator'))throw new EvidenceError('Current user control blocks evaluation adoption','unavailable');
  }catch(e){row.validity=e.status??'failed';row.error=e.message;row.status='failed';}
  finally{
   if(provider){row.meaning_usage=clone(provider.stats);row.actual_model_calls=provider.stats.actual_model_calls;row.simulated_model_calls=provider.stats.simulated_model_calls;}
   try{for(const name of readdirSync(meaningDirectory))row.dependency_refs.push(readPath(join(meaningDirectory,name),{roots}).descriptor);}catch(e){if(e.code!=='ENOENT'){row.validity='unavailable';row.error=e.message;}}
   if(row.transport_terminal_unknown){row.original_validity=row.validity;row.validity='unknown';row.status='unknown';row.halt_remaining=true;row.halt_reason='Dispatched evaluation terminal or transport evidence is unconfirmed; no automatic continuation';}
   if(monitor.isInterrupted()){row.original_validity=row.validity;row.validity='unavailable';row.status=monitor.terminal();row.halt_remaining=true;row.halt_reason='Current user control or observation stopped remaining comparison';}
   monitor.dispose();
  }
  return row;
 }});}catch(e){
  result.controller_failure=store.append('comparison-schedule-failure',{status:e.status??'unavailable',message:e.message,automatic_retry:false});
  const observed=saved();rawRows=observed.rows;result.cache_failures=observed.issues;
 }
 const current=[];
 for(const original of rawRows){
  const slot=plan.schedule.find(s=>s.slot_id===original.slot_id),row={...slot,...clone(original),user_final:'not_run'};
  if(!row.validity)row.validity=row.status==='unknown'?'unknown':row.status==='not_run'?'not_run':'unavailable';
  if(row.status==='not_run'){row.actual_model_calls=0;row.simulated_model_calls=0;}
  if(row.status==='unknown'){if(!Object.hasOwn(row,'actual_model_calls'))row.actual_model_calls=options.executionMode==='simulation'?0:null;if(!Object.hasOwn(row,'simulated_model_calls'))row.simulated_model_calls=options.executionMode==='simulation'?null:0;}
  if(row.evidence||row.dependency_refs?.length){try{
   const checked=await checkComparisonEvidence({row,source:plan.sources.find(s=>s.source_id===slot.source_id),variant:plan.variants[slot.evaluator],roots,executionMode:options.executionMode});
   if(row.status==='completed')Object.assign(row,checked);
  }catch(e){row.original_validity=row.original_validity??row.validity;row.validity=e.status??'failed';row.error=e.message;row.current_evidence_check=store.append('comparison-recheck-failure',{slot_id:row.slot_id,status:row.validity,message:e.message,original});}}
  row.validity_reason=row.error??row.transport_observation_error??null;current.push(row);
 }
 result.rows=current;result.actual_model_calls=counts(current,'actual_model_calls',options.executionMode);result.simulated_model_calls=counts(current,'simulated_model_calls',options.executionMode);
 result.status=current.some(r=>['unknown','not_run','on_hold','cancelled'].includes(r.status))?'incomplete':'finished';
 result.summary=summarizeComparison({schedule:plan.schedule,rows:current,expectations:plan.expectations,executionMode:options.executionMode});
 result.comparison_report=store.writeBytes('comparison-report',renderComparison(result.summary),'md');
 result.artifact=store.append('comparison-result',result);return result;
}
