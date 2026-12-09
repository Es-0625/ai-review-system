import fs from 'node:fs';
import path from 'node:path';
import {hashFile,readJSON,safeResolve,inventoryTree,stable} from './io.mjs';
import {verifyActualAuthority} from './actual-authority.mjs';
export const FROZEN_PLAN_SHA256='61e07e2b697753bfb627e6c8eeabc4d61fb3538605c9c8a7c0dc052ecd4d4ae7';
const scopeExpected={mode:'local_synthetic_only',actual_comparison_authorized:false,genuine_probes_authorized:false,model_evaluation_authorized:false};
const protectedExpected={R3_B_explicit_future_comparison:'undetermined',R3_B_transformation:'preparation_only',identity:'open_nonblocking_no_merge_no_delete',actual_execution:'not_run_unverified',approval_expanded:false,expectation_totals:{existing:99,excluded:81,other:24,decisions:204,other_groups:21,explicit_future_groups:0},M1_complete:false,next_actual_evaluation_ready:false};
const scheduleExpected=[['C01-A1','A',1],['C02-B1','B',4],['C03-B2','B',4],['C04-A2','A',1]];
const sameBytes=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
export function verifyPreparation(root,{baseline,mode='local_synthetic_only'}={}){
 root=path.resolve(root);const issues=[],inputs=[],metadata=[],dependencies=[];let manifest,plan,scope;
 const issue=(code,detail={})=>issues.push({code,...detail});
 try{for(const relative of ['input-manifest.json','scope.json','plan/comparison-plan-v01.json']){const file=safeResolve(root,relative);metadata.push({path:relative,...hashFile(file)});}manifest=readJSON(path.join(root,'input-manifest.json'));scope=readJSON(path.join(root,'scope.json'));plan=readJSON(path.join(root,'plan/comparison-plan-v01.json'));}catch(error){return {complete:false,execution_authorized:false,issues:[{code:'PREPARATION_METADATA_UNREADABLE',message:error.message}],files:[],expected_names:[],snapshot:null};}
 const planHash=metadata.find(m=>m.path==='plan/comparison-plan-v01.json').sha256;
 if(planHash!==FROZEN_PLAN_SHA256||manifest.source_plan_sha256!==planHash)issue('FROZEN_PLAN_CHANGED');
 let authority=null;
 if(mode==='explicit_comparison'){authority=verifyActualAuthority(root);issues.push(...authority.issues);metadata.push(...authority.metadata.filter(m=>m.path!=='scope.json'));}
 else {if(mode!=='local_synthetic_only')issue('UNSUPPORTED_PREPARATION_MODE');for(const [key,value] of Object.entries(scopeExpected))if(scope[key]!==value)issue('SCOPE_CHANGED',{key,actual:scope[key]??null});}
 if(stable(manifest.protected_state)!==stable(protectedExpected)||stable(plan.protection)!==stable(protectedExpected))issue('PROTECTED_STATE_CHANGED');
 if(stable((plan.schedule??[]).map(c=>[c.cell_id,c.arm,c.file_concurrency]))!==stable(scheduleExpected)||(plan.schedule??[]).some(c=>c.status!=='not_run'))issue('ABBA_PLAN_CHANGED');
 const files=[];
 for(const file of plan.files??[]){try{files.push({...file,absolute_path:safeResolve(root,file.relative_path)});}catch(error){issue('UNSAFE_RELATIVE_PATH',{path:file.relative_path,message:error.message});}}
 files.sort((a,b)=>a.absolute_path<b.absolute_path?-1:a.absolute_path>b.absolute_path?1:0);
 const expected_names=files.flatMap(f=>f.expected_names??[]);
 if(files.length!==4||files.filter(f=>f.role==='target').length!==1||files.filter(f=>f.role==='peer').length!==3||expected_names.length!==43||new Set(expected_names).size!==43)issue('EXPLICIT_TEST_SET_CHANGED');
 if((manifest.inputs??[]).length!==2||manifest.inputs?.[0]?.id!=='target'||manifest.inputs?.[0]?.relative_root!=='inputs/00-target'||manifest.inputs?.[1]?.id!=='peers'||manifest.inputs?.[1]?.relative_root!=='inputs/10-peers')issue('INPUT_ROOTS_CHANGED');
 for(const input of manifest.inputs??[]){
  let inputRoot;try{inputRoot=safeResolve(root,input.relative_root);}catch(error){issue('UNSAFE_RELATIVE_PATH',{path:input.relative_root,message:error.message});continue;}
  if(stable(input.writable_prefixes)!==stable(['records/']))issue('WRITABLE_PREFIX_CHANGED',{input:input.id});
  const inventory=inventoryTree(inputRoot);issues.push(...inventory.issues.map(i=>({...i,input:input.id})));
  const pinned=new Map();for(const row of input.files??[]){try{safeResolve(inputRoot,row.path);}catch(error){issue('UNSAFE_RELATIVE_PATH',{input:input.id,path:row.path,message:error.message});continue;}if(pinned.has(row.path.toLowerCase()))issue('DUPLICATE_MANIFEST_PATH',{input:input.id,path:row.path});pinned.set(row.path.toLowerCase(),row);const current=inventory.files.find(f=>f.path===row.path);if(!current)issue('IMMUTABLE_FILE_MISSING',{input:input.id,path:row.path});else if(!sameBytes(row,current))issue('IMMUTABLE_FILE_CHANGED',{input:input.id,path:row.path});}
  for(const directory of inventory.directories.filter(d=>!d.includes('/')))if(!(input.allowed_top_directories??[]).includes(directory))issue('UNEXPECTED_TOP_DIRECTORY',{input:input.id,path:directory});
  const added=inventory.files.filter(f=>!pinned.has(f.path.toLowerCase()));for(const row of added)if(!row.path.startsWith('records/'))issue('UNEXPECTED_INPUT_FILE',{input:input.id,path:row.path});
  for(const selected of files.filter(f=>f.relative_path.startsWith(input.relative_root+'/'))){const relative=selected.relative_path.slice(input.relative_root.length+1);if(!pinned.has(relative.toLowerCase()))issue('EXPLICIT_FILE_NOT_PINNED',{path:selected.relative_path});}
  if(input.id==='target'&&!pinned.has('diagnostic-trace.mjs'))issue('TARGET_TRACER_NOT_PINNED');
  if(input.id==='peers'&&inventory.files.some(f=>f.path==='diagnostic-trace.mjs'))issue('PEER_TRACER_FORBIDDEN');
  inputs.push({id:input.id,relative_root:input.relative_root,files:inventory.files,added_records:added});
 }
 for(const dependency of [...(manifest.external_dependencies??[]),...(manifest.historical_source_manifest?[manifest.historical_source_manifest]:[])]){try{if(!path.isAbsolute(dependency.record_ref)||fs.lstatSync(dependency.record_ref).isSymbolicLink())throw new Error('External dependency must be an absolute regular file');const actual={path:dependency.record_ref,...hashFile(dependency.record_ref)};dependencies.push(actual);if(!sameBytes(dependency,actual))issue('EXTERNAL_DEPENDENCY_CHANGED',{path:dependency.record_ref});}catch(error){issue('EXTERNAL_DEPENDENCY_UNAVAILABLE',{path:dependency.record_ref,message:error.message});}}
 let runtime;try{runtime={exec_path:process.execPath,node_version:process.version,...hashFile(process.execPath)};if(manifest.runtime?.exec_path!==runtime.exec_path||manifest.runtime.node_version!==runtime.node_version||manifest.runtime.sha256!==runtime.sha256)issue('RUNTIME_CHANGED');}catch(error){issue('RUNTIME_UNAVAILABLE',{message:error.message});}
 const helpers=inventoryTree(path.join(root,'observer'));issues.push(...helpers.issues);
 const snapshot={metadata,helpers:helpers.files,inputs,dependencies,runtime,protected_state:manifest.protected_state,scope:mode==='explicit_comparison'?scope:scopeExpected};
 if(baseline){for(const key of ['metadata','helpers','dependencies','runtime','protected_state','scope'])if(stable(baseline[key])!==stable(snapshot[key]))issue('BASELINE_CHANGED',{area:key});for(const input of baseline.inputs??[]){const current=inputs.find(i=>i.id===input.id);for(const file of input.files)if(!sameBytes(file,current?.files.find(f=>f.path===file.path)))issue('PREVIOUS_INPUT_RECORD_CHANGED',{input:input.id,path:file.path});}}
 return {complete:issues.length===0,execution_authorized:mode==='explicit_comparison'&&issues.length===0,verification_mode:mode,actual_comparison_cells:0,issues,files,expected_names,plan,scope,snapshot,target_tracer:path.join(root,'inputs/00-target/diagnostic-trace.mjs'),interpretation:mode==='explicit_comparison'?'Explicit on-disk release and byte verification; execution requires the separate single-use actual CLI.':'Read-only local preparation and byte verification only. This check does not authorize candidate execution.'};
}
