// This cadence observes control changes; it is not an execution deadline or budget.
const POLL_INTERVAL_MS=25;

export function createControlMonitor({signal,enabled,readCurrent,readPriority,updateCurrent,applyUpdate,inspect}){
 const controller=new AbortController(),waiters=new Set(),detached=Symbol('detached control read');
 let blocked=null,unavailable=null,timer=null,pending=Promise.resolve(),active=0,reads=0,disposed=false;
 const releaseWaiters=()=>{for(const release of [...waiters])release();};
 const interrupt=reason=>{controller.abort(reason);releaseWaiters();};
 const forwardAbort=()=>interrupt(signal.reason);
 signal?.addEventListener('abort',forwardAbort,{once:true});
 if(signal?.aborted)forwardAbort();
 const rememberFailure=error=>{unavailable??=error;interrupt('verification_unavailable');return unavailable;};
 const fail=error=>{throw rememberFailure(error);};

 function waitFor(read){
  if(disposed||controller.signal.aborted)return Promise.resolve(detached);
  return new Promise((resolve,reject)=>{
   let finished=false;
   const finish=(complete,value)=>{if(finished)return;finished=true;waiters.delete(release);complete(value);};
   const release=()=>finish(resolve,detached);
   waiters.add(release);
   // Both continuations consume late settlement after the waiter has detached.
   read.then(value=>finish(resolve,value),error=>finish(reject,error));
  });
 }

 function snapshot(){
  // The caller's explicit cancellation outranks a previously observed file state.
  if(signal?.aborted)return readCurrent();
  if(unavailable)throw unavailable;
  if(blocked){
   // The external-only reader may promote an observed stop to cancellation.
   // Never replace a cancellation with a weaker or neutral observation.
   if(blocked.control!=='cancel'&&readPriority){
    try{const priority=readPriority();if(priority&&inspect(priority).reason_code==='user_cancelled')blocked=structuredClone(priority);}
    catch(error){return fail(error);}
   }
   return structuredClone(blocked);
  }
  try{
   const control=readCurrent(),check=inspect(control);
   if(check.row.status!=='passed'){
    // Latch before aborting: abort listeners may synchronously reset the source.
    blocked=structuredClone(control);interrupt(check.reason_code);
   }
   return structuredClone(control);
  }catch(error){return fail(error);}
 }

 async function observe(checkpoint){
  if(disposed)return null;
  if(controller.signal.aborted)return snapshot();
  reads++;
  const next=pending.then(async()=>{
   if(disposed)return null;
   if(controller.signal.aborted)return snapshot();
   try{
    snapshot();if(controller.signal.aborted)return snapshot();
    const update=await updateCurrent(checkpoint);
    if(disposed||controller.signal.aborted)return null;
    applyUpdate(update);
    return snapshot();
   }catch(error){if(disposed)return null;if(controller.signal.aborted)return snapshot();return fail(error);}
  });
  // Gate reads and polling share one queue; a rejected read must not poison it.
  pending=next.catch(()=>{});
  schedule();
  try{const value=await waitFor(next);return value===detached?(disposed?null:snapshot()):value;}
  finally{reads--;clearIfIdle();}
 }

 function clearTimer(){if(timer!==null){clearTimeout(timer);timer=null;}}
 function clearIfIdle(){if(active===0&&reads===0)clearTimer();}
 function schedule(){
  if(!enabled||disposed||active===0&&reads===0||timer!==null||controller.signal.aborted)return;
  timer=setTimeout(()=>{
   timer=null;
   try{
    // Synchronous sources remain observable even when the async provider is stuck.
    snapshot();
    if(active>0&&reads===0&&!controller.signal.aborted)void observe('inflight').catch(()=>{});
   }catch{/* The latched error is reported by the next gate. */}
   schedule();
  },POLL_INTERVAL_MS);
  timer.unref?.();
 }
 async function track(invoke){
  active++;schedule();
  try{return await invoke();}
  catch(error){
   // Preserve the transport error, but do not wait forever for an unrelated read.
   if(reads>0&&!controller.signal.aborted)rememberFailure(new Error('Asynchronous control observation unresolved after transport failure'));
   throw error;
  }
  finally{
   active--;clearIfIdle();
   // Healthy responses drain current reads; interruption detaches and forbids updates.
   await waitFor(pending);
  }
 }
 function dispose(){disposed=true;clearTimer();releaseWaiters();signal?.removeEventListener('abort',forwardAbort);}
 return {signal:controller.signal,snapshot,observe,track,dispose,get interrupted(){return blocked!==null||unavailable!==null||!!signal?.aborted;}};
}
