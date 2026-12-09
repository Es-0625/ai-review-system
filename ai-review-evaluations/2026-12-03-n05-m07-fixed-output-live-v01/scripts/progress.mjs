import fs from 'node:fs';
import path from 'node:path';
import {readArtifact} from '../candidate/src/artifacts.mjs';
const root=path.resolve(import.meta.dirname,'..'),base=path.join(root,'execution/slots'),rows=[],active=[];
if(fs.existsSync(base))for(const id of fs.readdirSync(base)){
 const directory=path.join(base,id),finish=path.join(directory,'finished.json');
 if(fs.existsSync(finish)){const value=JSON.parse(fs.readFileSync(finish));rows.push({...JSON.parse(readArtifact(value.result,{roots:[root]})),finished_mtime:fs.statSync(finish).mtimeMs});}
 else if(fs.existsSync(path.join(directory,'started.json')))active.push(id);
}
rows.sort((a,b)=>a.finished_mtime-b.finished_mtime);
const tally=key=>rows.reduce((a,r)=>{const k=r[key]??'unknown';a[k]=(a[k]??0)+1;return a;},{});
const m07=r=>r.verdicts?.find(v=>v.check_id==='N05-M07')?.status??null;
console.log(JSON.stringify({planned:36,finished:rows.length,valid:rows.filter(r=>r.status==='completed'&&r.validity==='passed').length,statuses:tally('status'),validities:tally('validity'),active,last:rows.slice(-3).map(r=>({slot:r.slot_id,status:r.status,validity:r.validity,m07:m07(r),error:r.error??null})),exit:fs.existsSync(path.join(root,'records/live-exit.json'))?JSON.parse(fs.readFileSync(path.join(root,'records/live-exit.json'))).exit_code:null}));
