import fs from 'node:fs';import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {validateOutput,validateClassification,validateReadiness,validateSummaryReferences} from './format-checks.mjs';
import {validateTimeCalculation} from './protocol-checks.mjs';
const root=path.dirname(fileURLToPath(import.meta.url)),read=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
const records=[];
for(let n=1;n<=3;n++)for(const c of ['a','b']){
 const base=path.join(root,'round-'+n,'case-'+c),packet=read(path.join(base,'case-packet.json'));
 for(const name of fs.readdirSync(path.join(base,'outputs')).filter(x=>x.endsWith('.json'))){
  let v;try{v=read(path.join(base,'outputs',name));}catch(e){records.push({run:n+c,name,pending_parse:true});continue;}
  const errors=validateOutput(v,v.phase).errors;
  if(v.phase==='plan')errors.push(...validateClassification(v,packet).errors);
  if(['C2','C6'].includes(v.criterion_id)||v.phase==='synthesize'||'time_calculation' in v)errors.push(...validateTimeCalculation(v.time_calculation,packet).errors);
  records.push({run:n+c,name,phase:v.phase,criterion:v.criterion_id,status:v.criterion_status??v.decision,pass:errors.length===0,errors,target_types:v.classification?.target_types});
 }
}
fs.writeFileSync(path.join(root,'progress-validation.json'),JSON.stringify({records},null,2)+'\n');
console.log(JSON.stringify({outputs:records.length,pass:records.filter(x=>x.pass).length,failures:records.filter(x=>x.pass===false),cases:Object.fromEntries([1,2,3].flatMap(n=>['a','b'].map(c=>[n+c,records.filter(r=>r.run===n+c).map(r=>[r.name,r.status??r.target_types,r.pass])])))}));

