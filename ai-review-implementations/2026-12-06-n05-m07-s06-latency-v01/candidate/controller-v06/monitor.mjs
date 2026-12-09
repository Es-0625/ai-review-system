import {isDeepStrictEqual as equal} from 'node:util';
import {createControlMonitor} from '../evaluation/control-monitor.mjs';
import {requireValue} from './plan.mjs';
import {inspectControl,checkCurrent} from './conditions.mjs';
/** Every observed stop/error is latched by the shared monitor, including while
 * invoke is pending. Restoring a file cannot resume this batch. */
export function monitorFor({options,plan,binding,store,probe=false}){
 let fullGate=false;
 const priority=()=>inspectControl({...options,plan,codeHash:binding.candidate_sha256}).control;
 const read=()=>{
  const value=priority();if(value.action!=='none'||!value.authorized||options.signal?.aborted)return {...value,...options.signal?.aborted?{action:'cancel'}:{}};
  const current=inspectControl({...options,plan,codeHash:binding.candidate_sha256});requireValue(equal(current.ref,binding.control),'Control bytes changed after binding','unavailable');
  checkCurrent(options,plan,binding.candidate_sha256,{full:fullGate,probe});return value;
 };
 const inspect=c=>({row:{status:c.action==='none'&&c.authorized?'passed':'unavailable'},reason_code:c.action==='cancel'?'user_cancelled':c.authorized?'user_'+c.action:'authorization_revoked'});
 const m=createControlMonitor({signal:options.signal,enabled:true,readCurrent:read,readPriority:priority,updateCurrent:async()=>null,applyUpdate:()=>{},inspect});
 return {signal:m.signal,track:m.track,dispose:m.dispose,get interrupted(){return m.interrupted;},terminal(){try{return options.signal?.aborted||m.snapshot().action==='cancel'?'cancelled':'on_hold';}catch{return 'on_hold';}},gate(checkpoint){
  fullGate=true;let control;try{control=m.snapshot();}finally{fullGate=false;}requireValue(inspect(control).row.status==='passed','Live18 control blocked: '+control.action,'unavailable');
  // All expensive and quick checks run through the monitor's read function, so
  // any exception aborts the active transport and remains latched.
  control=m.snapshot();requireValue(inspect(control).row.status==='passed','Live18 control changed before publication','unavailable');store.append('live18-control-check',{checkpoint,control,status:'passed'});return true;
 }};
}
