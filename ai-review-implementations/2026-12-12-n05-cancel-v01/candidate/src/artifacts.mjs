import {detailSync,detailRoot} from '../test/support/detail-observer-v01.mjs';
import {createHash} from 'node:crypto';
import {mkdirSync,readdirSync,writeFileSync,readFileSync,realpathSync,statSync} from 'node:fs';
import {resolve,relative,isAbsolute,join} from 'node:path';
export const jsonBytes=value=>Buffer.from(JSON.stringify(value,null,2)+'\n','utf8');
export const sha256=value=>detailSync('artifact.sha256',()=>createHash('sha256').update(value).digest('hex'));
export const clone=value=>structuredClone(value);
export class EvidenceError extends Error {
 constructor(message,status='failed',code='EVIDENCE_INVALID'){super(message);this.name='EvidenceError';this.status=status;this.code=code;}
}
export const inside=(file,root)=>{const r=relative(root,file);return r===''||(!r.startsWith('..'+(process.platform==='win32'?'\\':'/'))&&r!=='..'&&!isAbsolute(r));};
function checkedPathDetailBody(recordRef,{roots,baseDirectory}={}) {
 if(typeof recordRef!=='string'||!recordRef.trim()||!Array.isArray(roots)||!roots.length)throw new EvidenceError('Explicit record path and allowed roots required');
 const lexical=resolve(baseDirectory??roots[0],recordRef);
 if(!roots.some(r=>inside(lexical,resolve(r))))throw new EvidenceError('Record path outside declared roots');
 try{
  const canonical=realpathSync(lexical),allowed=roots.map(r=>realpathSync(r));
  if(!allowed.some(r=>inside(canonical,r)))throw new EvidenceError('Resolved record path escapes allowed roots');
  if(!statSync(canonical).isFile())throw new EvidenceError('Artifact must be a regular file');
  return canonical;
 }catch(e){if(e instanceof EvidenceError)throw e;throw new EvidenceError('Required artifact cannot be read: '+e.message,'unavailable','EVIDENCE_UNAVAILABLE');}
}
function readPathDetailBody(recordRef,options){
 const path=checkedPath(recordRef,options);let bytes;
 try{bytes=detailSync('artifact.read_bytes',()=>readFileSync(path));}catch(e){throw new EvidenceError('Required artifact read failed: '+e.message,'unavailable','EVIDENCE_UNAVAILABLE');}
 return {bytes,descriptor:{record_ref:path,sha256:sha256(bytes),bytes:bytes.length}};
}
function readArtifactDetailBody(descriptor,options){
 if(!descriptor||typeof descriptor.record_ref!=='string'||!/^[a-f0-9]{64}$/.test(descriptor.sha256??'')||!Number.isSafeInteger(descriptor.bytes)||descriptor.bytes<0)throw new EvidenceError('Invalid artifact descriptor');
 const {bytes}=readPath(descriptor.record_ref,options);
 if(bytes.length!==descriptor.bytes||sha256(bytes)!==descriptor.sha256)throw new EvidenceError('Artifact byte length or SHA-256 mismatch');
 return bytes;
}
export class ArtifactStore {
 constructor(directory){this.directory=resolve(directory);mkdirSync(this.directory,{recursive:true});this.sequence=readdirSync(this.directory).reduce((n,s)=>Math.max(n,Number(s.match(/^(\d+)-/)?.[1]??0)),0);}
 writeBytes(kind,value,extension='bin'){
  if(!/^[a-z][a-z0-9-]*$/.test(kind)||!/^[a-z]+$/.test(extension))throw new EvidenceError('Unsafe artifact label');
  if(typeof value!=='string'&&!(value instanceof Uint8Array))throw new TypeError('Exact bytes or text required');
  const bytes=Buffer.from(value);
  for(;;){
   const path=join(this.directory,String(++this.sequence).padStart(6,'0')+'-'+kind+'.'+extension);
   try{writeFileSync(path,bytes,{flag:'wx'});return {record_ref:path,sha256:sha256(bytes),bytes:bytes.length};}
   catch(e){if(e.code!=='EEXIST')throw new EvidenceError('Artifact storage unavailable: '+e.message,'unavailable','STORAGE_UNAVAILABLE');}
  }
 }
 append(kind,value){return this.writeBytes(kind,jsonBytes(value),'json');}
}
export const row=(check_id,status,reason,evidence_refs=[],required=true)=>({check_id,status,required,reason,evidence_refs});
export function aggregate(rows){
 const needed=rows.filter(r=>r.required);
 if(needed.some(r=>r.status==='failed'))return 'failed';
 if(!needed.length||needed.some(r=>r.status!=='passed'))return 'unavailable';
 return 'passed';
}
export function makeCheck(request_identity,phase,checkpoint,rows,subjects){
 return {schema_version:'N05-CHECK-0.1',record_kind:'execution',request_identity:clone(request_identity),checks_version:'N05-CHECKS-0.1',phase,subjects:clone(subjects),rows:clone(rows),status:aggregate(rows),checked_at:new Date().toISOString(),checkpoint};
}
export const resultOf=(record,descriptor)=>({status:record.status,record:descriptor,reason:record.rows.filter(r=>r.required&&r.status!=='passed').map(r=>r.check_id+': '+r.reason).join('; ')||'실제 필수 검사 통과. 의미 정확성은 별도 확인 대상이다.'});
export const notRun=reason=>({status:'not_run',record:null,reason});


export function checkedPath(...args){return detailSync('artifact.path_check',()=>checkedPathDetailBody(...args));}

export function readPath(...args){return detailSync('artifact.read_path',()=>readPathDetailBody(...args));}

export function readArtifact(...args){return detailSync('artifact.read',()=>readArtifactDetailBody(...args));}
