import {parentPort,workerData} from 'node:worker_threads';
import {inspectExecution} from './runner.mjs';
if(!parentPort)throw new Error('Inspection entry requires an owned Worker');
parentPort.once('message',message=>{
 try{
  if(message.kind!=='inspect')throw new Error('Unexpected inspection command');
  const args=workerData.args;
  // This sentinel only satisfies the simulation prerequisite; inspectExecution
  // is read-only and cannot call it. Live mode never receives this sentinel.
  if(args.executionMode==='simulation')args.localRunnerFactory=()=>{throw new Error('Inspection cannot execute a simulation');};
  const value=inspectExecution(args,{environmentRequired:workerData.environmentRequired});
  parentPort.postMessage({kind:'result',value});
 }catch(error){parentPort.postMessage({kind:'failure',error:{message:error.message,code:error.code??null}});}
 finally{parentPort.close();}
});
parentPort.postMessage({kind:'ready'});
