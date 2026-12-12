import {detailSync,detailRoot} from '../test/support/detail-observer-v01.mjs';
import {existsSync,readdirSync,readFileSync} from 'node:fs';
import {join,dirname,resolve} from 'node:path';
import {randomUUID} from 'node:crypto';
import {isDeepStrictEqual as equal} from 'node:util';
import {readPath,readArtifact,jsonBytes,sha256} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {ROOT,requireValue,runDirectory} from '../controller-v06/plan.mjs';
import {guardOutputTree,mkdirOutput,writeOutput} from '../controller-v06/storage.mjs';
const START='N05-M07-LATENCY-FINALIZATION-START-0.1',FINAL='N05-M07-LATENCY-FINALIZATION-RECEIPT-0.1';
const closed=(v,keys)=>v&&typeof v==='object'&&!Array.isArray(v)&&equal(Object.keys(v).sort(),[...keys].sort());
const read=ref=>strictParse(readArtifact(ref,{roots:[ROOT]}));
const errorObservation=error=>({name:error.name??'Error',code:error.code??null,message:error.message??String(error)});
const receiptValue=({transactionId,batchId,binding,start,completion,result})=>({schema_version:FINAL,status:'passed',transaction_id:transactionId,batch_id:batchId,binding,start,completion,result,lock_cleanup:'passed'});
export const finalizationsDirectory=(directory,batchId)=>join(directory,'batches',batchId,'latency-finalizations');

/** Reserve a unique durable intent before publishing any passing report.
 * Empty reservation directories also count as incomplete lifecycle evidence.
 * A previous receipt can never complete a later cached/recheck invocation. */
export function reserveFinalization({directory,batchId,binding,cacheReverified,expectedCompletion}){
 const parent=guardOutputTree(finalizationsDirectory(directory,batchId));mkdirOutput(parent);
 const id=randomUUID(),transactionDirectory=join(parent,id);requireValue(!existsSync(transactionDirectory),'Finalization reservation already exists');mkdirOutput(transactionDirectory);
 const completionFile=join(directory,'batches',batchId,'batch-completed.json');
 const prior=existsSync(completionFile)?readPath(completionFile,{roots:[ROOT]}).descriptor:null;
 requireValue(cacheReverified===true?prior!==null&&equal(prior,expectedCompletion):prior===null&&expectedCompletion===null,'Finalization prior completion differs from verified cache state');
 const value={schema_version:START,transaction_id:id,batch_id:batchId,binding,cache_reverified:cacheReverified,prior_completion:prior};
 const file=join(transactionDirectory,'started.json');writeOutput(file,jsonBytes(value));
 return {directory:transactionDirectory,start:readPath(file,{roots:[ROOT]}).descriptor,value};
}

/** This create-only receipt is the last required publication. Every gate and
 * lock release must already have succeeded. A write exception receives exactly
 * one read-back of the intended bytes, never a write/checker/model retry. */
export function commitFinalization({transaction,directory,batchId,binding,resultRef,lockReleased,expectedCompletion}){
 requireValue(lockReleased===true,'Finalization requires observed successful lock cleanup','unavailable');
 const original=read(transaction.start);requireValue(equal(original,transaction.value)&&equal(original.binding,binding)&&original.batch_id===batchId,'Finalization reservation changed');
 const completion=readPath(join(directory,'batches',batchId,'batch-completed.json'),{roots:[ROOT]}).descriptor;
 requireValue(expectedCompletion&&equal(completion,expectedCompletion),'Completion bytes changed after verified publication');
 const completed=read(expectedCompletion);requireValue(completed.schema_version==='N05-M07-LIVE18-COMPLETION-0.6'&&completed.batch_id===batchId&&equal(completed.binding,binding),'Completion identity changed');
 if(!original.cache_reverified)requireValue(equal(completed.result,resultRef),'Original completion result differs from current transaction');
 if(original.prior_completion)requireValue(equal(original.prior_completion,completion),'Prior completion changed during cached finalization');
 const result=read(resultRef);requireValue(result.status==='finished'&&result.validity==='passed'&&equal(result.binding,binding)&&equal(result.finalization_start,transaction.start),'Finalization report is not the exact passing transaction');
 const value=receiptValue({transactionId:original.transaction_id,batchId,binding,start:transaction.start,completion,result:resultRef});
 const bytes=jsonBytes(value),file=join(transaction.directory,'finalized.json'),descriptor={record_ref:resolve(file),sha256:sha256(bytes),bytes:bytes.length};
 try{writeOutput(file,bytes);return {receipt:descriptor,observation:null};}
 catch(writeError){
  const observation={schema_version:'N05-M07-LATENCY-FINALIZATION-WRITE-0.1',status:'unconfirmed',expected:descriptor,write_error:errorObservation(writeError),read_back:{attempts:1,status:'unavailable',observed:null,error:null}};
  try{
   // runDirectory retains the same output-path/alias guard. One filesystem read
   // supplies both exact-byte comparison and its length/hash observation.
   const observedBytes=readFileSync(runDirectory(file)),observed={record_ref:resolve(file),sha256:sha256(observedBytes),bytes:observedBytes.length};
   observation.read_back.observed=observed;observation.read_back.status=observedBytes.equals(bytes)&&equal(observed,descriptor)?'exact':'mismatch';
  }catch(readError){observation.read_back.status=readError.code==='ENOENT'?'missing':'unavailable';observation.read_back.error=errorObservation(readError);}
  if(observation.read_back.status==='exact'){observation.status='confirmed';return {receipt:descriptor,observation};}
  throw Object.assign(new Error('Final receipt write could not be confirmed: '+writeError.message),{status:'unavailable',code:writeError.code,phase:'finalization_commit',cause:writeError,finalization_observation:observation});
 }
}

/** Independently read every reserved invocation, including failed cached
 * finalizations. A missing/invalid receipt is unavailable regardless of locks
 * or whether any best-effort failure marker could be written. */
function inspectFinalizationsDetailBody({directory,batch,binding,executionMode,rows}){
 const parent=runDirectory(finalizationsDirectory(directory,batch.batch_id));
 requireValue(existsSync(parent),'Finalization lifecycle receipt missing','unavailable');
 const entries=readdirSync(parent,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name));
 requireValue(entries.length>0,'Finalization reservation is incomplete','unavailable');
 const completion=readPath(join(directory,'batches',batch.batch_id,'batch-completed.json'),{roots:[ROOT]}).descriptor,completed=read(completion),receipts=[],proposals=[];let initial=0;
 for(const entry of entries){
  requireValue(entry.isDirectory()&&/^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/.test(entry.name),'Malformed finalization reservation');
  const base=runDirectory(join(parent,entry.name)),start=readPath(join(base,'started.json'),{roots:[ROOT]}),s=strictParse(start.bytes);
  requireValue(closed(s,['schema_version','transaction_id','batch_id','binding','cache_reverified','prior_completion'])&&s.schema_version===START&&s.transaction_id===entry.name&&s.batch_id===batch.batch_id&&equal(s.binding,binding)&&typeof s.cache_reverified==='boolean','Finalization start identity differs');
  requireValue(s.cache_reverified?equal(s.prior_completion,completion):s.prior_completion===null,'Finalization start completion binding differs');
  const final=readPath(join(base,'finalized.json'),{roots:[ROOT]}),f=strictParse(final.bytes);
  requireValue(closed(f,['schema_version','status','transaction_id','batch_id','binding','start','completion','result','lock_cleanup'])&&f.schema_version===FINAL&&f.status==='passed'&&f.transaction_id===entry.name&&f.batch_id===batch.batch_id&&equal(f.binding,binding)&&equal(f.start,start.descriptor)&&equal(f.completion,completion)&&f.lock_cleanup==='passed','Finalization receipt identity or descriptor differs');
  requireValue(closed(f.result,['record_ref','sha256','bytes'])&&dirname(resolve(f.result.record_ref))===join(directory,'records')&&/^\d+-live18-batch-result\.json$/.test(f.result.record_ref.split(/[\\/]/).at(-1)),'Finalization result path differs');
  // Construct the publication format from verified identities/descriptors,
  // never by reserializing the untrusted receipt's own key order or escapes.
  const exactBytes=jsonBytes(receiptValue({transactionId:entry.name,batchId:batch.batch_id,binding,start:start.descriptor,completion,result:{record_ref:f.result.record_ref,sha256:f.result.sha256,bytes:f.result.bytes}}));
  requireValue(final.bytes.equals(exactBytes),'Finalization receipt bytes differ from exact publication');
  if(!s.cache_reverified){initial++;requireValue(equal(f.result,completed.result),'Initial receipt does not bind the original completion result');}
  const result=read(f.result),active=executionMode==='live'?'actual_model_calls':'simulated_model_calls',inactive=executionMode==='live'?'simulated_model_calls':'actual_model_calls';
  requireValue(result.schema_version==='N05-M07-LIVE18-RUN-0.6'&&result.batch_id===batch.batch_id&&result.execution_mode===executionMode&&result.status==='finished'&&result.validity==='passed'&&equal(result.binding,binding)&&equal(result.finalization_start,start.descriptor)&&result.cache_reverified===s.cache_reverified&&result[active]===6&&result[inactive]===0&&(rows===null||equal(result.rows,rows)),'Finalized report differs from independently reread batch evidence');
  receipts.push(final.descriptor);proposals.push(f.result);
 }
 requireValue(initial===1,'Initial finalized transaction is missing or duplicated',initial===0?'unavailable':'failed');
 // Immutable passing proposals also retain their transaction reference. If a
 // later uncommitted journal disappears, an older receipt cannot cover that
 // surviving proposal merely because directory enumeration no longer sees it.
 for(const name of readdirSync(join(directory,'records')).filter(n=>/^\d+-live18-batch-result\.json$/.test(n))){
  const file=runDirectory(join(directory,'records',name)),loaded=readPath(file,{roots:[ROOT]}),proposal=strictParse(loaded.bytes);
  if(proposal.batch_id!==batch.batch_id||proposal.status!=='finished')continue;
  requireValue(equal(proposal.binding,binding),'Passing proposal binding differs');
  requireValue(proposals.some(ref=>equal(ref,loaded.descriptor)),'Passing proposal has no matching finalization receipt','unavailable');
 }
 return {status:'passed',receipts,completion};
}

export function inspectFinalizations(...args){return detailSync('finalization.inspect',()=>inspectFinalizationsDetailBody(...args));}
