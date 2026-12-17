import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,existsSync} from 'node:fs';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {prepared} from './fixtures.mjs';
import {inspectSlotBinding} from '../wholeflow-observation-wiring-v02/slot-binding.mjs';
import {WIRING} from '../wholeflow-observation-wiring-v02/bindings.mjs';
const target=process.env.WIRING_UNDER_TEST==='old'?'wholeflow-observation-quality-v04':'wholeflow-observation-wiring-v02';
const runtime=await import(pathToFileURL(join(import.meta.dirname,'..',target,'runner.mjs')));
test('original conversations bind actual seven roles to exact final summaries and slot receipts',async()=>{
 const p=prepared({candidateQuality:'violation',baselineQuality:'undetermined'}),r=await runtime.runPairSchedule(p.args);
 assert.equal(r.result.wiring_contract,WIRING);assert.equal(r.result.status,'valid');assert.equal(r.result.rows.length,6);
 assert.deepEqual(new Set(p.wires.map(w=>w.context.role)),new Set(['f01_generation','f01_meaning','answer_routing','n05_generation','n05_meaning','baseline_generation','baseline_meaning']));
 for(const w of p.wires){const targeted=['n05_generation','n05_meaning','baseline_generation','baseline_meaning'].includes(w.context.role);assert.equal(w.instructions.split('[EVIDENCE-DIRECTION-0.1]').length-1,targeted?1:0);}
 for(const row of r.result.rows){const v=p.read(row.validation);assert.deepEqual(v.slot,row.slot_id?{slot_id:row.slot_id,case_id:row.case_id,repeat:row.repeat,arm:row.arm}:null);assert.ok(v.prompt_summary);const b=inspectSlotBinding({slot:row,conversationRef:row.conversation,originalFactoryRef:v.transport_summary,promptSummaryRef:v.prompt_summary,roots:p.roots,executionDirectory:p.args.directory,expectedBinding:v.wiring});assert.equal(b.audit.status,'passed');assert.equal(row.observation.observation_status,'valid');assert.equal(row.observation.product_adoption,'blocked');assert.equal(row.observation.next_independent_case.allowed,true);}
 for(const item of p.inputs.filter(x=>x.role==='f01_meaning'))assert.deepEqual(item.value.current_checkpoint.mandatory_semantics,[]);
});
for(const key of ['policyRef','wiringRef'])test('mandatory '+key+' blocks before execution directory',async()=>{const p=prepared();delete p.args[key];await assert.rejects(runtime.runPairSchedule(p.args));assert.equal(p.calls.length,0);assert.equal(existsSync(p.args.directory),false);});
