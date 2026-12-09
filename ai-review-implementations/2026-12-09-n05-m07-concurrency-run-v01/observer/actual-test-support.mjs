// Authored inert metadata only. Never execute an input test from these fixtures.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {root,plan,uniqueDirectory} from './test-support.mjs';
import {writeJSON,hashFile,inventoryTree} from './io.mjs';
export function authorityFixture(label){
 const directory=uniqueDirectory('authored-actual-'+label);
 fs.cpSync(path.join(root,'observer'),path.join(directory,'observer'),{recursive:true,errorOnExist:true,force:false});
 fs.mkdirSync(path.join(directory,'plan'));fs.copyFileSync(path.join(root,'plan/comparison-plan-v01.json'),path.join(directory,'plan/comparison-plan-v01.json'));
 fs.mkdirSync(path.join(directory,'records'));
 writeJSON(path.join(directory,'scope.json'),{schema_version:'M07-CONCURRENCY-SCOPE-0.1',mode:'explicit_comparison',actual_comparison_authorized:true,genuine_probes_authorized:false,model_evaluation_authorized:false});
 const authorization=JSON.parse(fs.readFileSync(path.join(root,'records/authorization-plan-v01.json')));authorization.root=directory;
 writeJSON(path.join(directory,'records/authorization-plan-v01.json'),authorization);
 fs.writeFileSync(path.join(directory,'records/current-user-request.md'),'# Authored unit fixture only\n> 권고대로 실행\n',{flag:'wx'});
 const manifest={source_plan_sha256:hashFile(path.join(directory,'plan/comparison-plan-v01.json')).sha256,protected_state:structuredClone(plan.protection),runtime:{exec_path:process.execPath,node_version:process.version,...hashFile(process.execPath)},external_dependencies:[],inputs:[]};
 for(const [id,relative_root] of [['target','inputs/00-target'],['peers','inputs/10-peers']]){
  const input={id,relative_root,files:[],allowed_top_directories:['candidate','records'],writable_prefixes:['records/']};
  const relatives=plan.files.filter(f=>f.relative_path.startsWith(relative_root+'/')).map(f=>f.relative_path.slice(relative_root.length+1));if(id==='target')relatives.push('diagnostic-trace.mjs');
  for(const relative of relatives){const file=path.join(directory,relative_root,relative);fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,'// Inert authored bytes; never run\n',{flag:'wx'});input.files.push({path:relative,...hashFile(file)});}
  manifest.inputs.push(input);
 }
 writeJSON(path.join(directory,'input-manifest.json'),manifest);
 for(const gate of ['local_validation','spec','quality'])writeJSON(path.join(directory,'records',gate+'.json'),{status:'passed',authored_fixture:true});
 const pin=relative=>({path:relative,...hashFile(path.join(directory,relative))});
 const release={schema_version:'M07-ACTUAL-COMPARISON-RELEASE-0.1',root:directory,fixed_plan_sha256:manifest.source_plan_sha256,schedule:plan.schedule.map(c=>c.cell_id),status:'released_after_local_validation_and_independent_reviews',actual_comparison_authorized:true,genuine_probes_authorized:false,model_evaluation_authorized:false,automatic_retries:0,replacement_cells:0,authority_record:pin('records/authorization-plan-v01.json'),request_record:pin('records/current-user-request.md'),scope:pin('scope.json'),input_manifest:pin('input-manifest.json'),observer_files:inventoryTree(path.join(directory,'observer')).files,reviews:Object.fromEntries(['local_validation','spec','quality'].map(gate=>[gate,{...pin('records/'+gate+'.json'),status:'passed'}]))};
 writeJSON(path.join(directory,'records/actual-comparison-release-v01.json'),release);
 return {directory,release,pin,load:module=>import(pathToFileURL(path.join(directory,'observer',module)).href)};
}
export function preserveAndChange(directory,relative,change){const file=path.join(directory,relative);fs.copyFileSync(file,file+'.original',fs.constants.COPYFILE_EXCL);const value=JSON.parse(fs.readFileSync(file));change(value);fs.writeFileSync(file,JSON.stringify(value,null,2)+'\n');}
