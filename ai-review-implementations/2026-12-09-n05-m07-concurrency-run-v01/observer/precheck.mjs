import fs from 'node:fs';
import path from 'node:path';
import {hashFile,safeResolve,stable,writeJSON} from './io.mjs';
import {rejectPrecheck} from './sequence.mjs';

export function inspectFixtureInventory(files,expected){
 const actual=[],issues=[];
 for(const file of files){
  try{actual.push({entry:file.entry,...hashFile(file.entry)});}
  catch(error){const raw={name:error.name,message:error.message,code:error.code??null};actual.push({entry:file.entry,bytes:null,sha256:null,error:raw});issues.push({code:'SYNTHETIC_FIXTURE_UNAVAILABLE',entry:file.entry,error:raw});}
 }
 if(stable(actual)!==stable(expected))issues.push({code:'SYNTHETIC_FIXTURE_INVENTORY_CHANGED'});
 return {complete:issues.length===0,expected:structuredClone(expected),actual,issues};
}

export function recordPrecheckFailure({directory,state,cellId,checks}){
 const reasons=Object.entries(checks).filter(([,check])=>check?.complete!==true).map(([gate,check])=>({gate,issues:check?.issues??[{code:'PRECHECK_EVIDENCE_UNAVAILABLE'}]}));
 if(!reasons.length)throw new Error('A failed precheck observation is required');
 const next=rejectPrecheck(state,cellId,reasons),cellDirectory=safeResolve(path.resolve(directory),`cells/${cellId}`);
 fs.mkdirSync(cellDirectory,{recursive:true});
 const record_path=path.join(cellDirectory,'precheck-failure.json');
 const record={schema_version:'M07-PRECHECK-FAILURE-0.1',synthetic_only:true,attempted_cell_id:cellId,execution_outcome:'not_run',precheck_attempted:true,precheck_failed:true,reasons:structuredClone(reasons),checks:structuredClone(checks),state_before:state,state_after:next};
 writeJSON(record_path,record);
 writeJSON(path.join(directory,`state-${String(next.revision).padStart(3,'0')}.json`),next);
 return {state:next,record_path,record};
}
