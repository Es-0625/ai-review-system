import {statSync,accessSync,constants,readdirSync} from 'node:fs';
import {join,resolve} from 'node:path';

/** Validate every literal selection before any test process can start.
 * Relative paths retain the runner's bundle-root base. No guessing, glob
 * expansion or partial execution is performed here. This is a preflight
 * observation, not an atomic filesystem lock across later execution. */
export function selectTestFiles(root,requested=[]){
 const base=resolve(root),full_suite=requested.length===0,entries=[],errors=[];
 let argumentsToCheck=[...requested];
 const error=(index,argument,path,code,message)=>({index,argument,path,code,message});
 if(full_suite){
  const directory=join(base,'candidate/test');
  try{
   argumentsToCheck=readdirSync(directory).filter(name=>name.endsWith('.test.mjs')).map(name=>join('candidate/test',name));
   if(argumentsToCheck.length===0)errors.push(error(null,null,directory,'NO_TEST_FILES','No .test.mjs files were found for the full suite; implicit Node discovery is blocked.'));
  }catch(e){errors.push(error(null,null,directory,'TEST_DISCOVERY_FAILED',e.message));}
 }
 for(const [index,argument] of argumentsToCheck.entries()){
  let path=null,failure=null;
  if(typeof argument!=='string'||argument.trim()===''){
   failure=error(index,argument,path,'TEST_PATH_INVALID','Expected a nonempty literal test-file path.');
  }else{
   try{
    path=resolve(base,argument);
    if(!statSync(path).isFile())failure=error(index,argument,path,'TEST_PATH_NOT_FILE','Expected a regular test file, not a directory or other file type.');
    else accessSync(path,constants.R_OK);
   }catch(e){
    failure=error(index,argument,path,['ENOENT','ENOTDIR'].includes(e.code)?'TEST_FILE_NOT_FOUND':'TEST_FILE_UNREADABLE',e.message);
   }
  }
  entries.push({index,argument,path,status:failure?'failed':'passed'});
  if(failure)errors.push(failure);
 }
 return {schema_version:'N05-TEST-FILE-SELECTION-0.1',status:errors.length?'failed':'passed',root:base,full_suite,requested:[...requested],entries,errors,paths:errors.length?[]:entries.map(e=>e.path),actual_model_calls:0};
}

