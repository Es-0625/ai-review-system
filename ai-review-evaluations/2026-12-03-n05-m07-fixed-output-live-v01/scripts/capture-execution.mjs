import fs from 'node:fs';
import path from 'node:path';
import {sha256,jsonBytes} from '../candidate/src/artifacts.mjs';
const root=path.resolve(import.meta.dirname,'..'),files=[];
if(!fs.existsSync(path.join(root,'records/live-exit.json')))throw new Error('Execution has no terminal wrapper record; do not seal an active run');
function visit(dir){if(!fs.existsSync(dir))return;for(const e of fs.readdirSync(dir,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){const p=path.join(dir,e.name);if(e.isSymbolicLink())throw new Error('Unexpected symlink');if(e.isDirectory())visit(p);else if(e.isFile()){const b=fs.readFileSync(p);files.push({path:path.relative(root,p).replaceAll('\\','/'),bytes:b.length,sha256:sha256(b)});}}}
visit(path.join(root,'execution'));
for(const name of fs.readdirSync(path.join(root,'records')).filter(n=>/^(?:live-|\d+-comparison-)/.test(n))){const p=path.join(root,'records',name);if(fs.statSync(p).isFile()){const b=fs.readFileSync(p);files.push({path:'records/'+name,bytes:b.length,sha256:sha256(b)});}}
const record={schema_version:'N05-LIVE-RAW-MANIFEST-0.1',captured_at:new Date().toISOString(),scope:'Completed wrapper and unmodified execution artifacts before post-run analysis',files};
fs.writeFileSync(path.join(root,'analysis/raw-execution-manifest.json'),jsonBytes(record),{flag:'wx'});console.log(JSON.stringify({raw_files:files.length}));
