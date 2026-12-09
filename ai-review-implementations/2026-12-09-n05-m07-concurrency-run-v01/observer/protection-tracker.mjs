import {verifyPreparation} from './protection.mjs';

// One retained inventory follows the run. New records are accepted only after
// a complete check, then become immutable in every later check.
export function createProtectionTracker(root,initial,{mode=initial?.verification_mode??'local_synthetic_only',verifier=verifyPreparation}={}){
 if(!initial?.complete||!initial.snapshot)throw new Error('Complete initial protection evidence is required');
 let latest=structuredClone(initial.snapshot),before=null,after=null;
 return {
  get snapshot(){return structuredClone(latest);},
  captureBefore(cellId){
   const result=verifier(root,{baseline:latest,mode});
   before={cellId,result};after=null;
   if(result.complete)latest=structuredClone(result.snapshot);
   return result;
  },
  captureAfter(cellId){
   if(!before?.result.complete||before.cellId!==cellId)throw new Error('Matching complete before-cell snapshot is required');
   after=verifier(root,{baseline:before.result.snapshot,mode});
   return after;
  },
  accept(result){
   if(result!==after||!result.complete||!result.snapshot)throw new Error('Only this tracker\'s complete post-cell snapshot can be accepted');
   latest=structuredClone(result.snapshot);
  },
  captureFinal(){return verifier(root,{baseline:latest,mode});}
 };
}
