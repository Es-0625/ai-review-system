import fs from 'node:fs';
import {validateOutput,validateClassification} from './format-checks.mjs';
import {validateQuality} from './quality-checks.mjs';
import {validateTimeCalculation} from './protocol-checks.mjs';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8').replace(/^\uFEFF/,''));
const results=[];
for(const c of ['a','b']){
 const config=read(`./case-${c}/run-config.json`),packet=config.packet;
 for(const name of fs.readdirSync(new URL(`./case-${c}/outputs/`,import.meta.url)).filter(n=>n.endsWith('.json'))){
  try{
   const r=read(`./case-${c}/outputs/${name}`),phase=name==='01-plan.json'?'plan':name==='03-synthesize.json'?'synthesize':'review';
   const errors=[...validateOutput(r,phase).errors,...validateQuality(r,packet).errors];
   for(const [k,v] of Object.entries({schema_version:'0.6',prompt_revision:'0.9',phase,case_id:packet.case_id,context_version:packet.context_version}))if(r[k]!==v)errors.push('identity '+k);
   if(phase==='review'){
    const role=config.roles.find(x=>name===`02-${x.criterion_id}.json`);
    if(!role||r.criterion_id!==role.criterion_id||r.role_id!==role.role_id)errors.push('expected file role mismatch');
   }
   if(phase==='plan')errors.push(...validateClassification(r,packet).errors);
   if(phase==='synthesize'||['C2','C6'].includes(r.criterion_id)||'time_calculation' in r)errors.push(...validateTimeCalculation(r.time_calculation,packet).errors);
   results.push({case:c,file:name,phase,pass:!errors.length,errors,decision:r.decision??r.criterion_status??r.classification?.target_types,quality_entries:r.quality_calculations?.length??0});
  }catch(e){results.push({case:c,file:name,pass:false,errors:[e.message]});}
 }
}
const result={output_count:results.length,individual_pass_count:results.filter(x=>x.pass).length,results,note:'Individual format/numeric/identity checks only; full handoff/reference checks run separately.'};
fs.writeFileSync(new URL('./progress-validation.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result));
