import assert from 'node:assert/strict';
import {mkdirSync} from 'node:fs';
import {join,resolve,dirname} from 'node:path';
import {createWholeflowTransportFactory} from '../wholeflow-dispatch-connection-proposal-v01/factory.mjs';
import {ArtifactStore,readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {inspectPromptBindings,snapshotRequest,validateContext,problem,blocking,deriveSummaryStatus} from './contract.mjs';
import {readTransportEvidence,collectFailedTransportEvidence,readPromptTrace,readPromptTraceSummary} from './trace.mjs';
import {freeze} from './materials.mjs';
const clone=structuredClone;
const allowed=value=>value?.status==='passed'&&value.authorized===true&&value.action==='none'&&value.source_bindings==='passed'&&value.local_proof==='passed'&&value.environment==='passed';
const contextFields=['role','arm','index','turn_index','turn_id'];
const cleanContext=value=>Object.fromEntries(contextFields.map(k=>[k,value[k]]));

/** No live authority is created here. The original inspected controller remains required. */
export function createPromptOverlayFactory(options){
 const permitted=['directory','traceDirectory','workingDirectory','executionMode','roots','readCurrent','readCurrentSync','liveAuthorization','runtimeSelection','localRunnerFactory'];
 for(const key of Object.keys(options))assert.ok(permitted.includes(key),'Unsupported factory option: '+key);
 assert.equal(typeof options.traceDirectory,'string','Separate traceDirectory required');
 const initial=inspectPromptBindings(),roots=[...options.roots],executionMode=options.executionMode;
 const runtimeSelection=options.runtimeSelection===undefined?undefined:freeze(clone(options.runtimeSelection)),permission=options.liveAuthorization?clone(options.liveAuthorization):null;
 const permissionBytes=permission?readArtifact(permission,{roots}):null,contexts=new Map(),traces=new Map(),factoryFailures=[];let sequence=0,pendingFactories=0,pendingInvocations=0,finishedRef=null,summaryRef=null;
 const checkSources=()=>{const now=inspectPromptBindings();assert.deepEqual(now.bindingRef,initial.bindingRef);assert.deepEqual(now.sourceLockRef,initial.sourceLockRef);if(permission)assert.deepEqual(readArtifact(permission,{roots}),permissionBytes,'Execution permission changed');return now;};
 const checkContext=ctx=>assert.deepEqual(cleanContext(ctx),contexts.get(ctx.index),'Original factory context differs from allocated role context');
 const readCurrent=async ctx=>{checkContext(ctx);checkSources();const value=await options.readCurrent(ctx);checkSources();return value;};
 const readCurrentSync=ctx=>{checkContext(ctx);checkSources();const value=options.readCurrentSync(ctx);assert.ok(!value?.then,'Final control reader must be synchronous');checkSources();return value;};
 // The only production base is the original factory. Its live runner and permission guards run before trace allocation.
 const base=createWholeflowTransportFactory({directory:options.directory,workingDirectory:options.workingDirectory,executionMode,roots,readCurrent,readCurrentSync,liveAuthorization:permission,runtimeSelection,localRunnerFactory:options.localRunnerFactory});
 const traceDirectory=resolve(options.traceDirectory);assert.notEqual(traceDirectory,resolve(options.directory));mkdirSync(dirname(traceDirectory),{recursive:true});mkdirSync(traceDirectory);
 const store=new ArtifactStore(join(traceDirectory,'records')),readRoots=[...roots,traceDirectory,resolve(options.directory)];
 function currentAfter(ctx,signal){const value=readCurrentSync({...ctx,phase:'prompt_trace_complete'});assert.equal(allowed(value),true,'Current control blocks prompt trace completion');if(signal?.aborted)throw Object.assign(new Error('Cancelled before prompt trace completion'),{code:'CANCELLED'});}
 function rowFor(index){return base.records().find(row=>row.index===index);}
 async function factory(args){
  assert.equal(finishedRef,null,'Factory already finished');
  try{validateContext(args);checkSources();}catch(error){factoryFailures.push(problem(error));throw error;}
  const ctx=freeze({role:args.role,arm:args.arm,index:++sequence,turn_index:args.turn_index??null,turn_id:args.turn_id??null});contexts.set(ctx.index,ctx);
  let transport;
  pendingFactories++;
  try{transport=await base.factory(args);checkSources();}catch(error){factoryFailures.push(problem(error));throw error;}finally{pendingFactories--;}
  const state={context:ctx,status:'not_run',trace_ref:null};traces.set(ctx.index,state);let invoked=false;
  return {kind:transport.kind,async invoke(args){
   assert.equal(finishedRef,null,'Factory already finished');assert.equal(invoked,false,'A role transport may be invoked once');invoked=true;pendingInvocations++;
   // No await occurs before these copies and exact original-byte checks.
   let snapshot=null,response=null,primary=null,saved=null;
   let trace={schema_version:'M1-PROMPT-OVERLAY-TRACE-0.1',context:ctx,execution_mode:executionMode,binding_ref:initial.bindingRef,source_lock_ref:initial.sourceLockRef,status:'failed',overlay_applied:!!initial.bindings.roles[ctx.role],original_system:null,effective_system:null,full_instructions:null,schema:null,input:null,transport_ref:null,actual_model_calls:0,simulated_model_calls:0,saved_wire:null,verification_error:null,automatic_retries:0,caller_package_semantics:'caller_original_not_effective_wire'};
   try{
    snapshot=snapshotRequest(args,ctx.role,checkSources());
    trace.original_system=store.writeBytes('caller-original-system',snapshot.system,'txt');trace.effective_system=store.writeBytes('effective-system',snapshot.effective,'txt');trace.full_instructions=store.writeBytes('full-instructions',snapshot.full,'txt');trace.schema=store.writeBytes('output-schema',snapshot.schema,'json');trace.input=store.writeBytes('model-input',snapshot.input,'json');
    const event=snapshot.outgoing.onEvent;
    snapshot.outgoing.onEvent=async value=>{checkSources();await event?.(value);checkSources();};
    response=await transport.invoke(snapshot.outgoing);
    checkSources();saved=readTransportEvidence({transportRef:response.transport_record,context:ctx,executionMode,expected:snapshot,roots:readRoots,response});trace.saved_wire=saved.saved_wire;
    currentAfter(ctx,snapshot.outgoing.signal);
    trace.status='passed';
   }catch(error){primary=error;response??=error.response??null;trace.status=problem(error).status;trace.verification_error=problem(error);}
   const originalRow=rowFor(ctx.index);
   trace.transport_ref=response?.transport_record??originalRow?.transport_record??null;
   trace.actual_model_calls=response?response.actual_model_calls:originalRow?originalRow.actual_model_calls:null;
   trace.simulated_model_calls=response?response.simulated_model_calls:originalRow?originalRow.simulated_model_calls:null;
   if(primary&&trace.transport_ref){
    const failedEvidence=collectFailedTransportEvidence({transportRef:trace.transport_ref,roots:readRoots});trace.saved_wire=failedEvidence.saved_wire;
    if(failedEvidence.issues.length){trace.status='unavailable';trace.verification_error={status:'unavailable',code:'FAILED_EVIDENCE_UNAVAILABLE',message:failedEvidence.issues.join('; ')};}
   }
   state.status=trace.status;
   try{
    state.trace_ref=store.append('prompt-trace',trace);
    // A saved passed label is insufficient: read the entire bound path again.
    readPromptTrace({ref:state.trace_ref,roots:readRoots,expectedContext:ctx,expectedTransportRef:trace.transport_ref});
    checkSources();if(!primary)currentAfter(ctx,snapshot.outgoing.signal);
   }catch(error){
    state.status=problem(error).status;
    const failed={...trace,status:state.status,verification_error:problem(error)};
    try{state.trace_ref=store.append('prompt-trace-failure',failed);}catch{state.trace_ref=null;state.status='unavailable';}
    primary??=error;
   }
   pendingInvocations--;
   if(primary){if(response&&!primary.response)primary.response=response;throw primary.response?primary:blocking('Prompt overlay blocked: '+primary.message,primary,response);}
   return response;
  }};
 }
 const records=()=>base.records();
 const traceRecords=()=>clone([...traces.values()].sort((a,b)=>a.context.index-b.context.index));
 function finish(){checkSources();assert.equal(pendingFactories+pendingInvocations,0,'Cannot finish while factory allocation or invocation is pending');assert.ok(!base.records().some(row=>row.status==='running'),'Cannot finish while a transport is running');finishedRef??=base.finish();return clone(finishedRef);}
 function finishTrace(originalFactoryRef){
  checkSources();assert.equal(pendingFactories+pendingInvocations,0,'Cannot finish trace while factory allocation or invocation is pending');assert.ok(finishedRef,'Call original finish first');assert.deepEqual(originalFactoryRef,finishedRef,'Original finish reference required');
  if(summaryRef){readPromptTraceSummary({ref:summaryRef,roots:readRoots,originalFactoryRef:finishedRef});return clone(summaryRef);}
  const original=JSON.parse(readArtifact(finishedRef,{roots:readRoots})),entries=traceRecords();
  assert.equal(entries.length,original.roles.length,'Missing role trace');assert.ok(entries.every(entry=>entry.trace_ref||entry.status==='not_run'),'Trace persistence unavailable');
  const status=deriveSummaryStatus(entries.map(entry=>entry.status),factoryFailures);
  summaryRef=store.append('prompt-trace-summary',{schema_version:'M1-PROMPT-OVERLAY-SUMMARY-0.1',binding_ref:initial.bindingRef,source_lock_ref:initial.sourceLockRef,original_factory_ref:finishedRef,execution_mode:executionMode,entries,factory_failures:factoryFailures,actual_model_calls:original.actual_model_calls,simulated_model_calls:original.simulated_model_calls,status,automatic_retries:0,integration_complete:false,user_final:'not_run',approval_expanded:false});
  readPromptTraceSummary({ref:summaryRef,roots:readRoots,originalFactoryRef:finishedRef});return clone(summaryRef);
 }
 return {factory,records,traceRecords,finish,finishTrace};
}
