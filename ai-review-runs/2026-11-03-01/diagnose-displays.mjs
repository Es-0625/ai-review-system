// Post-hoc diagnosis of observed model output; never modifies frozen rules or raw answers.
import fs from 'node:fs';
import {validateQuality} from './quality-checks.mjs';
const read=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),'utf8').replace(/^\uFEFF/,''));
const protocol=read('./protocol-v06.json'),tol=protocol.quality_metric.numeric_absolute_tolerance;
const reports=[];
for(const c of ['a','b']){
 const packet=read(`./case-${c}/case-packet.json`);
 for(const name of fs.readdirSync(new URL(`./case-${c}/outputs/`,import.meta.url)).filter(x=>x.endsWith('.json')&&x!=='01-plan.json')){
  const r=read(`./case-${c}/outputs/${name}`),q=validateQuality(r,packet),actual=Array.isArray(r.quality_calculations)?r.quality_calculations:[];
  const entries=q.expected.calculations.map((expected,i)=>{
   const a=actual[i];
   const numbers=!!a&&a.status===expected.status&&a.numerator===expected.numerator&&a.denominator===expected.denominator&&(expected.rate===null?a.rate===null:typeof a.rate==='number'&&Number.isFinite(a.rate)&&Math.abs(a.rate-expected.rate)<=tol);
   const metadata=!!a&&['metric_id','source_ref','arm','population_ref','method','numerator_unit','denominator_unit','rate_unit','reason_code'].every(k=>a[k]===expected[k]);
   return {source_ref:expected.source_ref,arm:expected.arm,numeric_fields_pass:numbers,identity_units_methods_pass:metadata,display_pass:a?.display===expected.display,trailing_period_only:a?.display===expected.display+'.',actual_display:a?.display??null,expected_display:expected.display};
  });
  reports.push({case:c,file:name,frozen_quality_pass:q.pass,errors:q.errors,expected_entries:entries.length,actual_entries:actual.length,entries});
 }
}
const entries=reports.flatMap(r=>r.entries);
const result={audit_kind:'post_hoc_component_diagnosis_not_revised_validator',report_count:reports.length,entry_count:entries.length,numeric_fields_pass_count:entries.filter(x=>x.numeric_fields_pass).length,identity_units_methods_pass_count:entries.filter(x=>x.identity_units_methods_pass).length,display_pass_count:entries.filter(x=>x.display_pass).length,trailing_period_only_mismatches:entries.filter(x=>x.trailing_period_only&&!x.display_pass).length,frozen_quality_reports_pass:reports.filter(x=>x.frozen_quality_pass).length,contract_display_rule:protocol.quality_metric.display_rule,reports,note:'A sentence-ending period in prose display_rule may be read as literal output punctuation. This is a plausible prompt ambiguity, not proof of the model internal cause. Frozen validator and raw outputs remain unchanged; component diagnosis does not convert a failure into a pass.'};
fs.writeFileSync(new URL('./display-diagnosis.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(Object.fromEntries(Object.entries(result).filter(([k])=>!['reports','note'].includes(k)))));
