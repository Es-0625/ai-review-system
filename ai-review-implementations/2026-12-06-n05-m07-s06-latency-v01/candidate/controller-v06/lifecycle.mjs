import {existsSync,readdirSync,readFileSync} from 'node:fs';
import {join} from 'node:path';
/** Probe history is a different lifecycle. Surviving model markers, slot bytes,
 * or immutable model publication records cannot become a new zero-call batch. */
export function hasModelHistory(directory,batchId){
 const base=join(directory,'batches',batchId),slots=join(base,'slots');
 if(['attempt-start.json','batch-completed.json','batch-halted.json'].some(name=>existsSync(join(base,name))))return true;
 if(existsSync(slots)&&readdirSync(slots).length>0)return true;
 const records=join(directory,'records');if(!existsSync(records))return false;
 for(const name of readdirSync(records).filter(name=>/-live18-batch-(?:conditions|result|publication-failure)\.json$/.test(name))){
  let record;try{record=JSON.parse(readFileSync(join(records,name),'utf8'));}catch{return true;}
  const provenNoAttempt=name.endsWith('-live18-batch-result.json')&&record.status!=='finished'&&record.transport_attempted===false&&record.actual_model_calls===0&&record.simulated_model_calls===0&&Array.isArray(record.rows)&&record.rows.every(row=>row.status==='not_run');
  if(provenNoAttempt)continue;
  if(!['EP01','EP02','EP03'].includes(record.batch_id))return true;
  if(record.batch_id!==batchId)continue;
  if(name.endsWith('-live18-batch-conditions.json')||name.endsWith('-live18-batch-publication-failure.json'))return true;
  if(record.transport_attempted!==false||record.actual_model_calls!==0||record.simulated_model_calls!==0||!Array.isArray(record.rows)||record.rows.some(row=>row.status!=='not_run'))return true;
 }
 return false;
}
