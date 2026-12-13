import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from '../observability/phase-observer.mjs';
import {readFileSync,lstatSync,realpathSync} from 'node:fs';
import {resolve,join,relative,isAbsolute,sep} from 'node:path';
import {createHash} from 'node:crypto';

export const REQUIRED_DIRECTORIES=Object.freeze(['candidate','legacy','plan','comparison-plan','plan-v03','controller-plan-v03','reference']);
export const REQUIRED_SEEDS=Object.freeze(['records/preparation.json','records/current-user-request.md','records/runtime-selection-observation.json','records/spec-review-evidence-1796365177109/contradictory-mandatory-answer.json']);
export const REQUIRED_ORACLES=Object.freeze(Array.from({length:12},(_,i)=>'plan/oracles/D'+String(i+1).padStart(2,'0')+'.expected.json'));
const hash=b=>createHash('sha256').update(b).digest('hex');
const samePath=(a,b)=>typeof a==='string'&&typeof b==='string'&&resolve(a)===resolve(b);
const validHash=h=>typeof h==='string'&&/^[a-f0-9]{64}$/.test(h);
const safeRelative=p=>typeof p==='string'&&p.length>0&&!isAbsolute(p)&&!p.includes('\\')&&!p.includes(':')&&p.split('/').every(t=>t!==''&&t!=='.'&&t!=='..');

/** Local, read-only readiness check. Completion attests the initial copy;
 * product edits are separately hashed by candidateSnapshot.
 * Historical seeds and the old oracle dependencies remain immutable. */
function inspectPreparationPhaseBody(root){
 const target=resolve(root),errors=[],checks=[];let missing=false,invalid=false;
 const fail=(label,error)=>{const unavailable=error?.code==='ENOENT';missing||=unavailable;invalid||=!unavailable;errors.push(label+': '+(error?.message??error));};
 const guard=(label,fn)=>{try{const value=fn();checks.push({id:label,status:'passed'});return value;}catch(error){fail(label,error);checks.push({id:label,status:error?.code==='ENOENT'?'unavailable':'failed'});return null;}};
 const require=(ok,message)=>{if(!ok)throw new Error(message);};
 const readJSON=p=>JSON.parse(readFileSync(p,'utf8'));
 function ordinaryPath(base,rel,kind='file'){
  require(safeRelative(rel),'unsafe relative path '+String(rel));
  const resolvedBase=realpathSync(base);let p=base;
  for(const part of rel.split('/')){p=join(p,part);require(!lstatSync(p).isSymbolicLink(),'symbolic link not allowed: '+rel);}
  const r=relative(resolvedBase,realpathSync(p));
  require(r!==''&&r!=='..'&&!r.startsWith('..'+sep)&&!isAbsolute(r),'path escapes root: '+rel);
  require(kind==='directory'?lstatSync(p).isDirectory():lstatSync(p).isFile(),kind+' required: '+rel);return p;
 }
 function verifyDescriptor(p,descriptor){
  require(descriptor&&Number.isSafeInteger(descriptor.bytes)&&descriptor.bytes>=0&&validHash(descriptor.sha256),'invalid bytes/hash descriptor');
  const bytes=readFileSync(p);require(bytes.length===descriptor.bytes&&hash(bytes)===descriptor.sha256,'bytes/hash mismatch at '+p);return bytes;
 }
 const completion=guard('records/copy-completion.json',()=>{
  const c=readJSON(ordinaryPath(target,'records/copy-completion.json'));
  require(c.schema_version==='M07-COPY-COMPLETION-0.1'&&c.status==='completed'&&c.hash_verification==='passed','copy-completion must be completed and hash verification passed');
  require(samePath(c.target,target),'copy-completion target differs from current root');
  require(Array.isArray(c.directories)&&REQUIRED_DIRECTORIES.every(d=>c.directories.includes(d)),'copy-completion missing required directories');
  require(Array.isArray(c.seed_files)&&REQUIRED_SEEDS.every(p=>c.seed_files.includes(p)),'copy-completion missing required seed declaration');
  require(Array.isArray(c.files)&&c.files.length>0,'copy-completion has no copied files');
  require(new Set(c.files.map(f=>f.path)).size===c.files.length,'copy-completion repeats a file path');
  require(REQUIRED_SEEDS.every(p=>c.files.some(f=>f.path===p)),'copy-completion file manifest missing required seed');
  return c;
 });
 for(const dir of REQUIRED_DIRECTORIES)guard(dir,()=>ordinaryPath(target,dir,'directory'));
 if(completion)for(const entry of completion.files)guard('copied '+entry.path,()=>{
  const p=ordinaryPath(target,entry.path);
  require(Number.isSafeInteger(entry.bytes)&&entry.bytes>=0&&validHash(entry.sha256),'invalid historical copied-file descriptor');
  if(REQUIRED_SEEDS.includes(entry.path))verifyDescriptor(p,entry);
 });
 const preparation=guard('records/preparation.json',()=>readJSON(ordinaryPath(target,'records/preparation.json')));
 const dependencies=guard('records/preparation-dependencies.json',()=>{
  const d=readJSON(ordinaryPath(target,'records/preparation-dependencies.json'));
  require(d.schema_version==='M07-PREPARATION-DEPENDENCIES-0.1','wrong preparation dependency version');
  require(preparation&&samePath(d.historical_source,preparation.source),'historical source differs from preserved preparation.json');
  require(samePath(d.historical_preparation?.record_ref,join(target,'records/preparation.json')),'historical preparation descriptor points elsewhere');
  verifyDescriptor(join(target,'records/preparation.json'),d.historical_preparation);
  require(Array.isArray(d.oracles)&&d.oracles.length===12&&new Set(d.oracles.map(o=>o.relative_path)).size===12&&REQUIRED_ORACLES.every(p=>d.oracles.some(o=>o.relative_path===p)),'exactly twelve expected oracle dependencies required');
  return d;
 });
 if(dependencies){
  const d=dependencies;
  const manifest=guard('historical dependency manifest',()=>{
   require(samePath(d.source_manifest?.record_ref,join(d.historical_source,'bundle-manifest.json')),'historical manifest points outside recorded source');
   const p=ordinaryPath(d.historical_source,'bundle-manifest.json');
   return JSON.parse(verifyDescriptor(p,d.source_manifest));
  });
  for(const o of d.oracles)guard('external oracle '+o.relative_path,()=>{
   require(samePath(o.record_ref,join(d.historical_source,o.relative_path)),'external oracle record_ref is not the expected historical source path');
   const p=ordinaryPath(d.historical_source,o.relative_path);verifyDescriptor(p,o);
   const entry=manifest?.files?.find(f=>f.path===o.relative_path);
   require(entry&&entry.bytes===o.bytes&&entry.sha256===o.sha256,'oracle dependency differs from pinned historical manifest');
  });
 }
 return {schema_version:'M07-COPY-READINESS-0.1',status:errors.length?(invalid?'failed':missing?'unavailable':'failed'):'passed',target,checks,errors,external_dependency_count:dependencies?.oracles.length??null,standalone:false,actual_model_calls:0,interpretation:'local copy/dependency readiness only; no model evaluation or current product integrity seal'};
}


export function inspectPreparation(...args){return phaseSync('preparation.inspect',()=>inspectPreparationPhaseBody(...args),{});}
