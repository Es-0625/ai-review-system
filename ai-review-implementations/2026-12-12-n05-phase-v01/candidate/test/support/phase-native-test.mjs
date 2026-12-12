// Retains native node:test ownership: observations do not dispose any resource.
import nodeTest from 'node:test';
import {phaseContext,phaseAsync,phaseEvent} from './phase-observer.mjs';
export default function observedTest(name,options,body){
 if(typeof options==='function'){body=options;options={};}
 return nodeTest(name,options,async t=>phaseContext(name,async()=>{
  phaseEvent('test.enter',{timeout_ms:options.timeout??null});
  const observedAbort=()=>phaseContext(name,()=>phaseEvent('test.signal_abort',{code:t.signal.reason?.code}));
  t.signal.addEventListener('abort',observedAbort,{once:true});
  t.after(()=>phaseContext(name,()=>{phaseEvent('test.native_after');t.signal.removeEventListener('abort',observedAbort);}));
  return phaseAsync('test.body',()=>body(t),{timeout_ms:options.timeout??null});
 }));
}
