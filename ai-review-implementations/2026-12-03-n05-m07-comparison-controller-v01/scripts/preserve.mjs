import fs from 'node:fs';
import path from 'node:path';
import {sha256,jsonBytes} from '../candidate/src/artifacts.mjs';
const root=path.resolve(import.meta.dirname,'..'),phase=process.argv[2];
if(!['before','after'].includes(phase))throw new Error('before/after required');
const prep=JSON.parse(fs.readFileSync(path.join(root,'records/preparation.json'))),index=JSON.parse(fs.readFileSync(path.join(root,'reference/d11-index.json')));
const refs=[...prep.copies.map(x=>x.source),...prep.source_seals,...index.files.map(x=>x.source)],unique=[...new Map(refs.map(x=>[x.record_ref,x])).values()],errors=[];
for(const f of unique){try{const b=fs.readFileSync(f.record_ref);if(b.length!==f.bytes||sha256(b)!==f.sha256)errors.push(f.record_ref);}catch(e){errors.push(f.record_ref+': '+e.code);}}
const result={phase,status:errors.length?'failed':'passed',checked_at:new Date().toISOString(),scope:'All directly copied source files, 18 D11 source evidence files, and the two original bundle seals; not every historical file',files_checked:unique.length,refs:unique,errors};
fs.writeFileSync(path.join(root,'records',errors.length?'preservation-failed-'+Date.now()+'.json':'preservation-'+phase+'.json'),jsonBytes(result),{flag:'wx'});console.log(JSON.stringify({phase,status:result.status,files_checked:unique.length,errors}));if(errors.length)process.exitCode=1;
