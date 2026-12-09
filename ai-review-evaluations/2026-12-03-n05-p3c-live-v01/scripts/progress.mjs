import {readFileSync,readdirSync,existsSync,statSync} from 'node:fs';
import {resolve,join} from 'node:path';
const root=resolve(import.meta.dirname,'..'),directory=join(root,'execution/slots'),rows=[],active=[];
if(existsSync(directory))for(const id of readdirSync(directory)){const d=join(directory,id);if(existsSync(join(d,'finished.json'))){const f=JSON.parse(readFileSync(join(d,'finished.json')));rows.push({...JSON.parse(readFileSync(f.result.record_ref)),observed_finished_mtime:statSync(join(d,'finished.json')).mtimeMs});}else if(existsSync(join(d,'started.json'))){active.push({id,phase:existsSync(join(d,'meaning-transport'))?'meaning':existsSync(join(d,'transport'))?'generation':'preparing'});}}
rows.sort((a,b)=>a.observed_finished_mtime-b.observed_finished_mtime);
const count=k=>rows.reduce((a,x)=>{const key=x[k]??'unknown';a[key]=(a[key]??0)+1;return a;},{});
console.log(JSON.stringify({semantic_finished:rows.filter(x=>x.lane==='semantic').length,control_finished:rows.filter(x=>x.lane==='control').length,statuses:count('status'),active,last:rows.slice(-3).map(x=>({slot:x.slot_id,status:x.status,ai:x.run?.semantic_review?.ai?.status,failures:x.run?.failures?.map(f=>f.code)})),exit:existsSync(join(root,'records/live-exit.json'))?JSON.parse(readFileSync(join(root,'records/live-exit.json'))).exit_code:null}));
