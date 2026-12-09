// Independent v05 evidence checks. Every available contradiction is considered,
// even when another observation is missing or the runtime ended unavailable.
import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {statusOf,combineStatus} from '../v05/diagnostics.mjs';
const validCount=n=>Number.isSafeInteger(n)&&n>=0;
const present=n=>n!==undefined&&n!==null;
const select=(value,keys)=>value&&typeof value==='object'?Object.fromEntries(keys.filter(k=>Object.hasOwn(value,k)).map(k=>[k,structuredClone(value[k])])):null;
const transportFields=['kind','status','probe_only','spawn_count','turn_start_dispatch_count','turn_start_acknowledged_count','record_persisted'];
const runtimeFields=['kind','probe_only','evaluation_model_calls','transport_record'];
const reconcile=values=>values.length&&values.every(validCount)&&values.every(n=>n===values[0])?values[0]:null;
export function inspectObservedProbe({observations,roots,returnedTransport=null,returnedRuntime=null,probe=null}){
 const checks=[];
 const add=(id,status,reason)=>checks.push({id:'V05_OBS_'+id,status,reason});
 const bytes=name=>{if(!observations?.[name]){add(name.toUpperCase()+'_BYTES','unavailable','Observation absent: '+name);return null;}try{return readArtifact(observations[name],{roots});}catch(error){add(name.toUpperCase()+'_BYTES',statusOf(error),error.message);return null;}};
 const json=name=>{const value=bytes(name);if(!value)return null;try{const data=strictParse(value);if(!data||typeof data!=='object'||Array.isArray(data))throw new Error('Observation must be an object: '+name);return data;}catch(error){add(name.toUpperCase()+'_JSON',statusOf(error),error.message);return null;}};
 const transport=json('transport'),runtime=json('runtime'),thread=json('thread_params'),sent=bytes('sent_messages');
 const count=(id,value,max)=>add(id,present(value)&&(!validCount(value)||value>max)?'failed':validCount(value)?'passed':'unavailable','Observed '+id+'='+String(value)+'; required nonnegative integer no greater than '+max);
 const flag=(id,value,expected)=>add(id,!present(value)?'unavailable':value===expected?'passed':'failed','Observed '+id+'='+String(value)+'; required '+String(expected));
 for(const [label,value] of [['RETURNED_TRANSPORT',returnedTransport],['PERSISTED_TRANSPORT',transport]]){
  count(label+'_SPAWN',value?.spawn_count,1);count(label+'_DISPATCH',value?.turn_start_dispatch_count,0);count(label+'_ACKNOWLEDGED',value?.turn_start_acknowledged_count,0);
  flag(label+'_KIND',value?.kind,'codex_app_server_transport');flag(label+'_PROBE_ONLY',value?.probe_only,true);
  add(label+'_COMPLETION',value?.status==='completed'&&value?.record_persisted===true?'passed':'unavailable','Completed and durably preserved transport is required for readiness');
 }
 for(const [label,value] of [['RETURNED_RUNTIME',returnedRuntime],['PERSISTED_RUNTIME',runtime]]){
  count(label+'_CALLS',value?.evaluation_model_calls,0);flag(label+'_KIND',value?.kind,'isolated_runtime_observation');flag(label+'_PROBE_ONLY',value?.probe_only,true);
 }
 const agreement=(label,left,right,fields)=>{
  const contrary=fields.filter(k=>present(left?.[k])&&present(right?.[k])&&!equal(left[k],right[k]));
  const missing=fields.filter(k=>!present(left?.[k])||!present(right?.[k]));
  add(label,contrary.length?'failed':missing.length?'unavailable':'passed',contrary.length?'Returned/persisted contradiction: '+contrary.join(', '):missing.length?'Returned/persisted observation missing: '+missing.join(', '):'Returned and persisted fields agree');
 };
 agreement('TRANSPORT_AGREEMENT',returnedTransport,transport,['spawn_count','turn_start_dispatch_count','turn_start_acknowledged_count','kind','probe_only']);
 agreement('RUNTIME_AGREEMENT',returnedRuntime,runtime,['evaluation_model_calls','kind','probe_only','transport_record']);
 const target=observations?.transport?.record_ref;
 for(const [label,value] of [['RETURNED_RUNTIME',returnedRuntime],['PERSISTED_RUNTIME',runtime]])add(label+'_LINK',!present(value?.transport_record)||!target?'unavailable':value.transport_record===target?'passed':'failed','Runtime must reference the exact persisted transport');
 if(probe){add('PROBE_LINK',!present(probe.transport_ref)||!target?'unavailable':probe.transport_ref===target?'passed':'failed','Probe must reference the exact persisted transport');count('SAVED_PROBE_SPAWN',probe.spawn_count,1);count('SAVED_PROBE_CALLS',probe.evaluation_model_calls,0);}
 let wireCalls=null,wireMalformed=false;const messages=[];
 if(sent){
  for(const line of sent.toString('utf8').split(/\r?\n/).filter(line=>line.trim()))try{const message=strictParse(Buffer.from(line));if(!message||typeof message!=='object'||Array.isArray(message))throw new Error('Sent message must be an object');messages.push(message);}catch(error){wireMalformed=true;add('WIRE_JSON','failed',error.message);}
  const turns=messages.filter(m=>m.method==='turn/start'),starts=messages.filter(m=>m.method==='thread/start');
  add('WIRE_TURNS',turns.length?'failed':wireMalformed?'unavailable':'passed','Observed '+turns.length+' turn/start requests; inference is forbidden');
  add('WIRE_THREAD_COUNT',starts.length>1?'failed':starts.length===1?'passed':'unavailable','Exactly one thread/start is required; observed '+starts.length);
  if(starts.length===1)add('WIRE_THREAD_PARAMS',thread===null?'unavailable':equal(starts[0].params,thread)?'passed':'failed','Sent thread/start parameters must equal the exact saved parameters');
  if(!wireMalformed)wireCalls=turns.length;
 }
 const modelCounts=[returnedTransport?.turn_start_dispatch_count,transport?.turn_start_dispatch_count];
 for(const value of [returnedRuntime,runtime])if(value&&Object.hasOwn(value,'evaluation_model_calls'))modelCounts.push(value.evaluation_model_calls);
 if(sent)modelCounts.push(wireCalls);
 let actual_model_calls=reconcile(modelCounts);
 if(actual_model_calls===0&&[returnedTransport?.turn_start_acknowledged_count,transport?.turn_start_acknowledged_count].some(n=>validCount(n)&&n>0))actual_model_calls=null;
 const accounting_evidence={returned_transport:select(returnedTransport,transportFields),persisted_transport:select(transport,transportFields),returned_runtime:select(returnedRuntime,runtimeFields),persisted_runtime:select(runtime,runtimeFields),wire_turn_start_count:wireCalls,wire_json_complete:sent!==null&&!wireMalformed};
 return {status:combineStatus(checks.map(c=>c.status)),checks,actual_model_calls,spawn_count:reconcile([returnedTransport?.spawn_count,transport?.spawn_count]),accounting_evidence};
}
