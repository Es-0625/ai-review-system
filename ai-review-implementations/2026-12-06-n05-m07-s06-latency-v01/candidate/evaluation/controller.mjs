import {mkdirSync,writeFileSync,readFileSync,existsSync,unlinkSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {ArtifactStore,readArtifact,readPath,jsonBytes,sha256} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
export {runEvaluation} from './runner.mjs';

function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==='object')return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
export function commonContentHash(input){
 const copy=structuredClone(input);delete copy.request_identity.run_id;delete copy.source_binding.gate_record;
 return sha256(jsonBytes(canonical(copy)));
}
export async function runSchedule({slots,directory,binding,execute,signal}){
 const root=resolve(directory);mkdirSync(root,{recursive:true});const lock=join(root,'.evaluation.lock');
 writeFileSync(lock,jsonBytes({pid:process.pid,binding}),{flag:'wx'});
 const journal=new ArtifactStore(join(root,'journal')),rows=[];let blocked=false,blockedReason=null;
 try{
  for(const slot of slots){
   if(!/^[A-Z0-9-]+$/.test(slot.slot_id))throw new Error('Unsafe slot identifier');
   const dir=join(root,'slots',slot.slot_id);mkdirSync(dir,{recursive:true});
   const startPath=join(dir,'started.json'),finishPath=join(dir,'finished.json');
   if(existsSync(startPath)){
    const start=readPath(startPath,{roots:[root]}),started=strictParse(start.bytes);
    if(!equal(started.binding,binding)||!equal(started.slot,slot))throw new Error('Slot binding/버전 mismatch; previous results cannot be reused');
    if(existsSync(finishPath)){
     const finished=strictParse(readFileSync(finishPath));
     if(finished.start_sha256!==start.descriptor.sha256)throw new Error('Terminal record start binding mismatch');
     const result=strictParse(readArtifact(finished.result,{roots:[root]}));rows.push(result);if(result.halt_remaining){blocked=true;blockedReason=result.halt_reason;}continue;
    }
    const unknown={slot_id:slot.slot_id,status:'unknown',automatic_retry:false,reason:'started exists without verified finish; no automatic repeat'};
    journal.append('result-unknown',unknown);rows.push(unknown);blocked=true;continue;
   }
   if(blocked||signal?.aborted){rows.push({slot_id:slot.slot_id,status:'not_run',reason:blocked?(blockedReason??'이전 슬롯 결과 불명'):'중단 신호'});continue;}
   const bytes=jsonBytes({slot,binding});writeFileSync(startPath,bytes,{flag:'wx'});
   const start={record_ref:startPath,bytes:bytes.length,sha256:sha256(bytes)};journal.append('slot-started',{slot,start});
   let result;
   try{result={...await execute(slot,dir),slot_id:slot.slot_id};if(typeof result.status!=='string')throw new Error('Executor result status missing');}
   catch(e){result={slot_id:slot.slot_id,status:'failed',error:e.message,automatic_retry:false};}
   const store=new ArtifactStore(dir),ref=store.append('slot-result',result);
   writeFileSync(finishPath,jsonBytes({start_sha256:start.sha256,result:ref}),{flag:'wx'});journal.append('slot-finished',{slot_id:slot.slot_id,result:ref});rows.push(result);
   if(result.halt_remaining){blocked=true;blockedReason=result.halt_reason;}
  }
  journal.append('schedule-snapshot',{binding,rows});return rows;
 }finally{unlinkSync(lock);}
}

