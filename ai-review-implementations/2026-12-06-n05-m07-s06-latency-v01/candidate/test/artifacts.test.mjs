import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,writeFileSync,readFileSync,mkdirSync} from 'node:fs';
import {join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {ArtifactStore,readArtifact,sha256,jsonBytes,aggregate} from '../src/artifacts.mjs';
const base=fileURLToPath(new URL('../../records/artifact-cases/',import.meta.url));mkdirSync(base,{recursive:true});
const temporary=()=>mkdtempSync(join(base,'case-'));
test('exclusive artifacts retain original bytes across repeated labels',()=>{
 const root=temporary(),store=new ArtifactStore(root);
 const a=store.append('sample',{v:'원문'}),b=store.append('sample',{v:'새 기록'});
 assert.notEqual(a.record_ref,b.record_ref);
 assert.deepEqual(readArtifact(a,{roots:[root]}),jsonBytes({v:'원문'}));
 assert.equal(a.bytes,readFileSync(a.record_ref).length);
 assert.equal(a.sha256,sha256(readFileSync(a.record_ref)));
});
test('readable wrong hash is failed; missing required file is unavailable',()=>{
 const root=temporary(),store=new ArtifactStore(root),a=store.append('raw',{v:1});
 assert.throws(()=>readArtifact({...a,sha256:'0'.repeat(64)},{roots:[root]}),e=>e.status==='failed');
 assert.throws(()=>readArtifact({...a,record_ref:join(root,'missing.json')},{roots:[root]}),e=>e.status==='unavailable');
});
test('path outside declared roots fails even if it exists',()=>{
 const root=temporary(),other=temporary(),store=new ArtifactStore(other),a=store.append('sample',{secret:'fixture'});
 assert.throws(()=>readArtifact(a,{roots:[root]}),e=>e.status==='failed');
});
test('byte count mismatch fails and no source is rewritten',()=>{
 const root=temporary(),store=new ArtifactStore(root),a=store.append('sample',{value:'보존'});
 const before=readFileSync(a.record_ref);
 assert.throws(()=>readArtifact({...a,bytes:a.bytes+1},{roots:[root]}),e=>e.status==='failed');
 assert.deepEqual(readFileSync(a.record_ref),before);
});
test('required unavailable and failed dominate passed; empty is not passed',()=>{
 const r=(status,required=true)=>({status,required});
 assert.equal(aggregate([r('passed'),r('unavailable')]),'unavailable');
 assert.equal(aggregate([r('unavailable'),r('failed')]),'failed');
 assert.equal(aggregate([r('passed'),r('not_run',false)]),'passed');
 assert.equal(aggregate([r('passed'),r('not_run')]),'unavailable');
 assert.equal(aggregate([]),'unavailable');
});
test('artifact label cannot write a parent or overwrite an existing artifact',()=>{
 const root=temporary(),store=new ArtifactStore(root);
 assert.throws(()=>store.append('../escape',{v:1}));
 const a=store.append('fixed',{v:1});new ArtifactStore(root).append('fixed',{v:2});
 assert.deepEqual(readArtifact(a,{roots:[root]}),jsonBytes({v:1}));
});

