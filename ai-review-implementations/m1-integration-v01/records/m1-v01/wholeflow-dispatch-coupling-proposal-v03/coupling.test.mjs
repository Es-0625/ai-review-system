import test from 'node:test';
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {setup} from './fixtures.mjs';
import {createWholeflowTransportFactory} from '../wholeflow-dispatch-connection-proposal-v01/factory.mjs';
import {auditConversation} from '../wholeflow-conversation-audit-proposal-v03/audit.mjs';
import {readArtifact,sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';

// Same three coupling cases as v01, now using the POLv03-bound v05 conversations.
// This local runner replays/authors synthetic bytes; it never calls a model.
function connect(arm,{stopAfterRole=null}={}) {
 const seen=[],f=setup(arm,{observe:(role,input)=>seen.push({role,input})}),original=f.options.transportFactory;
 const current={status:'passed',authorized:true,action:'none',source_bindings:'passed',local_proof:'passed',environment:'passed'};
 const factory=createWholeflowTransportFactory({
  directory:join(f.dir,'all-role-transports'),workingDirectory:f.dir,roots:[f.dir],executionMode:'simulation',
  readCurrent:async()=>structuredClone(current),readCurrentSync:()=>structuredClone(current),
  localRunnerFactory:async context=>{
   const transport=await original({...context,directory:join(f.dir,'unused-original-directory')});
   return async args=>{
    const split=args.inputBytes.indexOf(Buffer.from('\n\n'));
    assert.ok(split>0);
    const inputBytes=args.inputBytes.subarray(split+2);
    assert.equal(sha256(inputBytes),args.model_input_sha256);
    const response=await transport.invoke({inputBytes,input_sha256:args.model_input_sha256,onEvent:args.onEvent,signal:args.signal});
    if(context.role===stopAfterRole)current.action='pause';
    const wire=JSON.parse(readArtifact(response.transport_record,{roots:[f.dir]}));
    return {outputBytes:response.outputBytes,transport:{...wire,record_ref:response.transport_record.record_ref},usage:response.usage};
   };
  },
 });
 f.options.transportFactory=factory.factory;
 return {...f,factory,seen};
}

test('candidate conversation uses bound dispatch factory for all seven roles and retains exact receipts',async()=>{
 const f=connect('candidate'),run=await f.run();
 assert.equal(run.result.status,'completed',JSON.stringify(run.result));
 const audit=auditConversation({conversationRef:run.artifact,roots:[f.dir],directory:join(f.dir,'audit')}).result;
 assert.equal(audit.status,'passed',JSON.stringify(audit.rows));
 assert.equal(audit.actual_model_calls,0);
 assert.equal(audit.simulated_model_calls,7);
 const expected=['f01_generation','f01_meaning','answer_routing','f01_generation','f01_meaning','n05_generation','n05_meaning'];
 const rows=f.factory.records();
 assert.deepEqual(rows.map(row=>row.role),expected);
 assert.deepEqual(f.calls,expected);
 assert.ok(rows.every(row=>row.invoked&&row.status==='completed'&&row.actual_model_calls===0&&row.simulated_model_calls===1));
 assert.ok(f.seen.filter(value=>value.role==='f01_meaning').every(value=>value.input.current_checkpoint.mandatory_semantics.length===0));
 const meaning=f.seen.find(value=>value.role==='n05_meaning').input;
 assert.equal(meaning.development_expectation,undefined);
 assert.equal(meaning.oracle,undefined);
 assert.equal(meaning.expectation_is_user_confirmation,undefined);
 f.factory.finish();
});

test('baseline conversation uses the same dispatch factory and its own five-role history',async()=>{
 const f=connect('baseline'),run=await f.run();
 assert.equal(run.result.status,'completed',JSON.stringify(run.result));
 const audit=auditConversation({conversationRef:run.artifact,roots:[f.dir],directory:join(f.dir,'audit')}).result;
 assert.equal(audit.status,'passed',JSON.stringify(audit.rows));
 assert.equal(audit.simulated_model_calls,5);
 assert.equal(audit.actual_model_calls,0);
 const expected=['baseline_generation','baseline_meaning','answer_routing','baseline_generation','baseline_meaning'];
 const rows=f.factory.records();
 assert.deepEqual(rows.map(row=>row.role),expected);
 assert.deepEqual(f.calls,expected);
 assert.ok(rows.every(row=>row.invoked&&row.status==='completed'&&row.actual_model_calls===0&&row.simulated_model_calls===1));
 const meanings=f.seen.filter(value=>value.role==='baseline_meaning').map(value=>value.input);
 assert.ok(meanings.every(value=>value.development_expectations===undefined&&value.expectations_are_user_confirmation===undefined&&value.baseline_input.accepted_request===undefined));
 f.factory.finish();
});

test('outer control pause after meaning bytes blocks adoption and every later role',async()=>{
 const f=connect('candidate',{stopAfterRole:'f01_meaning'}),run=await f.run();
 assert.equal(run.result.status,'on_hold',JSON.stringify(run.result));
 assert.equal(run.result.final_review,null);
 assert.equal(run.result.turns.length,1);
 assert.equal(run.result.routes.length,0);
 assert.deepEqual(run.result.supplied_answer_ids,[]);
 const outcome=JSON.parse(readArtifact(run.result.turns[0].outcome_ref,{roots:[f.dir]}));
 assert.notEqual(outcome.kind,'model_output');
 assert.notEqual(outcome.report?.adoption?.accepted,true);
 const rows=f.factory.records();
 assert.deepEqual(rows.map(row=>row.role),['f01_generation','f01_meaning']);
 assert.deepEqual(f.calls,['f01_generation','f01_meaning']);
 assert.equal(rows[1].status,'failed');
 assert.equal(rows[1].simulated_model_calls,1);
 assert.equal(rows[1].actual_model_calls,0);
 assert.ok(rows[1].transport_record);
 const receipt=JSON.parse(readArtifact(rows[1].transport_record,{roots:[f.dir]}));
 assert.equal(receipt.output_present,true);
 assert.equal(receipt.error.code,'CURRENT_CONTROL_BLOCKED');
 assert.equal(run.result.user_final,'not_run');
 f.factory.finish();
});
