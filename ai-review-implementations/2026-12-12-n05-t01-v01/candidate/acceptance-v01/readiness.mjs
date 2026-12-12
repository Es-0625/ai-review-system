import fs from 'node:fs';
import {join,resolve,relative,isAbsolute,toNamespacedPath,sep} from 'node:path';
import {createHash} from 'node:crypto';
import {isDeepStrictEqual} from 'node:util';
import {inspectPreparation} from '../preparation/readiness.mjs';
const hash=b=>createHash('sha256').update(b).digest('hex');
const require=(yes,message)=>{if(!yes)throw new Error(message);};
export function ordinaryFile(root,rel){
 require(typeof rel==='string'&&!isAbsolute(rel)&&!rel.includes('\\')&&!rel.includes(':')&&rel.split('/').every(x=>x&&x!=='.'&&x!=='..'),'Unsafe relative path: '+rel);
 const base=resolve(root);require(!fs.lstatSync(toNamespacedPath(base)).isSymbolicLink(),'Root alias forbidden');let p=base;
 for(const part of rel.split('/')){p=join(p,part);require(!fs.lstatSync(toNamespacedPath(p)).isSymbolicLink(),'Linked path forbidden: '+rel);}
 const r=relative(fs.realpathSync.native(toNamespacedPath(base)),fs.realpathSync.native(toNamespacedPath(p)));
 require(r!==''&&r!=='..'&&!r.startsWith('..'+sep)&&!isAbsolute(r),'Path escapes root');
 require(fs.lstatSync(toNamespacedPath(p)).isFile(),'Regular file required');return toNamespacedPath(p);
}
// policy is a frozen descriptor supplied by code, never by a model response.
// Exposed for small authored local negative fixtures; production entry below
// always loads the candidate-pinned policy.
export function inspectAdditional(root,policy){
 const errors=[],checks=[];let verified=0,rebinding=0;
 const check=(id,fn)=>{try{const value=fn();checks.push({id,status:'passed'});return value;}catch(e){const status=['ENOENT','EACCES','EPERM','EIO'].includes(e.code)?'unavailable':'failed';checks.push({id,status});errors.push({id,status,message:String(e.message)});return null;}};
 const read=(rel,pin)=>{const b=fs.readFileSync(ordinaryFile(root,rel));require(hash(b)===pin,'SHA256 mismatch: '+rel);return b;};
 const inventory=check('inventory',()=>JSON.parse(read(policy.inventory,policy.inventory_sha256)));
 const manifest=check('manifest',()=>JSON.parse(read(policy.manifest,policy.manifest_sha256)));
 let valid=false;
 if(inventory&&manifest)valid=!!check('inventory_binding',()=>{
  require(inventory.manifest===policy.manifest&&inventory.manifest_sha256===policy.manifest_sha256,'Inventory/manifest binding differs');
  require(Array.isArray(inventory.files)&&inventory.files.length===policy.seed_count&&inventory.seed_count===policy.seed_count,'Seed count differs');
  const seedRows=manifest.files.filter(r=>r.path.startsWith('records/'));
  require(seedRows.length===policy.seed_count&&new Set(seedRows.map(r=>r.path)).size===policy.seed_count,'Manifest seed list differs');
  require(new Set(inventory.files.map(r=>r.path)).size===policy.seed_count,'Duplicate seed');
  for(const r of inventory.files){const m=seedRows.find(m=>m.path===r.path);require(m&&m.sha256===r.historical_seed_sha256,'Historical seed binding differs: '+r.path);require(r.target_rebinding_allowed===Object.hasOwn(policy.rebinding,r.path),'Unauthorized rebinding flag');}
  return true;
 });
 if(valid)for(const row of inventory.files)check(row.path,()=>{
  const b=fs.readFileSync(ordinaryFile(root,row.path)),rebind=policy.rebinding[row.path];
  if(rebind){
   const original=read(rebind.before_ref,row.sha256);require(original.length===row.bytes,'Original bytes differ');
   const expected=JSON.parse(original),actual=JSON.parse(b);
   if(row.path==='records/copy-completion.json')expected.target=resolve(root);
   else if(row.path==='records/preparation-dependencies.json')expected.historical_preparation.record_ref=join(resolve(root),'records/preparation.json');
   else throw new Error('Rebinding not permitted');
   require(isDeepStrictEqual(actual,expected),'Non-location metadata changed');
   require(hash(b)===rebind.current_sha256,'Rebound current bytes differ');rebinding++;
  }else require(b.length===row.bytes&&hash(b)===row.sha256,'Seed bytes/SHA256 mismatch');
  verified++;return true;
 });
 return {status:errors.some(e=>e.status==='failed')?'failed':errors.length?'unavailable':'passed',checks,errors,verified_seeds:verified,required_seeds:policy.seed_count,rebinding_verified:rebinding,tests_started:0,actual_model_calls:0};
}
export function inspectAcceptancePreparation(root){
 let policy;try{policy=JSON.parse(fs.readFileSync(new URL('./dependency-pins.json',import.meta.url),'utf8'));}catch(e){return {status:'unavailable',errors:[{message:e.message}],tests_started:0,actual_model_calls:0};}
 const previous=inspectPreparation(root),additional=inspectAdditional(root,policy);
 const states=[previous.status,additional.status];return {status:states.includes('failed')?'failed':states.every(s=>s==='passed')?'passed':'unavailable',previous,additional,tests_started:0,actual_model_calls:0};
}
export async function startAfterPreparation({root,start}){
 const preparation=inspectAcceptancePreparation(root);
 if(preparation.status!=='passed')return {status:preparation.status,preparation,tests_started:0,actual_model_calls:0};
 return {preparation,tests_started:1,result:await start(),actual_model_calls:0};
}
