import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import assert from 'node:assert/strict';
const root=path.resolve(import.meta.dirname,'../../../../..');
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const profileBytes=fs.readFileSync(new URL('./profile.json',import.meta.url));
export const PROFILE=Object.freeze(JSON.parse(profileBytes));
const manifestBytes=fs.readFileSync(new URL('./source-lock.json',import.meta.url));
const manifest=JSON.parse(manifestBytes);
export function verifyWiringSources(){
 assert.equal(digest(fs.readFileSync(new URL('./source-lock.json',import.meta.url))),digest(manifestBytes),'Wiring source manifest changed');
 assert.equal(manifest.schema_version,'F01-N05-WIRING-SOURCES-0.1');
 assert.ok(Array.isArray(manifest.files)&&manifest.files.length>0);
 for(const d of manifest.files){
  assert.ok(typeof d.path==='string'&&!path.isAbsolute(d.path)&&!d.path.split(/[\\/]/).includes('..'));
  const p=path.resolve(root,d.path),real=fs.realpathSync(p),relative=path.relative(root,real);
  assert.ok(relative&&!relative.startsWith('..')&&!path.isAbsolute(relative),'Source outside workspace');
  const b=fs.readFileSync(p);assert.equal(b.length,d.bytes,'Source size: '+d.path);assert.equal(digest(b),d.sha256,'Source hash: '+d.path);
 }
 return {status:'passed',files:manifest.files.length,manifest_sha256:digest(manifestBytes),live_execution_authority:false};
}
