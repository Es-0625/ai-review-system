import fs from 'node:fs';
import path from 'node:path';
import {readJSON,hashFile,safeResolve,inventoryTree,stable} from './io.mjs';

export const ACTUAL_ROOT=path.resolve(import.meta.dirname,'..');
export const ACTUAL_PLAN_SHA256='61e07e2b697753bfb627e6c8eeabc4d61fb3538605c9c8a7c0dc052ecd4d4ae7';
export const ACTUAL_SCHEDULE=[['C01-A1','A',1],['C02-B1','B',4],['C03-B2','B',4],['C04-A2','A',1]].map(([cell_id,arm,file_concurrency])=>({cell_id,arm,file_concurrency,status:'not_run'}));
export const ACTUAL_DIRECTORY='records/actual-comparison-session-v01';
export const ACTUAL_CLAIM='records/actual-comparison-session-v01.claim.json';
export const ACTUAL_RELEASE='records/actual-comparison-release-v01.json';
const actualScope={schema_version:'M07-CONCURRENCY-SCOPE-0.1',mode:'explicit_comparison',actual_comparison_authorized:true,genuine_probes_authorized:false,model_evaluation_authorized:false};
const limits={actual_comparison_authorized:true,genuine_probes_authorized:false,model_evaluation_authorized:false,automatic_retries:0,replacement_cells:0};
const same=(a,b)=>stable(a)===stable(b);
export const operationalError=error=>({name:error?.name??'Error',message:error?.message??String(error),code:error?.code??null,stack:error?.stack??null});

export function checkActualEnvironment(environment=process.env){
 const issues=[];
 for(const key of ['NODE_TEST_CONTEXT','NODE_OPTIONS'])if(environment[key]!==undefined)issues.push({code:'INHERITED_'+key,variable:key,message:'Refuse inherited runner injection; do not clear this guard to continue.'});
 return {complete:issues.length===0,issues,inherited_node_test_context_present:environment.NODE_TEST_CONTEXT!==undefined,inherited_node_options_present:environment.NODE_OPTIONS!==undefined};
}

// Read-only, fixed-root authority. No caller boolean, process launch or scope edit.
export function verifyActualAuthority(root){
 root=path.resolve(root);const issues=[],metadata=[];
 const issue=(code,detail={})=>issues.push({code,...detail});
 const document=relative=>{try{const file=safeResolve(root,relative);if(!fs.lstatSync(file).isFile())throw new Error('Regular file required');metadata.push({path:relative,...hashFile(file)});return readJSON(file);}catch(error){issue('ACTUAL_AUTHORITY_UNREADABLE',{path:relative,error:operationalError(error)});return null;}};
 if(root!==ACTUAL_ROOT)issue('ACTUAL_FIXED_ROOT_REQUIRED');
 const scope=document('scope.json');if(!same(scope,actualScope))issue('ACTUAL_SCOPE_REQUIRED');
 const authorization=document('records/authorization-plan-v01.json'),release=document(ACTUAL_RELEASE);
 let request=null;
 try{const file=safeResolve(root,'records/current-user-request.md');metadata.push({path:'records/current-user-request.md',...hashFile(file)});request=fs.readFileSync(file,'utf8');}catch(error){issue('ACTUAL_REQUEST_UNAVAILABLE',{error:operationalError(error)});}
 const expectedAuthority={schema_version:'M07-ACTUAL-COMPARISON-AUTHORIZATION-0.1',root,user_message:'권고대로 실행',request_record:'records/current-user-request.md',authorized_action:'fixed_four_file_ABBA_comparison_once_after_preflight',fixed_plan_sha256:ACTUAL_PLAN_SHA256,schedule:ACTUAL_SCHEDULE.map(c=>c.cell_id),approval_expanded:false,...limits};
 for(const [key,value] of Object.entries(expectedAuthority))if(!same(authorization?.[key],value))issue('ACTUAL_AUTHORIZATION_MISMATCH',{key});
 if(!request?.includes('> 권고대로 실행'))issue('ACTUAL_CURRENT_REQUEST_REQUIRED');
 const expectedRelease={schema_version:'M07-ACTUAL-COMPARISON-RELEASE-0.1',root,fixed_plan_sha256:ACTUAL_PLAN_SHA256,schedule:ACTUAL_SCHEDULE.map(c=>c.cell_id),status:'released_after_local_validation_and_independent_reviews',...limits};
 for(const [key,value] of Object.entries(expectedRelease))if(!same(release?.[key],value))issue('ACTUAL_RELEASE_REQUIRED',{key});
 const checkPin=(pin,expectedPath)=>{
  try{if(!pin||pin.path!==expectedPath)throw new Error('Exact release record path required');const file=safeResolve(root,pin.path);if(!fs.lstatSync(file).isFile())throw new Error('Regular pinned record required');const current=hashFile(file);if(current.bytes!==pin.bytes||current.sha256!==pin.sha256)throw new Error('Release-bound bytes changed');return file;}
  catch(error){issue('ACTUAL_RELEASE_PIN_MISMATCH',{path:expectedPath,error:operationalError(error)});return null;}
 };
 if(release){
  for(const [key,relative] of Object.entries({authority_record:'records/authorization-plan-v01.json',request_record:'records/current-user-request.md',scope:'scope.json',input_manifest:'input-manifest.json'}))checkPin(release[key],relative);
  const helpers=inventoryTree(path.join(root,'observer'));if(helpers.issues.length||!same(helpers.files,release.observer_files))issue('ACTUAL_RELEASE_HELPERS_CHANGED',{inventory_issues:helpers.issues});
  for(const gate of ['local_validation','spec','quality']){
   const pin=release.reviews?.[gate];
   if(pin?.status!=='passed'||typeof pin?.path!=='string'||!pin.path.startsWith('records/')){issue('ACTUAL_REVIEW_REQUIRED',{gate});continue;}
   const file=checkPin(pin,pin.path);
   if(file)try{if(readJSON(file).status!=='passed')throw new Error('Review record must itself be passed');metadata.push({path:pin.path,...hashFile(file)});}catch(error){issue('ACTUAL_REVIEW_REQUIRED',{gate,error:operationalError(error)});}
  }
 }
 try{if(hashFile(safeResolve(root,'plan/comparison-plan-v01.json')).sha256!==ACTUAL_PLAN_SHA256)issue('ACTUAL_PLAN_CHANGED');}catch(error){issue('ACTUAL_PLAN_UNAVAILABLE',{error:operationalError(error)});}
 return {complete:issues.length===0,execution_authorized:issues.length===0,issues,metadata,scope,authorization,release};
}
