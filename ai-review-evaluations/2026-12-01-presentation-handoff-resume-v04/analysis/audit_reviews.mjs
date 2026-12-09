import {readFile,readdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {validateReview} from '../controller/review.mjs';
const root=fileURLToPath(new URL('..',import.meta.url));
const dir=path.join(root,'execution','decisions');
const rows=[];
const hash=b=>createHash('sha256').update(b).digest('hex');
for(const name of (await readdir(dir)).filter(n=>n.endsWith('.request.json')).sort()){
 const req=JSON.parse(await readFile(path.join(dir,name)));
 const row={request:name,phase:req.phase,slot:req.slot_id,event:req.event_number,raw_binding:false,response_schema:false};
 try{
  const raw=path.join(root,'execution','slots',req.slot_id,`transport-${req.turn_id}`);
  const ib=await readFile(path.join(raw,'input.raw.json')),ob=await readFile(path.join(raw,'output.raw.json'));
  assert.equal(hash(ib),req.input_sha256);assert.equal(hash(ob),req.output_sha256);
  assert.deepEqual(JSON.parse(ib),req.input);assert.deepEqual(JSON.parse(ob),req.output);row.raw_binding=true;
  const response=JSON.parse(await readFile(path.join(dir,name.replace('.request.json','.response.json'))));
  const checked=validateReview(req,response);row.response_schema=true;row.ai_result=checked.ai_result;
 }catch(error){row.error=error.message;}
 rows.push(row);
}
const result={date:'2026-12-01',requests:rows.length,raw_bindings:rows.filter(r=>r.raw_binding).length,valid_response_schemas:rows.filter(r=>r.response_schema).length,passed:rows.every(r=>r.raw_binding&&r.response_schema),rows,meaning_rejudged_by_script:false,user_final_status:'not_run'};
await writeFile(path.join(root,'records','final-review-binding-audit.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({...result,rows:rows.filter(r=>r.error)}));
