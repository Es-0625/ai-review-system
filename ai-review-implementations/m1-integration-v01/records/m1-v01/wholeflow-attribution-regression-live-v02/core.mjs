import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
export const ROOT=import.meta.dirname;
export const DEFAULT_MATERIALS=path.resolve(ROOT,'../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v29/regression-v01');
export const INVARIANTS=Object.freeze({R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false});
export const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
export const bytes=o=>Buffer.from(JSON.stringify(o,null,2)+'\n','utf8');
export const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
export const text=x=>typeof x==='string'&&x.trim().length>0;
export function exact(o,keys){assert.ok(o&&typeof o==='object'&&!Array.isArray(o));assert.deepEqual(Object.keys(o).sort(),[...keys].sort());}
export function freeze(o){if(o&&typeof o==='object'&&!ArrayBuffer.isView(o)){Object.values(o).forEach(freeze);Object.freeze(o);}return o;}
export function inside(root,file){const r=path.relative(root,path.resolve(file));assert.ok(r&&!r.startsWith('..')&&!path.isAbsolute(r),'Path must stay inside connector folder');return path.resolve(file);}
export function descriptor(file){const b=fs.readFileSync(file);return {record_ref:path.resolve(file),sha256:hash(b),bytes:b.length};}
export function verifyPin(pin){assert.ok(pin&&text(pin.record_ref)&&/^[a-f0-9]{64}$/.test(pin.sha256)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0,'Invalid source pin');assert.deepEqual(descriptor(pin.record_ref),{record_ref:path.resolve(pin.record_ref),sha256:pin.sha256,bytes:pin.bytes},'Source pin changed: '+pin.record_ref);}
export function storeAt(directory){
 directory=inside(ROOT,directory);
 // Reject links in existing parents; never follow a link outside the workspace.
 for(let p=path.dirname(directory);p.startsWith(ROOT);p=path.dirname(p))if(fs.existsSync(p))assert.equal(fs.lstatSync(p).isSymbolicLink(),false,'Linked output parent is not allowed');
 fs.mkdirSync(path.dirname(directory),{recursive:true});fs.mkdirSync(directory);
 let sequence=0;const registered=[];
 function ownerOf(name){const [kind,id]=name.replaceAll('\\','/').split('/');return kind==='dispatches'?id.replace(/-(meaning|generate)$/u,''):kind==='observations'?id:kind==='rows'?id.replace(/\.json$/u,''):null;}
 function raw(name,b,owner=ownerOf(name)){const file=inside(directory,path.join(directory,name));fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,Buffer.from(b),{flag:'wx'});const ref=descriptor(file);registered.push(freeze({expected:{...ref},observation_id:owner}));return ref;}
 function integrity(){const changed=[];for(const item of registered){let actual=null,error=null;try{actual=descriptor(item.expected.record_ref);}catch(e){error=errorRecord(e);}if(error||actual.sha256!==item.expected.sha256||actual.bytes!==item.expected.bytes)changed.push({...item,actual,error});}return changed;}
 function register(ref,owner=null){verifyPin(ref);const old=registered.find(x=>x.expected.record_ref===ref.record_ref);if(old){assert.deepEqual(old.expected,ref,'External artifact pin changed');return ref;}registered.push(freeze({expected:structuredClone(ref),observation_id:owner}));return ref;}
 return {directory,raw,register,json:(name,o)=>raw(name,bytes(o)),event:(kind,o)=>raw(`events/${String(++sequence).padStart(5,'0')}-${kind}.json`,bytes(o),o?.observation_id??o?.identity?.observation_id??null),integrity,registeredCount:()=>registered.length};
}
export function pointerValue(out,pointer){if(typeof pointer!=='string'||!pointer.startsWith('/')||/~(?![01])/u.test(pointer))throw new Error('Invalid JSON pointer');let v=out;for(const p of pointer.slice(1).split('/').map(x=>x.replaceAll('~1','/').replaceAll('~0','~'))){assert.ok(v&&typeof v==='object'&&Object.hasOwn(v,p),'Missing JSON pointer '+pointer);v=v[p];}return v;}
export function sourceRefs(input,refs){assert.ok(Array.isArray(refs)&&refs.length>0,'Source references required');for(const r of refs){exact(r,['source_id','line_start','line_end']);assert.ok(Number.isSafeInteger(r.line_start)&&r.line_start>0&&Number.isSafeInteger(r.line_end)&&r.line_end>=r.line_start);const s=input.sources.find(x=>x.id===r.source_id);assert.ok(s&&s.lines.filter(x=>x.n>=r.line_start&&x.n<=r.line_end).length===r.line_end-r.line_start+1,'Unknown source range');}}
export function errorRecord(e,code='REGRESSION_HOLD'){return {code:e?.code??code,message:String(e?.message??e),...(e?.attribution_details?{details:structuredClone(e.attribution_details)}:{})};}
