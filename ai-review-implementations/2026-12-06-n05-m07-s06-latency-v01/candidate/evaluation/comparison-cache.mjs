import {existsSync} from 'node:fs';
import {join} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact,readPath,EvidenceError} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
export function readSavedComparison({schedule,directory,binding,roots,store,executionMode}){
 const rows=[],issues=[];
 for(const slot of schedule){
  const base=join(directory,'slots',slot.slot_id),startPath=join(base,'started.json'),finishPath=join(base,'finished.json');
  const empty={...slot,status:'not_run',validity:'not_run',verdicts:null,m07_assessment:null,actual_model_calls:0,simulated_model_calls:0,user_final:'not_run'};
  if(!existsSync(startPath)&&!existsSync(finishPath)){rows.push(empty);continue;}
  try{
   if(!existsSync(startPath))throw new EvidenceError('Terminal result exists without its start record');
   const raw=readPath(startPath,{roots}),start=strictParse(raw.bytes);
   if(!equal(start.binding,binding)||!equal(start.slot,slot))throw new EvidenceError('Saved slot code/plan/mode/identity binding differs');
   if(!existsSync(finishPath)){rows.push({...empty,status:'unknown',validity:'unknown',actual_model_calls:executionMode==='live'?null:0,simulated_model_calls:executionMode==='simulation'?null:0,halt_remaining:true,halt_reason:'Started slot lacks a verified terminal result'});continue;}
   const finished=strictParse(readPath(finishPath,{roots}).bytes);
   if(finished.start_sha256!==raw.descriptor.sha256)throw new EvidenceError('Terminal record start binding mismatch');
   const result=strictParse(readArtifact(finished.result,{roots}));
   if(!['slot_id','source_id','evaluator','repeat'].every(k=>result[k]===slot[k]))throw new EvidenceError('Saved result slot identity differs');
   rows.push(result);
  }catch(e){
   const status=e.status??'failed',ref=store.append('comparison-cache-failure',{slot,validity:status,message:e.message,start_path:startPath,finish_path:finishPath});
   issues.push(ref);rows.push({...empty,status:'failed',validity:status,original_validity:null,error:e.message,current_cache_check:ref,actual_model_calls:executionMode==='live'?null:0,simulated_model_calls:executionMode==='simulation'?null:0,halt_remaining:true,halt_reason:'Saved terminal evidence invalid; no new evaluation dispatched'});
  }
 }
 if(issues.length)for(const row of rows)if(row.status==='not_run')row.halt_reason='Saved terminal evidence invalid; remaining evaluations blocked';
 return {rows,issues};
}
