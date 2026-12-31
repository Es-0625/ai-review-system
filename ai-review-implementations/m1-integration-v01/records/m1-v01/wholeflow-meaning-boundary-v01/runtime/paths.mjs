/** Exact owned coordinates. This module performs no I/O on import. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

export const N=path.resolve(import.meta.dirname,'..'), B=path.dirname(N), W=path.resolve(N,'../../../../..');
export const RUNS_ROOT=path.join(N,'execution-runs');
export const limits=Object.freeze({R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false});
export function safePath(value){
 assert.ok(typeof value==='string'&&path.isAbsolute(value),'Absolute path required');
 const target=path.resolve(value);let current=target;
 while(!fs.existsSync(current)){
  // existsSync follows links, so inspect a dangling link separately.
  try{assert.equal(fs.lstatSync(current).isSymbolicLink(),false,'Redirected path');}catch(error){if(error.code!=='ENOENT')throw error;}
  const parent=path.dirname(current);assert.notEqual(parent,current,'Missing absolute ancestor');current=parent;
 }
 for(let p=current;;p=path.dirname(p)){
  assert.equal(fs.lstatSync(p).isSymbolicLink(),false,'Redirected path');
  assert.equal(fs.realpathSync(p),p,'Redirected output ancestor');
  if(path.dirname(p)===p)break;
 }
 return target;
}
export function localOnly(overrides){
 if(Object.keys(overrides).length)assert.ok(Array.isArray(globalThis.localForbiddenAttempts)&&process.env.TASK06_PROOF_DIR,'Dependency overrides require the guarded local test process');
 return overrides;
}
export function ownedRunDirectory(value,{fixtureRoot}={}){
 let root=RUNS_ROOT;
 if(fixtureRoot!==undefined){
  localOnly({fixtureRoot});root=safePath(fixtureRoot);
  assert.equal(root,path.join(safePath(process.env.TASK06_PROOF_DIR),'fixtures'),'Fixture root must be owned by this local proof');
 }
 const run=safePath(value);assert.equal(path.dirname(run),root,'Run must be a new owned execution directory');
 assert.match(path.basename(run),/^[A-Za-z0-9][A-Za-z0-9._-]*$/,'Unsafe run name');return run;
}
export function fixedPaths(runDirectory,options={}){
 const run=ownedRunDirectory(runDirectory,options);
 return {roots:[W],environmentDirectory:path.join(run,'environment'),modelDirectory:path.join(run,'evaluation'),reportDirectory:path.join(run,'report'),boundDirectory:path.join(run,'bound'),controlFile:path.join(run,'probe-control.json'),authorizationFile:path.join(run,'probe-authorization.json'),evaluationControlFile:path.join(run,'evaluation-control.json'),evaluationAuthorizationFile:path.join(run,'evaluation-authorization.json'),formalCore:{root:path.resolve(B,'../..'),planDirectory:path.join(B,'formal-plan-09'),runDirectory:path.join(B,'formal-run-09')}};
}
export function inspectPaths(paths,runDirectory,options={}){
 assert.deepEqual(paths,fixedPaths(runDirectory,options),'Exact new preparation paths required');
 for(const [key,value] of Object.entries(paths))if(key!=='roots'&&key!=='formalCore')safePath(value);
 return {status:'passed'};
}
