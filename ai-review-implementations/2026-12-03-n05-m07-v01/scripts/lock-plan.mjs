import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const root=path.resolve(import.meta.dirname,'../plan'),files=[];
function walk(d){for(const e of fs.readdirSync(d,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){const p=path.join(d,e.name),rel=path.relative(root,p).replaceAll('\\','/');if(rel==='bundle-manifest.json')continue;if(e.isDirectory())walk(p);else if(e.isFile()){const b=fs.readFileSync(p);files.push({path:rel,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')});}}}walk(root);
const old=JSON.parse(fs.readFileSync(path.join(root,'bundle-manifest.json')));
fs.writeFileSync(path.join(root,'bundle-manifest.json'),JSON.stringify({...old,created_at:new Date().toISOString(),m07_amendment:'N05-M07-ASSESSMENT-0.1',files},null,2)+'\n');
console.log(JSON.stringify({plan_files:files.length}));
