import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {registerHooks} from 'node:module';
import crypto from 'node:crypto';
import {ROOT,INVARIANTS,bytes,descriptor,exact,hash,read,verifyPin} from './core.mjs';
export const TEST_CATALOGUE_FILE=path.join(ROOT,'test-catalogue.json');
const designated=()=>fs.readdirSync(path.join(ROOT,'tests')).filter(n=>n.endsWith('.test.mjs')).sort().map(n=>'tests/'+n);

/** Run in a separate no-model Node process. Captures registrations, never callbacks. */
export async function deriveTestCatalogue(){
 assert.ok(Array.isArray(globalThis.localForbiddenAttempts),'Catalogue derivation requires the no-model preload');assert.deepEqual(globalThis.localForbiddenAttempts,[]);
 const key='f01-catalogue-'+crypto.randomUUID(),files=[],seen=new Set();let current=null;
 globalThis[key]={record(name){assert.ok(current);assert.equal(typeof name,'string');assert.ok(name.trim()&&name===name.trim()&&!/[\r\n#]/u.test(name));assert.equal(seen.has(name),false,'Test names must be globally unique: '+name);seen.add(name);current.test_names.push(name);}};
 const hook=registerHooks({resolve(specifier,context,next){return specifier==='node:test'?{url:'f01-catalogue:test',shortCircuit:true}:next(specifier,context);},load(url,context,next){if(url!=='f01-catalogue:test')return next(url,context);return {format:'module',shortCircuit:true,source:`const test=(name,...ignored)=>globalThis[${JSON.stringify(key)}].record(name);for(const key of ['before','after','beforeEach','afterEach'])test[key]=()=>{};for(const key of ['skip','only','todo'])test[key]=()=>{throw new Error('Filtered test definitions cannot establish a full catalogue');};export {test};export default test;`};}});
 try{for(const relative of designated()){const file=path.join(ROOT,relative),before=descriptor(file);current={path:relative,sha256:before.sha256,bytes:before.bytes,test_names:[]};await import(pathToFileURL(file).href+'?catalogue='+crypto.randomUUID());verifyPin(before);assert.ok(current.test_names.length,'Designated file contains no registered tests');files.push(current);}assert.deepEqual(globalThis.localForbiddenAttempts,[]);}
 finally{hook.deregister();delete globalThis[key];}
 return {schema_version:'F01-REGRESSION-TEST-CATALOGUE-0.1',derivation:'actual_test_registration_without_callbacks',files,total_tests:seen.size,execution_authority:false,...INVARIANTS};
}

export function inspectTestCatalogue(sourceFiles){
 const ref=descriptor(TEST_CATALOGUE_FILE),catalogue=read(TEST_CATALOGUE_FILE);exact(catalogue,['schema_version','derivation','files','total_tests','execution_authority',...Object.keys(INVARIANTS)]);assert.equal(catalogue.schema_version,'F01-REGRESSION-TEST-CATALOGUE-0.1');assert.equal(catalogue.derivation,'actual_test_registration_without_callbacks');assert.equal(catalogue.execution_authority,false);for(const [k,v] of Object.entries(INVARIANTS))assert.equal(catalogue[k],v);
 assert.deepEqual(catalogue.files.map(f=>f.path),designated(),'Catalogue must designate exactly all current test files');const identities=[],seen=new Set();
 if(sourceFiles)assert.deepEqual(sourceFiles.find(r=>r.record_ref===ref.record_ref),ref,'Catalogue is not pinned by source closure');
 for(const file of catalogue.files){exact(file,['path','sha256','bytes','test_names']);const pin={record_ref:path.join(ROOT,file.path),sha256:file.sha256,bytes:file.bytes};verifyPin(pin);if(sourceFiles)assert.deepEqual(sourceFiles.find(r=>r.record_ref===pin.record_ref),pin);assert.ok(Array.isArray(file.test_names)&&file.test_names.length);
  for(const name of file.test_names){assert.equal(typeof name,'string');assert.ok(name.trim()===name&&name&&!/[\r\n#]/u.test(name));assert.equal(seen.has(name),false,'Duplicate catalogue test identity');seen.add(name);identities.push({file:file.path,name});}
 }
 assert.equal(catalogue.total_tests,identities.length);assert.ok(identities.length>0);return {ref,catalogue,identities};
}
export function validateFullTap(log,sourceFiles){
 const checked=inspectTestCatalogue(sourceFiles),expected=checked.identities.map(t=>t.name),counts={};
 for(const key of ['tests','pass','fail','cancelled','skipped','todo']){const found=[...log.matchAll(new RegExp('^# '+key+' (\\d+)\\s*$','gm'))];assert.equal(found.length,1,'One final TAP count required: '+key);counts[key]=Number(found[0][1]);}
 assert.equal(counts.tests,expected.length,'TAP count differs from frozen full catalogue');assert.equal(counts.pass,expected.length);for(const key of ['fail','cancelled','skipped','todo'])assert.equal(counts[key],0);
 const results=[...log.matchAll(/^(ok|not ok) (\d+) - ([^\r\n]+)\r?$/gmu)],headers=[...log.matchAll(/^# Subtest: ([^\r\n]+)\r?$/gmu)].map(m=>m[1]),names=results.map(m=>m[3]);
 assert.equal(results.length,expected.length,'Missing or extra TAP results');assert.equal(new Set(names).size,names.length,'Duplicate TAP test result');assert.deepEqual([...names].sort(),[...expected].sort(),'TAP test identities differ from full catalogue');assert.deepEqual(headers,names,'TAP registration/result identities differ');
 results.forEach((m,i)=>{assert.equal(m[1],'ok');assert.equal(Number(m[2]),i+1,'TAP result numbering differs');});const plans=[...log.matchAll(/^1\.\.(\d+)\s*$/gmu)];assert.equal(plans.length,1);assert.equal(Number(plans[0][1]),expected.length);
 const sourceHash=hash(bytes(sourceFiles)),markers={REGRESSION_SOURCE_CLOSURE_SHA256:sourceHash,REGRESSION_TEST_CATALOGUE_SHA256:checked.ref.sha256};for(const [name,value] of Object.entries(markers)){const entries=[...log.matchAll(new RegExp('^(?:# )?'+name+'=([a-f0-9]{64})\\r?$','gm'))];assert.equal(entries.length,1,'Unique current source marker required: '+name);assert.equal(entries[0][1],value,'TAP source/catalogue marker is stale');}
 assert.ok(log.includes('NO_MODEL_GUARD_VERIFIED_0_ATTEMPTS'));return {...checked,counts,source_closure_sha256:sourceHash};
}
