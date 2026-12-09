/** Records judgments supplied by the current-session AI. This script does not infer semantic labels. */
import assert from 'node:assert/strict';
import {readFile,writeFile} from 'node:fs/promises';
import path from 'node:path';
import {validateReview} from '../controller/review.mjs';
import {writeDecisionResponse} from '../controller/legacy-session.mjs';
const [requestPath,draftPath]=process.argv.slice(2);assert.ok(requestPath&&draftPath,'request and AI-authored draft paths required');
const request=JSON.parse(await readFile(requestPath)),draft=JSON.parse(await readFile(draftPath));
let rows=draft.ai_rows;
if(draft.reuse_semantic_response){
 const old=JSON.parse(await readFile(draft.reuse_semantic_response));
 assert.equal(request.phase,'routing');assert.equal(old.input_sha256,request.input_sha256);assert.equal(old.output_sha256,request.output_sha256);
 rows=old.ai_rows.map(r=>({...r,expected_item_ids:[]}));
 for(const row of draft.row_overrides??[]){const index=rows.findIndex(r=>r.criterion_id===row.criterion_id);assert.ok(index>=0);rows[index]=row;}
}
const response={slot_id:request.slot_id,turn_id:request.turn_id,event_number:request.event_number,input_sha256:request.input_sha256,output_sha256:request.output_sha256,ai_rows:rows,...(draft.routing?{routing:draft.routing}:{}),...(draft.ordinal_binding?{ordinal_binding:draft.ordinal_binding}:{})};
const checked=validateReview(request,response);
await writeDecisionResponse(request.response_path,response);
await writeFile(draftPath+'.publication.json',JSON.stringify({request_ref:path.resolve(requestPath),response_ref:request.response_path,draft_ref:path.resolve(draftPath),ai_result:checked.ai_result,user_final_status:'not_run',semantic_judgments_generated_by_script:false},null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({slot:request.slot_id,event:request.event_number,phase:request.phase,ai_result:checked.ai_result,published:true}));
