import fs from 'node:fs';
import path from 'node:path';
import {sha256,jsonBytes} from '../candidate/src/artifacts.mjs';
const root=path.resolve(import.meta.dirname,'..'),prep=JSON.parse(fs.readFileSync(path.join(root,'records/preparation.json'))),errors=[];
for(const r of prep.source_refs){try{const b=fs.readFileSync(r.record_ref);if(b.length!==r.bytes||sha256(b)!==r.sha256)errors.push(r.record_ref);}catch(e){errors.push(r.record_ref+': '+e.message);}}
for(const f of prep.copies){try{const b=fs.readFileSync(path.join(root,f.path));if(b.length!==f.source.bytes||sha256(b)!==f.source.sha256)errors.push('copy:'+f.path);}catch(e){errors.push('copy:'+f.path+': '+e.message);}}
const result={status:errors.length?'failed':'passed',phase:'after',checked_at:new Date().toISOString(),files_checked:prep.source_refs.length,copies_checked:prep.copies.length,refs:prep.source_refs,errors,scope:'Copied controller/helper/seals and upstream referenced source files; not every historical file'};
fs.writeFileSync(path.join(root,'records',errors.length?'preservation-failed-'+Date.now()+'.json':'preservation-after.json'),jsonBytes(result),{flag:'wx'});console.log(JSON.stringify({status:result.status,original_refs:result.files_checked,copies:result.copies_checked,errors}));if(errors.length)process.exitCode=1;
