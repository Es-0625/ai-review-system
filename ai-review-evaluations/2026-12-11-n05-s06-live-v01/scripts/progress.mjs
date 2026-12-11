import fs from 'node:fs';
import {resolve,join} from 'node:path';
const HERE=resolve(import.meta.dirname,'..'),read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const {directory}=read(join(HERE,'records/run-binding.json')),plan=read(join(directory,'run-plan.json'));
const rows=[];
for(const batch of plan.batches)for(const slot of batch.schedule){
 const dir=join(directory,'batches',batch.batch_id,'slots',slot.slot_id),finished=join(dir,'finished.json');
 if(fs.existsSync(finished)){const receipt=read(finished),row=read(receipt.result.record_ref);rows.push({batch:batch.batch_id,slot:slot.slot_id,source:slot.source_id,status:row.status,validity:row.validity,settled_model_calls:row.actual_model_calls??null,error:row.error??null});}
 else rows.push({batch:batch.batch_id,slot:slot.slot_id,source:slot.source_id,status:fs.existsSync(join(dir,'started.json'))?'pending':'not_started',validity:null,settled_model_calls:null});
}
console.log(JSON.stringify({planned:18,valid:rows.filter(r=>r.status==='completed'&&r.validity==='passed').length,failed:rows.filter(r=>r.validity==='failed').length,pending:rows.filter(r=>r.status==='pending').map(r=>r.source),known_settled_model_calls:rows.filter(r=>r.settled_model_calls!==null).reduce((s,r)=>s+r.settled_model_calls,0),rows:rows.filter(r=>r.status!=='not_started')}));
