import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {prepared as originalPrepared} from '../wholeflow-observation-integration-v02/fixtures.mjs';
import {jsonBytes,readPath} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';

export function prepared(config={}){
 const p=originalPrepared(config),baseFactory=p.args.localRunnerFactory;
 const policy=readPath(join(import.meta.dirname,'policy.json'),{roots:p.roots}).descriptor;
 p.plan.independent_failure_policy=policy;p.args.planRef=p.store.append('independent-plan',p.plan);
 p.args.permissionRef=p.store.append('independent-permission',{...p.read(p.args.permissionRef),independent_failure_policy:policy});
 Object.assign(p.control,{plan:p.args.planRef,permission:p.args.permissionRef});p.saveControl();
 Object.assign(p.policy,{plan:p.args.planRef,permission:p.args.permissionRef});p.args.policyRef=p.store.append('independent-observation-policy',p.policy);
 p.failureCalls=[];
 p.args.localRunnerFactory=async ctx=>{
  const base=await baseFactory(ctx);
  return async wire=>{
   const failure=config.failure?.(ctx);
   if(!failure)return base(wire);
   p.failureCalls.push({slot_id:ctx.slot.slot_id,role:ctx.role,index:ctx.index});
   await wire.onEvent({type:'turn_started',dispatch_count:1});
   const message=failure.message??'Selected model is at capacity. Please try a different model.';
   const source={kind:'synthetic_app_server_transport',execution_mode:'simulation',status:'failed',
    spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,start_uncertain:false,
    terminal_event_observed:true,automatic_retries:0,record_persisted:true,persistence_errors:[],
    output_present:false,output_persisted:false,output_sha256:null,error:message,
    warnings:[{error:{message,codexErrorInfo:failure.serverCode??'serverOverloaded'},willRetry:false}],tool_events:[],
    actual_model_calls:0,simulated_model_calls:1,...failure.source};
   await config.onFailure?.({p,ctx,wire,source});
   const error=Object.assign(new Error(message),{code:failure.code??'TRANSPORT_ERROR',record:source,outputBytes:null});
   if(failure.raw)error.outputBytes=Buffer.from(failure.raw);
   throw error;
  };
 };
 return p;
}

export function tamper(ref){writeFileSync(ref.record_ref,Buffer.from('tampered local fixture'));}
export function checkUnchanged(p,ref,bytes){assert.deepEqual(readPath(ref.record_ref,{roots:p.roots}).bytes,bytes);}
