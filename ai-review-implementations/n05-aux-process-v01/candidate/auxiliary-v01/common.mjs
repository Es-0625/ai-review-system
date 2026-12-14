import fs from 'node:fs';
import {resolve,relative,isAbsolute,sep,join} from 'node:path';
import {createHash} from 'node:crypto';
export const hash=b=>createHash('sha256').update(b).digest('hex');
export const put=(p,v)=>fs.writeFileSync(p,JSON.stringify(v,null,2)+'\n',{flag:'wx'});
export const versions=Object.freeze({intent:'N05-AUX-PROCESS-INTENT-0.1',event:'N05-AUX-PROCESS-EVENT-0.1',journal:'N05-AUX-PROCESS-JOURNAL-0.1',assessment:'N05-AUX-PROCESS-ASSESSMENT-0.1',plan:'N05-AUX-EXECUTION-PLAN-0.1'});
export const events=new Set(['spawn_attempt','spawn_observed','spawn_error','process_error','control_requested','control_result','exit_observed','close_observed','artifact_persistence_failed','journal_failed']);
export function requireValue(ok,code){if(!ok)throw Object.assign(new Error(code),{code});}
export function safePath(root,name,{missing=false,directory=false}={}){
 const base=resolve(root),p=resolve(base,name),rel=relative(base,p);
 requireValue(rel&&rel!=='..'&&!rel.startsWith('..'+sep)&&!isAbsolute(rel),'AUX_PATH_ESCAPE');
 let part=base;
 requireValue(!fs.lstatSync(base).isSymbolicLink(),'AUX_PATH_ALIAS');
 for(const name of rel.split(sep)){
  part=join(part,name);if(!fs.existsSync(part)){if(missing)continue;throw Object.assign(new Error('AUX_PATH_MISSING'),{code:'ENOENT'});}
  requireValue(!fs.lstatSync(part).isSymbolicLink(),'AUX_PATH_ALIAS');
  requireValue(resolve(fs.realpathSync.native(part)).toLowerCase()===resolve(part).toLowerCase(),'AUX_PATH_ALIAS');
 }
 if(!missing)requireValue(directory?fs.statSync(p).isDirectory():fs.statSync(p).isFile(),'AUX_PATH_KIND');
 return p;
}
export function fileDescriptor(root,name){const b=fs.readFileSync(safePath(root,name));return {path:name,sha256:hash(b),bytes:b.length};}
export function environmentShape(environment,profile){
 const keys=Object.keys(environment).map(k=>k.toUpperCase()).sort();
 requireValue(new Set(keys).size===keys.length,'AUX_ENV_DUPLICATE_KEY');
 requireValue(['empty','systemroot_only','inherited_original'].includes(profile),'AUX_ENV_PROFILE');
 if(profile==='empty')requireValue(keys.length===0,'AUX_ENV_PROFILE');
 if(profile==='systemroot_only')requireValue(keys.length===1&&keys[0]==='SYSTEMROOT','AUX_ENV_PROFILE');
 return {profile,has_node_options:keys.includes('NODE_OPTIONS'),has_n05_observer_keys:keys.some(k=>k.startsWith('N05_COLLECT_')||k.startsWith('N05_ACCEPTANCE_')),key_names_sha256:hash(JSON.stringify(keys))};
}
export function inspectPlan(plan,input){
 requireValue(plan?.schema_version===versions.plan&&['local_check','diagnostic'].includes(plan.scope)&&plan.scope===input?.execution_context?.scope,'AUX_SCOPE');
 requireValue(plan.actual_model_execution_allowed===false&&plan.automatic_retry===false&&Array.isArray(plan.cases)&&plan.cases.length>0,'AUX_PLAN');
 requireValue(new Set(plan.cases.map(c=>c.case_id)).size===plan.cases.length,'AUX_DUPLICATE_CASE');
 for(const c of plan.cases){
  requireValue(typeof c.case_id==='string'&&c.case_id.length>0&&c.role==='local_fixture_auxiliary'&&c.process_role==='local_fake_server'&&c.expected_workers===0&&c.expected_descendants===0,'AUX_ROLE');
  requireValue(['empty','systemroot_only','inherited_original'].includes(c.environment.profile)&&Array.isArray(c.argv_template)&&c.invocations===1,'AUX_CASE_SHAPE');
  requireValue([c.owner_source,c.fixture,c.expectation_ref].every(d=>typeof d?.path==='string'&&/^[a-f0-9]{64}$/.test(d.sha256))&&/^[a-f0-9]{64}$/.test(c.argv_shape)&&typeof c.artifact_rel==='string','AUX_CASE_RESOURCES');
  requireValue(c.executable.target_kind==='runtime_binary'||(c.executable.target_kind==='authored_missing_target'&&c.executable.sha256===null&&c.executable.expected_absent===true&&['S04','R05'].includes(c.case_id)),'AUX_EXECUTABLE_KIND');
  if(c.executable.target_kind==='runtime_binary')requireValue(/^[a-f0-9]{64}$/.test(c.executable.sha256),'AUX_EXECUTABLE_HASH');
  requireValue(hash(JSON.stringify(c.argv_template))===c.argv_shape,'AUX_ARGV_PLAN_HASH');
  requireValue(typeof c.argv_template[0]==='string'&&resolve(c.argv_template[0].replaceAll('<ROOT>',input.root))===resolve(input.root,c.fixture.path),'AUX_SCRIPT_TARGET');
 }
 return plan;
}
export function sanitizeArgs(args,root,artifact){
 return args.map(a=>String(a).replaceAll(resolve(artifact),'<ARTIFACT>').replaceAll(resolve(artifact).replaceAll('\\','/'),'<ARTIFACT>').replaceAll(resolve(root),'<ROOT>').replaceAll(resolve(root).replaceAll('\\','/'),'<ROOT>'));
}
