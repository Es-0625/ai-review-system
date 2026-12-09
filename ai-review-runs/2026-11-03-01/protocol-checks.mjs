import fs from 'node:fs';
export const protocol=JSON.parse(fs.readFileSync(new URL('./protocol-v06.json',import.meta.url),'utf8'));
function fields(value,definitions,prefix,errors) {
 if(!value||typeof value!=='object'||Array.isArray(value)){errors.push(prefix+': object required');return;}
 for(const [key,rule] of Object.entries(definitions)){
  const item=value[key],label=prefix+'.'+key;
  if(!(key in value)){errors.push(label+': required');continue;}
  if(typeof item!==rule.type||item===null||(rule.type==='object'&&Array.isArray(item))){
   errors.push(label+': '+rule.type+' required');continue;
  }
  if(rule.type==='number'&&!Number.isFinite(item))errors.push(label+': finite number required');
  if(rule.nonempty&&!item.trim())errors.push(label+': nonempty string required');
  if('const' in rule&&item!==rule.const)errors.push(label+': constant mismatch');
  if(rule.required_fields)fields(item,rule.required_fields,label,errors);
 }
}
export function validateAssignment(value) {
 const errors=[];fields(value,protocol.assignment.required_fields,'assignment',errors);
 return {pass:errors.length===0,errors};
}
const median=values=>{
 const sorted=[...values].sort((a,b)=>a-b),n=sorted.length,m=Math.floor(n/2);
 return n%2?sorted[m]:(sorted[m-1]+sorted[m])/2;
};
export function calculateTime(rows,expectedIds,limits) {
 const errors=[],metric=protocol.time_metric;
 if(!Array.isArray(expectedIds)||!expectedIds.length||expectedIds.some(id=>typeof id!=='string'||!id.trim())||new Set(expectedIds).size!==expectedIds.length)errors.push('invalid expected participant IDs');
 if(!Array.isArray(rows)||!rows.length)errors.push('missing time rows');
 if(!limits||!['vs_current','vs_rule'].every(k=>typeof limits[k]==='number'&&Number.isFinite(limits[k])&&limits[k]>=0))errors.push('invalid ratio limits');
 if(errors.length)return {valid:false,errors,calculation:null};
 const ids=rows.map(r=>r?.user_id);
 if(new Set(ids).size!==ids.length||ids.length!==expectedIds.length||expectedIds.some(id=>!ids.includes(id)))errors.push('participant population mismatch or duplicate');
 const totals=rows.map(row=>{
  const result={user_id:row?.user_id};
  for(const arm of metric.arms){
   const values=metric.time_components.map(k=>row?.[arm]?.[k]);
   if(values.some(v=>typeof v!=='number'||!Number.isFinite(v)||v<0))errors.push('invalid component: '+row?.user_id+'/'+arm);
   result[arm]=values.reduce((a,b)=>a+b,0);
  }
  return result;
 });
 if(errors.length)return {valid:false,errors,calculation:null};
 const medians=Object.fromEntries(metric.arms.map(arm=>[arm,median(totals.map(r=>r[arm]))]));
 if(medians.current<=0||medians.rule<=0)return {valid:false,errors:['baseline median must be positive'],calculation:null};
 const ratios={vs_current:medians.candidate/medians.current,vs_rule:medians.candidate/medians.rule};
 const noRegression=totals.every(r=>r.candidate<=r.current&&r.candidate<=r.rule);
 return {valid:true,errors:[],participant_totals:totals,calculation:{
  metric_id:metric.metric_id,aggregation:metric.aggregation,source_ref:metric.source_ref,
  sample_size:rows.length,medians_seconds:medians,ratios,
  all_participants_not_slower:noRegression,
  time_gate_pass:ratios.vs_current<=limits.vs_current&&ratios.vs_rule<=limits.vs_rule&&noRegression
 }};
}
export function validateTimeCalculation(actual,packet) {
 const errors=[],metric=protocol.time_metric,c2=packet.evidence?.find(e=>e.id==='E0')?.records?.C2;
 if(!c2?.time_metric)return {pass:false,errors:['E0.C2.time_metric missing']};
 for(const [k,value] of Object.entries(metric))if(JSON.stringify(c2.time_metric[k])!==JSON.stringify(value))errors.push('source time metric mismatch: '+k);
 if(errors.length)return {pass:false,errors};
 const source=packet.evidence?.find(e=>e.id===metric.source_ref)?.records;
 const computed=calculateTime(source?.time_components,c2.time_metric.participant_ids,{
  vs_current:c2.maximum_median_total_time_ratio_vs_current,
  vs_rule:c2.maximum_median_total_time_ratio_vs_rule
 });
 if(!computed.valid)return {pass:actual===null,errors:actual===null?[]:['invalid source requires time_calculation=null'],input_issues:computed.errors,expected:null};
 fields(actual,protocol.time_calculation.required_fields,'time_calculation',errors);
 const expected=computed.calculation,tolerance=protocol.time_calculation.numeric_absolute_tolerance;
 if(actual&&typeof actual==='object'){
  for(const key of ['metric_id','aggregation','source_ref','sample_size','all_participants_not_slower','time_gate_pass'])if(actual[key]!==expected[key])errors.push('time_calculation value mismatch: '+key);
  for(const group of ['medians_seconds','ratios'])for(const key of Object.keys(expected[group])){
   const v=actual[group]?.[key];
   if(typeof v!=='number'||!Number.isFinite(v)||Math.abs(v-expected[group][key])>tolerance)errors.push('time_calculation value mismatch: '+group+'.'+key);
  }
 }
 return {pass:errors.length===0,errors,expected,participant_totals:computed.participant_totals};
}

