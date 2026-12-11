// Preserve every original semantic/raw/wire/predecessor check, then require the
// new finalization receipts. Legacy completion alone is provisional in this path.
import {existsSync} from 'node:fs';
import {readBatch as readLegacyBatch} from './batch-evidence.mjs';
import {hasModelHistory as hasLegacyHistory} from '../controller-v06/lifecycle.mjs';
import {finalizationsDirectory,inspectFinalizations} from '../controller-latency-v01/finalization.mjs';
import {readJSON,requireValue,RESULT_VERSION_FIELDS} from './plan.mjs';
export {emptyRow,callTotal,untouched,inspectScope} from './batch-evidence.mjs';
export function hasModelHistory(directory,batchId){return hasLegacyHistory(directory,batchId)||existsSync(finalizationsDirectory(directory,batchId));}
export function readBatch(options){
 const result=readLegacyBatch(options),hasFinalizations=existsSync(finalizationsDirectory(options.directory,options.batch.batch_id));
 if(hasFinalizations&&!result.attempted){
  result.attempted=true;result.complete=false;const active=options.executionMode==='live'?'actual_model_calls':'simulated_model_calls';
  result.rows=result.rows.map(row=>({...row,status:'unknown',validity:'unavailable',[active]:null,halt_remaining:true}));
  result.errors.push({status:'unavailable',error:'Finalization history survives without original attempt evidence; calls unknown'});
 }
 if(options.requireCompleted===false)return {...result,completion_scope:'raw_evidence_only'};
 if(result.attempted)try{
  result.finalization=inspectFinalizations({...options,rows:result.complete?result.rows:null});
  // Shared receipt validation remains unchanged. Its exact, independently read
  // result envelopes must additionally carry every new code-owned version.
  for(const receiptRef of result.finalization.receipts){
   const publication=readJSON(readJSON(receiptRef).result);
   requireValue(Object.entries(RESULT_VERSION_FIELDS).every(([field,value])=>publication[field]===value),'Finalized semantic0.6 controller version markers differ');
  }
 }
 catch(error){result.complete=false;result.errors.push({status:error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed',error:error.message});result.finalization={status:result.errors.some(e=>e.status==='failed')?'failed':'unavailable',receipts:[]};}
 if(result.finalization&&result.errors.length)result.finalization.status=result.errors.some(e=>e.status==='failed')?'failed':'unavailable';
 return result;
}
