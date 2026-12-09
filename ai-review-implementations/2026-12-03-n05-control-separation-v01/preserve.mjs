import {readFileSync,writeFileSync} from 'node:fs';
import {readFile} from 'node:fs/promises';
import {resolve,join,relative} from 'node:path';
import {createHash} from 'node:crypto';
const root=resolve(import.meta.dirname),phase=process.argv[2];
if(!['before','after','final'].includes(phase))throw new Error('Expected before, after or final');
const prep=JSON.parse(readFileSync(join(root,'records/preparation.json'))),errors=[],observations=[];
const sha=b=>createHash('sha256').update(b).digest('hex');
for(const s of prep.sources){
 const b=readFileSync(join(s.directory,'bundle-manifest.json')),manifest=JSON.parse(b),files=manifest.files;let next=0,checked=0;
 if(sha(b)!==s.manifest_sha256)errors.push('Manifest changed: '+s.directory);
 if(sha(readFileSync(join(s.directory,s.final_record)))!==s.final_record_sha256)errors.push('Final record changed: '+s.directory);
 await Promise.all(Array.from({length:16},async()=>{for(;;){const i=next++;if(i>=files.length)return;const f=files[i],p=resolve(s.directory,f.path),rel=relative(s.directory,p);if(rel.startsWith('..')||resolve(p)===resolve(s.directory))throw new Error('Unsafe manifest path');
  try{const raw=await readFile(p);if(raw.length!==f.bytes||sha(raw)!==f.sha256)errors.push('Changed: '+p);}catch(e){errors.push('Read failed: '+p+' '+e.code);}
  checked++;if(checked%25000===0)console.log(JSON.stringify({phase,source:s.directory,checked,total:files.length}));
 }}));observations.push({source:s.directory,files_checked:checked,manifest_sha256:sha(b)});
}
const result={phase,checked_at:new Date().toISOString(),status:errors.length?'failed':'passed',sources:observations,files_checked:observations.reduce((n,s)=>n+s.files_checked,0),errors};
writeFileSync(join(root,'records/preservation-'+phase+'.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(result));if(errors.length)process.exitCode=1;
