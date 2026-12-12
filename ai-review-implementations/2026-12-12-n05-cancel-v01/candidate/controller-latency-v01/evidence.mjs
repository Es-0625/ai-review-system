import {detailSync,detailRoot} from '../test/support/detail-observer-v01.mjs';
import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from '../test/support/phase-observer.mjs';
// Preserve every original semantic/raw/wire/predecessor check, then require the
// new finalization receipts. Legacy completion alone is provisional in this path.
import {existsSync} from 'node:fs';
import {readBatch as readLegacyBatch} from '../controller-v06/evidence.mjs';
import {hasModelHistory as hasLegacyHistory} from '../controller-v06/lifecycle.mjs';
import {finalizationsDirectory,inspectFinalizations} from './finalization.mjs';
export {emptyRow,callTotal,untouched,inspectScope} from '../controller-v06/evidence.mjs';
export function hasModelHistory(directory,batchId){return hasLegacyHistory(directory,batchId)||existsSync(finalizationsDirectory(directory,batchId));}
function readBatchPhaseBody(options){
 const result=readLegacyBatch(options),hasFinalizations=existsSync(finalizationsDirectory(options.directory,options.batch.batch_id));
 if(hasFinalizations&&!result.attempted){
  result.attempted=true;result.complete=false;const active=options.executionMode==='live'?'actual_model_calls':'simulated_model_calls';
  result.rows=result.rows.map(row=>({...row,status:'unknown',validity:'unavailable',[active]:null,halt_remaining:true}));
  result.errors.push({status:'unavailable',error:'Finalization history survives without original attempt evidence; calls unknown'});
 }
 if(options.requireCompleted===false)return {...result,completion_scope:'raw_evidence_only'};
 if(result.attempted)try{result.finalization=inspectFinalizations({...options,rows:result.complete?result.rows:null});}
 catch(error){result.complete=false;result.errors.push({status:error.status==='unavailable'||error.code==='ENOENT'?'unavailable':'failed',error:error.message});result.finalization={status:result.errors.some(e=>e.status==='failed')?'failed':'unavailable',receipts:[]};}
 if(result.finalization&&result.errors.length)result.finalization.status=result.errors.some(e=>e.status==='failed')?'failed':'unavailable';
 return result;
}

export function readBatch(...args){return phaseSync('evidence.read_batch',()=>detailRoot('evidence.read_batch',()=>readBatchPhaseBody(...args)),{});}
