import test from 'node:test';
import assert from 'node:assert/strict';

test('candidate provider exports the shared policy version',async()=>{
 const m=await import('../../wholeflow-n05-meaning-proposal-v01/provider.mjs');
 assert.equal(m.policyVersion,'D07-MEANING-POLICY-0.1');
});
test('baseline reader and provider are coupled to the same policy',async()=>{
 const m=await import('../../wholeflow-baseline-meaning-proposal-v04/provider.mjs');
 assert.equal(m.policyVersion,'D07-MEANING-POLICY-0.1');
 assert.equal(typeof m.readBaselineMeaning,'function');
});
test('checker-side coverage cannot turn an empty judge expectation list into semantic approval',async()=>{
 const {compareCheckpointExpectations}=await import('../../wholeflow-report-proposal-v04/expectations.mjs');
 const r=compareCheckpointExpectations({arm:'candidate',caseData:{mandatory_semantics:[{item_id:'X',description:'Preserve the actual intent.'}]},
  checkpointIds:['initial'],input:{sources:[]},output:{},aiRows:[],caseRef:{record_ref:'authored-case',sha256:'x',bytes:1},
  schedule:null,scheduleRef:null,inputRef:null,outputRef:null,meaningRef:null});
 assert.equal(r.status,'pending_source_comparison');assert.equal(r.rows[0].status,'pending_source_comparison');
 assert.equal(r.user_final,'not_run');assert.equal(r.approval_expanded,false);
});

const ref={record_ref:'local-fixture',sha256:'a'.repeat(64),bytes:1};
const fixture=()=>({arm:'candidate',caseData:{mandatory_semantics:[{item_id:'ITEM',description:'Actual source conditions remain meaningful.',source_refs:[{source_id:'S',line_start:1,line_end:1}]}],baseline_expectations:['Actual source conditions remain meaningful.'],provenance:{original_checkpoints:[{checkpoint_id:'initial',decision:'ready_for_review',C03:'met',new_questions:0}]}},
 checkpointIds:['initial'],input:{sources:[{id:'S',lines:[{n:1,text:'A clear supplied request.'}]}]},output:{decision:{status:'ready_for_review'},completion:[{id:'F01-C03',result:'met'}],questions:[]},aiRows:[],caseRef:ref,schedule:null,scheduleRef:null,inputRef:ref,outputRef:ref,meaningRef:ref});
test('explicit field mismatch is exposed while natural-language coverage remains pending',async()=>{
 const {compareCheckpointExpectations}=await import('../../wholeflow-report-proposal-v04/expectations.mjs');const f=fixture();f.output.decision.status='on_hold';const result=compareCheckpointExpectations(f);
 assert.equal(result.status,'explicit_field_mismatch_pending_source_comparison');assert.ok(result.explicit_field_comparisons.some(v=>v.key==='decision'&&v.status==='failed'));
 assert.equal(result.rows[0].status,'pending_source_comparison');assert.equal(result.rows[0].expected_source_binding,'present_in_actual_input');assert.equal(result.semantic_accuracy_verified,false);
});
test('baseline checkpoint comparison uses its own state without imposing F01 completion fields',async()=>{
 const {compareCheckpointExpectations}=await import('../../wholeflow-report-proposal-v04/expectations.mjs');const f=fixture();f.arm='baseline';f.output={status:'review',questions:[]};const result=compareCheckpointExpectations(f);
 assert.ok(result.explicit_field_comparisons.every(v=>v.status==='passed'));assert.ok(!result.explicit_field_comparisons.some(v=>v.key==='C03'));
 assert.equal(result.rows[0].model_received_this_expectation,false);assert.equal(result.status,'pending_source_comparison');
});
test('an absent frozen arrived checkpoint is rejected rather than assigned future criteria',async()=>{
 const {compareCheckpointExpectations}=await import('../../wholeflow-report-proposal-v04/expectations.mjs');const f=fixture();f.schedule={checkpoints:[{id:'after-FUTURE',mandatory_semantics:[],baseline_expectations:[],n05_expectations:{}}]};f.scheduleRef=ref;
 assert.throws(()=>compareCheckpointExpectations(f),/Missing frozen arrived checkpoint/);
});
test('an expected source absent from the actual input is explicitly unavailable',async()=>{
 const {compareCheckpointExpectations}=await import('../../wholeflow-report-proposal-v04/expectations.mjs');const f=fixture();f.input.sources=[];const result=compareCheckpointExpectations(f);
 assert.equal(result.rows[0].expected_source_binding,'unavailable_in_actual_input');assert.equal(result.rows[0].ai_evidence_is_item_coverage,false);assert.equal(result.status,'pending_source_comparison');
});
