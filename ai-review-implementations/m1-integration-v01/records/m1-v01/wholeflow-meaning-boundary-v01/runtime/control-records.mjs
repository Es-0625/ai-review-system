/** Wholeflow restoration context; C40's 57/84 capture is deliberately not used. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {failureRecords} from '../../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v40/control-restoration.mjs';
import {N,safePath,ownedRunDirectory,fixedPaths,limits} from './paths.mjs';

export const bytes=value=>Buffer.from(JSON.stringify(value,null,2)+'\n');
export const hash=value=>crypto.createHash('sha256').update(value).digest('hex');
export function descriptor(file){const absolute=safePath(file),raw=fs.readFileSync(absolute);return {record_ref:absolute,sha256:hash(raw),bytes:raw.length};}
export const read=file=>JSON.parse(fs.readFileSync(safePath(file),'utf8'));
function descriptorShape(ref){
 assert.ok(ref&&typeof ref.record_ref==='string','Pinned descriptor required');
 assert.ok(path.isAbsolute(ref.record_ref),'Absolute descriptor required');assert.equal(path.resolve(ref.record_ref),ref.record_ref,'Canonical absolute descriptor required');
 assert.ok(Number.isSafeInteger(ref.bytes)&&ref.bytes>=0,'Pinned byte length required');assert.match(ref.sha256??'',/^[a-f0-9]{64}$/,'Pinned digest required');
}
export function readPinned(ref){
 descriptorShape(ref);const file=safePath(ref.record_ref);
 const raw=fs.readFileSync(file);assert.equal(raw.length,ref.bytes,'Pinned byte length changed: '+file);assert.equal(hash(raw),ref.sha256,'Pinned bytes changed: '+file);return raw;
}
const object=ref=>JSON.parse(readPinned(ref).toString('utf8'));
const samePin=(left,right,label)=>{assert.deepEqual(left,right,label);};
const inside=(file,root,label)=>{assert.equal(path.dirname(safePath(file)),root,label);};
function unlinkedTarget(file){
 try{const stat=fs.statSync(file);assert.equal(stat.isFile(),true,'Control target must be a file');assert.equal(stat.nlink,1,'Hard-linked control target is unsafe');}
 catch(error){if(error.code!=='ENOENT')throw error;}
}

/** Only immutable binding inputs are consulted here; readiness/options/live bytes are later inputs. */
export function captureEvaluationControl(recordDirectory,options={}){
 const records=safePath(recordDirectory);assert.equal(fs.statSync(records).isDirectory(),true,'Explicit record directory required');
 const before=read(path.join(records,'preservation-before.json'));
 assert.equal(before.schema_version,'M1-MEANING-EVALUATION-PRESERVATION-0.1','Wholeflow preservation context required');
 const preparation=before.preparation_coordinates,coordinates=object(preparation);
 assert.equal(coordinates.schema_version,'M1-ATTRIBUTION-PREFLIGHT-COORDINATES-0.1','Wholeflow preparation coordinates required');
 const runDirectory=ownedRunDirectory(coordinates.run_directory,options);
 assert.equal(preparation.record_ref,path.join(runDirectory,'coordinates.json'),'Preparation must own its coordinates');
 assert.equal(records,path.join(runDirectory,'runtime-records'),'Explicit new runtime record directory required');
 assert.deepEqual(before.owned_paths,{run_directory:runDirectory,record_directory:records},'Owned paths changed');
 assert.deepEqual(coordinates.paths,fixedPaths(runDirectory,options),'Exact new preparation paths required');
 const controlFile=safePath(before.evaluation_control?.record_ref);
 assert.equal(controlFile,coordinates.paths.evaluationControlFile,'Original target differs from preparation coordinates');
 unlinkedTarget(controlFile);
 assert.notEqual(controlFile,safePath(before.control_snapshot?.record_ref),'Snapshot must be separate from live control');
 assert.equal(before.control_snapshot.record_ref,path.join(records,'evaluation-control-original.json'),'Snapshot must be in the owned record directory');
 const originalBytes=readPinned(before.control_snapshot),initialBytes=readPinned(coordinates.evaluation_initial_control);
 inside(coordinates.evaluation_initial_control.record_ref,path.join(runDirectory,'records'),'Initial control descriptor must be owned by preparation');
 assert.deepEqual(initialBytes,originalBytes,'Snapshot differs from initial control descriptor');
 assert.equal(before.evaluation_control.sha256,before.control_snapshot.sha256,'Original target pin differs from snapshot');
 assert.equal(before.evaluation_control.bytes,before.control_snapshot.bytes,'Original target length differs from snapshot');
 const original=JSON.parse(originalBytes.toString('utf8'));
 assert.equal(original.schema_version,'M1-ATTRIBUTION-EVALUATION-PREPARED-CONTROL-0.1');
 assert.equal(original.action,'pause');assert.equal(original.authorized,false);assert.equal(original.permission,null);
 for(const value of [before,coordinates,original])for(const [key,expected] of Object.entries(limits))assert.deepEqual(value[key],expected,key);
 for(const key of ['plan','source_manifest']){samePin(before[key],coordinates[key],key+' preservation changed');samePin(original[key],coordinates[key],key+' initial binding changed');descriptorShape(coordinates[key]);}
 assert.equal(path.dirname(coordinates.plan.record_ref),path.join(runDirectory,'records'),'Plan must be owned by preparation');
 assert.equal(coordinates.source_manifest.record_ref,path.join(N,'source-manifest.json'),'New source manifest required');
 // Plan/source descriptors are bound above. Their current bytes belong to the
 // protected readiness phase: stale downstream inputs must not prevent restore.
 return {before,coordinates,preparationRef:preparation,recordDirectory:records,runDirectory,controlFile,original,originalBytes,paths:coordinates.paths};
}

export function restoreEvaluationControl(snapshot){
 const target=safePath(snapshot.controlFile);assert.equal(target,path.join(snapshot.runDirectory,'evaluation-control.json'),'Captured target changed');
 unlinkedTarget(target);
 let current;try{current=fs.readFileSync(target);}catch(error){if(error.code!=='ENOENT')throw error;}
 const rewritten=!current?.equals(snapshot.originalBytes);
 if(rewritten)fs.writeFileSync(target,snapshot.originalBytes);
 assert.deepEqual(fs.readFileSync(target),snapshot.originalBytes,'Restored control differs from original bytes');
 return {restored:true,rewritten};
}
export function recordWriter(snapshot){
 const records=safePath(snapshot.recordDirectory);assert.equal(records,path.join(snapshot.runDirectory,'runtime-records'),'Owned record directory required');
 return (name,value)=>{assert.equal(path.basename(name),name,'Simple record name required');const file=path.join(records,name);safePath(file);fs.writeFileSync(file,bytes(value),{flag:'wx'});return descriptor(file);};
}
export const saveStart=(snapshot,value)=>recordWriter(snapshot)('execution-start-v01.json',value);
export const saveCompletionControl=snapshot=>recordWriter(snapshot)('evaluation-control-at-completion-v01.json',read(snapshot.controlFile));
export const isEntrypoint=url=>Boolean(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(url));

/** Narrow copy of C40/evaluation-records.mjs writeResult; callback and error event stay paired. */
export function writeResult(result,stream=process.stdout){
 return new Promise((resolve,reject)=>{
  const onError=error=>reject(error);stream.once('error',onError);
  try{stream.write(JSON.stringify(result)+'\n',error=>{if(error){reject(error);return;}stream.off('error',onError);resolve();});}
  catch(error){stream.off('error',onError);reject(error);}
 });
}
export async function printFailure(error){
 process.exitCode=1;
 try{await writeResult({status:'failed_execution_wrapper',errors:failureRecords(error?.failures??[{phase:'initialization',error}]),execution_result:error?.executionResult??null,automatic_retries:0},process.stderr);}catch{/* The original failure and exit status remain authoritative if stderr is unavailable. */}
}
