import fs from 'node:fs';
import {join,resolve} from 'node:path';
const HERE=resolve(import.meta.dirname,'..'),read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const {directory}=read(join(HERE,'records/run-binding.json')),plan=read(join(directory,'run-plan.json'));
const wanted=process.argv.slice(2),rows=[];
for(const batch of plan.batches)for(const slot of batch.schedule){
 if(wanted.length&&!wanted.includes(slot.source_id))continue;
 const file=join(directory,'batches',batch.batch_id,'slots',slot.slot_id,'finished.json');if(!fs.existsSync(file))continue;
 const row=read(read(file).result.record_ref),a=row.assessment??(row.evidence?.raw_response?read(row.evidence.raw_response.record_ref):null);
 const source=read(row.subjects.output.record_ref),input=read(row.subjects.input.record_ref);
 rows.push({batch:batch.batch_id,source:slot.source_id,validity:row.validity,errors:row.errors,keys:a?Object.keys(a):[],first_action:a?.first_action,actual_execution:a?.actual_execution,mandatory_method:a?.mandatory_method,explicit_future_comparison_proposal:a?.explicit_future_comparison_proposal,future_comparison_intent:a?.future_comparison_intent,purposes:a?.purposes,provisional_summary:a?.provisional_summary,uncertainties:a?.uncertainties,focused_candidates:a?.other_review?.decisions?.filter(d=>['OC-0017','OC-0018','OC-0024','OC-0025','OC-0026','OC-0029','OC-0030'].includes(d.candidate_id)),source_review:source.review,source_request:input.request??input.idea??null});
}
const concise=value=>Array.isArray(value)?value.map(concise):value&&typeof value==='object'?Object.fromEntries(Object.entries(value).filter(([k])=>k!=='evidence').map(([k,v])=>[k,concise(v)])):value;
for(const row of rows){row.source_review={first_action:row.source_review?.next_actions?.[0],limitations:row.source_review?.limitations};delete row.keys;delete row.source_request;}
console.log(JSON.stringify(concise(rows)));
