import fs from 'node:fs';
import {readFile} from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
const root=path.resolve(import.meta.dirname,'..'),phase=process.argv[2];
if(!['before','after'].includes(phase))throw new Error('before/after required');
const prep=JSON.parse(fs.readFileSync(path.join(root,'records/preparation.json')));
const hash=b=>crypto.createHash('sha256').update(b).digest('hex'),errors=[],entries=[],sources=[];
for(const [source,finalName] of [[prep.source,'records/final-audit.json'],[prep.design,'records/final-check.json']]){
 const bytes=fs.readFileSync(path.join(source,'bundle-manifest.json')),manifest=JSON.parse(bytes),finalBytes=fs.readFileSync(path.join(source,finalName)),final=JSON.parse(finalBytes);
 if(hash(bytes)!==final.bundle_sha256)errors.push(source+' manifest binding');
 const manifestRef=prep.source_manifests.find(x=>x.record_ref===path.join(source,'bundle-manifest.json'));
 if(!manifestRef||manifestRef.sha256!==hash(bytes))errors.push(source+' preparation binding');
 for(const f of manifest.files)entries.push({...f,absolute:path.join(source,f.path)});
 entries.push({path:'bundle-manifest.json',absolute:path.join(source,'bundle-manifest.json'),bytes:bytes.length,sha256:hash(bytes)});
 entries.push({path:finalName,absolute:path.join(source,finalName),bytes:finalBytes.length,sha256:hash(finalBytes)});
 sources.push({root:source,manifest_sha256:hash(bytes),final_sha256:hash(finalBytes),files:manifest.files.length+2});
}
if(phase==='after'){const before=JSON.parse(fs.readFileSync(path.join(root,'records/preservation-before.json')));if(JSON.stringify(before.sources)!==JSON.stringify(sources))errors.push('source final records changed');}
let next=0;await Promise.all(Array.from({length:12},async()=>{for(;;){const i=next++;if(i>=entries.length)return;const f=entries[i];try{const b=await readFile(f.absolute);if(b.length!==f.bytes||hash(b)!==f.sha256)errors.push(f.absolute);}catch(e){errors.push(f.absolute+': '+e.code);}}}));
const result={phase,checked_at:new Date().toISOString(),status:errors.length?'failed':'passed',files_checked:entries.length,sources,errors};
fs.writeFileSync(path.join(root,'records',errors.length?'preservation-failed-'+Date.now()+'.json':'preservation-'+phase+'.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(result));if(errors.length)process.exitCode=1;
