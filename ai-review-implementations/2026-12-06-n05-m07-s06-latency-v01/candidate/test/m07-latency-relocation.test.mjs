import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve,dirname} from 'node:path';
import {pathToFileURL} from 'node:url';
import {loadSubject,readJSON,ROOT} from '../v06/contracts.mjs';
import {inspectExpected} from '../v06/expected.mjs';
const ids=['D11-R1-B','D11-R1-C','D11-R2-B','D11-R2-C','D11-R3-B','D11-R3-C'];
async function api(){const file=join(ROOT,'candidate/v06/audit-relocation.mjs');assert.ok(fs.existsSync(file),'Missing v06 exact private relocation reader');return import(pathToFileURL(file));}
test('latency copied v06 preserves six exact derivations and all 204 decisions',async()=>{
 let total=0;
 for(const id of ids){const s=loadSubject(id),r=inspectExpected(s);assert.ok(r.audit,'Exact copied audit must be available for '+id+': '+r.errors.join('; '));assert.equal(r.comparison_ready,true);total+=r.expected.decisions.length;}
 assert.equal(total,204);const p=(await api()).auditRelocationProvenance();assert.equal(p.entries.length,6);for(const e of p.entries){assert.deepEqual(readJSON(loadSubject(e.source_id).expectedRef).derivation_ref,e.original);assert.equal(e.original.sha256,e.resolved.sha256);}
});
test('latency v06 exact descriptor rejects extra fields wrong bytes and unknown external paths',async()=>{
 const m=await api(),e=m.auditRelocationProvenance().entries[0];
 for(const ref of [{...e.original,extra:1},{...e.original,sha256:'0'.repeat(64)},{...e.original,bytes:1},{...e.original,record_ref:e.original.record_ref+'.other'}])assert.throws(()=>m.readPrivateArtifact(ref));
});
test('latency v06 local missing and changed bytes never fall back to original audit',async()=>{
 const m=await api(),entry=m.auditRelocationProvenance().entries[0];
 const base=join(ROOT,'records/latency-v01/tests');fs.mkdirSync(base,{recursive:true});const isolated=fs.mkdtempSync(join(base,'relocation-'));
 fs.mkdirSync(join(isolated,'candidate/v06'),{recursive:true});fs.copyFileSync(join(ROOT,'candidate/v06/audit-relocation.json'),join(isolated,'candidate/v06/audit-relocation.json'));
 let src=fs.readFileSync(join(ROOT,'candidate/v06/audit-relocation.mjs'),'utf8').replace("resolve(import.meta.dirname,'../..')",JSON.stringify(isolated));
 src=src.replace(/from '([^']+)'/g,(all,s)=>s.startsWith('.')?`from '${pathToFileURL(resolve(ROOT,'candidate/v06',s)).href}'`:all);
 const isolatedApi=await import('data:text/javascript;base64,'+Buffer.from(src).toString('base64'));
 assert.throws(()=>isolatedApi.readPrivateArtifact(entry.original),e=>e.status==='unavailable');
 const local=join(isolated,'plan-v06/private/audit',entry.source_id+'.json');fs.mkdirSync(dirname(local),{recursive:true});fs.writeFileSync(local,'changed local bytes');
 assert.throws(()=>isolatedApi.readPrivateArtifact(entry.original),e=>e.status==='failed');
 fs.copyFileSync(entry.resolved.record_ref,local);assert.equal(isolatedApi.readPrivateArtifact(entry.original).length,entry.original.bytes);
});
