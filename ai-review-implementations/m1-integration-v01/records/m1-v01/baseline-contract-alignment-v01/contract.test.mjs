import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {validateBaseline} from '../wholeflow-baseline-proposal-v02/baseline-validator.mjs';
import {SCHEMA,shapeErrors} from '../wholeflow-baseline-proposal-v02/contracts.mjs';
import {bytes,hash,syntheticFixture,syntheticBranch} from './synthetic-fixture.mjs';
import {setupSimulation} from './simulation-harness.mjs';

const here=import.meta.dirname,records=resolve(here,'..');
const attempt=process.env.BASELINE_CONTRACT_ATTEMPT;assert.ok(attempt,'Use record-command.mjs so test attempts are retained');
const version=process.env.BASELINE_CONTRACT_RUNNER??'v11';assert.ok(['v10','v11'].includes(version));
const runner=await import(`../wholeflow-baseline-workflow-proposal-${version}/turn.mjs`);
const frozen=JSON.parse(readFileSync(join(here,'frozen-inputs.json'),'utf8'));
const read=ref=>{const b=readFileSync(join(records,ref.path));assert.equal(b.length,ref.bytes,ref.path);assert.equal(hash(b),ref.sha256,ref.path);return b;};
const check=f=>validateBaseline({inputBytes:bytes(f.input),outputBytes:bytes(f.output)});
const errors=r=>r.rows.flatMap(row=>row.errors);
const singleFailure=(f,row,message)=>{const result=check(f);assert.equal(result.status,'failed');assert.deepEqual(errors(result),[message]);
 assert.equal(result.rows[row-1].status,'failed');assert.equal(result.rows.filter(r=>r.status==='passed').length,5);return result;};
const setup=(name,options={})=>setupSimulation({runner,directory:join(attempt,'cases',name),...options});

test('frozen original failed trial remains unchanged and its one local reproduction matches all three failures',()=>{
 for(const ref of Object.values(frozen.original))read(ref);
 const saved=JSON.parse(readFileSync(join(here,'original-reproduction.json'),'utf8'));
 assert.equal(saved.validator_calls,1);assert.equal(saved.actual_model_calls,0);assert.equal(saved.original_trial_status,'failed');
 assert.deepEqual(saved.check,JSON.parse(read(frozen.original.check)));
 assert.deepEqual(saved.check.rows.map(r=>r.errors),[[],[],[],['SUM-0004: inference/proposal needs reasoning'],['request_coverage: must cover exactly the required SUM set once each.'],['next_actions: first kind does not match disposition.']]);
 assert.equal(saved.original_meaning,'not_run');assert.equal(saved.user_final,'not_run');assert.equal(saved.approval_expanded,false);
 // Reproduction is deliberately not rerun here; exact raw and source hashes bind the saved single call.
});

test('actual old instruction bytes contain original prompt and unchanged output schema while shape alone accepts raw',()=>{
 const instructions=read(frozen.original.instructions).toString('utf8');
 const prompt=readFileSync(join(records,'wholeflow-baseline-proposal-v02/baseline-prompt.txt'),'utf8');
 assert.ok(instructions.startsWith(prompt));
 const start=instructions.indexOf('OUTPUT_SCHEMA\n')+'OUTPUT_SCHEMA\n'.length;
 const trailer='Return one JSON object matching OUTPUT_SCHEMA. Tools are disabled.';
 const end=instructions.lastIndexOf(trailer);assert.ok(end>start);
 assert.equal(instructions.slice(end).trim(),trailer);
 const schema=JSON.parse(instructions.slice(start,end));
 assert.deepEqual(schema,{$ref:'#/definitions/BaselineTurn',definitions:SCHEMA.definitions});
 assert.deepEqual(shapeErrors('BaselineTurn',JSON.parse(read(frozen.original.raw))),[]);
});

test('independent synthetic counterpart passes without rewriting any experimental output',()=>{
 const f=syntheticFixture(),result=check(f);assert.equal(result.status,'passed',JSON.stringify(result.rows));
 assert.equal(f.input.sources[0].synthetic,true);assert.equal(result.semantic_accuracy,'not_evaluated');assert.equal(result.user_final,'not_run');assert.equal(result.f01_evidence_created,false);
 writeFileSync(join(attempt,'synthetic-input.json'),bytes(f.input),{flag:'wx'});
 writeFileSync(join(attempt,'synthetic-valid-output.json'),bytes(f.output),{flag:'wx'});
 writeFileSync(join(attempt,'synthetic-valid-check.json'),bytes(result),{flag:'wx'});
});

for(const [name,row,mutate,message] of [
 ['proposal rationale missing',4,f=>{f.output.summary_items[4].reasoning=null;},'SUM-0005: inference/proposal needs reasoning'],
 ['optional extra coverage',5,f=>{f.output.review.request_coverage.push({summary_id:'SUM-0005',status:'unmet',finding_refs:[],action_refs:[],unmet_reason:'synthetic optional extra'});},'request_coverage: must cover exactly the required SUM set once each.'],
 ['first action mismatches disposition',6,f=>{f.output.review.next_actions[0].kind='bounded_validation';},'next_actions: first kind does not match disposition.'],
])test('independent one-fault rejection: '+name,()=>{
 const f=syntheticFixture();mutate(f);const result=singleFailure(f,row,message);
 const label='fault-b0'+row;writeFileSync(join(attempt,label+'-output.json'),bytes(f.output),{flag:'wx'});writeFileSync(join(attempt,label+'-check.json'),bytes(result),{flag:'wx'});
});

test('coverage includes goal key_conditions done_criteria and other critical fields once, and excludes optional extras',()=>{
 for(const index of [0,1,2,3]){const f=syntheticFixture();f.output.review.request_coverage.splice(index,1);singleFailure(f,5,'request_coverage: must cover exactly the required SUM set once each.');}
 const duplicate=syntheticFixture();duplicate.output.review.request_coverage.push(structuredClone(duplicate.output.review.request_coverage[0]));singleFailure(duplicate,5,'request_coverage: must cover exactly the required SUM set once each.');
 const addressed=syntheticFixture();Object.assign(addressed.output.review.request_coverage[0],{status:'addressed',finding_refs:['FND-0001'],unmet_reason:null});assert.equal(check(addressed).status,'passed');
 addressed.output.review.request_coverage[0].finding_refs=[];assert.ok(errors(check(addressed)).some(e=>e.includes('addressed needs an actual finding/action')));
});

test('summary and finding kinds retain existing support and public-rationale requirements',()=>{
 const f=syntheticFixture();Object.assign(f.output.summary_items[4],{kind:'inference',source_refs:[f.ref(1)]});assert.equal(check(f).status,'passed');
 f.output.summary_items[4].source_refs=[];singleFailure(f,4,'SUM-0005: this kind needs source refs');
 const g=syntheticFixture();Object.assign(g.output.review.findings[0],{kind:'proposal',reasoning:'가상 공개 설명'});assert.equal(check(g).status,'passed');
 g.output.review.findings[0].reasoning=null;singleFailure(g,6,'FND-0001: this claim kind requires reasoning.');
 const h=syntheticFixture();Object.assign(h.output.summary_items[0],{critical:true,kind:'inference',reasoning:'가상 미확정 해석'});
 assert.ok(errors(check(h)).includes('Unconfirmed critical request interpretation cannot be treated as ready'));
});

for(const boundary of frozen.boundaries)test('unchanged saved live boundary remains valid: '+boundary.branch,()=>{
 assert.equal(boundary.provenance,'saved_live_generation');read(boundary.outcome);
 const result=validateBaseline({inputBytes:read(boundary.input),outputBytes:read(boundary.raw)});
 assert.equal(result.status,'passed');assert.equal(result.output.status,boundary.branch);
 assert.deepEqual(result,JSON.parse(read(boundary.check)));
 writeFileSync(join(attempt,'existing-'+boundary.branch+'-check.json'),bytes(result),{flag:'wx'});
});

test('nonreview and review branch constraints stay exclusive',()=>{
 for(const branch of ['clarifying','on_hold','out_of_scope'])assert.equal(check(syntheticBranch(branch)).status,'passed');
 const review=syntheticFixture();review.output.questions=syntheticBranch('clarifying').output.questions;assert.equal(check(review).rows[3].status,'failed');
 const hold=syntheticBranch('on_hold');hold.output.resume_conditions=[];assert.equal(check(hold).rows[3].status,'failed');
 const clarify=syntheticBranch('clarifying');clarify.output.resume_conditions=['synthetic'];assert.equal(check(clarify).rows[3].status,'failed');
 const outside=syntheticBranch('out_of_scope');outside.output.questions=syntheticBranch('clarifying').output.questions;assert.equal(check(outside).rows[3].status,'failed');
});

test('all signal combinations and both allowed hold and evidence first-action alternatives retain acceptance',()=>{
 const cases=[
  [[false,false,false],'proceed_to_validation',['bounded_validation'],[]],
  [[false,false,true],'needs_evidence',['obtain_evidence','clarify_condition'],[]],
  [[false,true,false],'revise',['revise_proposal'],[]],
  [[false,true,true],'revise',['revise_proposal'],['decision_changing_evidence_gap: synthetic evidence gap']],
  [[true,false,false],'hold',['clarify_condition','obtain_evidence'],[]],
  [[true,false,true],'hold',['clarify_condition','obtain_evidence'],['decision_changing_evidence_gap: synthetic evidence gap']],
  [[true,true,false],'hold',['clarify_condition','obtain_evidence'],['known_constraint_mismatch: synthetic mismatch']],
  [[true,true,true],'hold',['clarify_condition','obtain_evidence'],['known_constraint_mismatch: synthetic mismatch','decision_changing_evidence_gap: synthetic evidence gap']],
 ];
 for(const [[a,b,c],value,kinds,other_reasons] of cases)for(const kind of kinds){
  const f=syntheticFixture();Object.assign(f.output.review.proposed_disposition,{value,signals:{no_permitted_next_validation:a,known_constraint_mismatch:b,decision_changing_evidence_gap:c},other_reasons});
  f.output.review.next_actions[0].kind=kind;assert.equal(check(f).status,'passed',JSON.stringify({value,kind,errors:errors(check(f))}));
 }
 const f=syntheticFixture();Object.assign(f.output.review.proposed_disposition,{value:'hold',signals:{no_permitted_next_validation:true,known_constraint_mismatch:true,decision_changing_evidence_gap:true}});f.output.review.next_actions[0].kind='obtain_evidence';
 assert.deepEqual(errors(check(f)),['disposition: missing named lower-priority reason known_constraint_mismatch: ...','disposition: missing named lower-priority reason decision_changing_evidence_gap: ...']);
});

function addTask(f,patch={}){
 f.output.review.verification_tasks.push({id:'TSK-0001',origin:'new',inherited_task_id:null,new_task:{kind:'fact_check',description:'가상 현재 자료 확인',source_refs:[f.ref(1)],depends_on:[]},
  task_assessment:{blocks_next_validation:false,impact:'가상 영향',method:'가상 확인 경로',nonblocking_reason:'현재 준비를 막지 않는 가상 과제'},resolution_proposal:null,...patch});
}
test('new-only task identity, acyclic dependencies, assessment and blocking-disposition rules stay enforced',()=>{
 const f=syntheticFixture();addTask(f);assert.equal(check(f).status,'passed');
 f.output.review.verification_tasks[0].task_assessment.nonblocking_reason=null;assert.ok(errors(check(f)).includes('TSK-0001: missing nonblocking reason'));
 const g=syntheticFixture();addTask(g);g.output.review.verification_tasks[0].new_task.depends_on=['TSK-0001'];assert.ok(errors(check(g)).some(e=>e.includes('dependency cycle')));
 const h=syntheticFixture();addTask(h,{origin:'inherited',inherited_task_id:'TSK-0001',new_task:null});assert.ok(errors(check(h)).includes('TSK-0001: baseline cannot claim an inherited F01 task'));
 const i=syntheticFixture();addTask(i);Object.assign(i.output.review.verification_tasks[0].task_assessment,{blocks_next_validation:true,nonblocking_reason:null});
 i.output.review.proposed_disposition.value='proceed_to_validation';i.output.review.proposed_disposition.signals.decision_changing_evidence_gap=false;i.output.review.next_actions[0].kind='bounded_validation';
 singleFailure(i,6,'disposition: a blocking task prohibits proceed_to_validation.');
});

test('criterion applicability and bidirectional finding references stay enforced',()=>{
 const f=syntheticFixture();f.output.review.classification.type='automation_proposal';assert.ok(errors(check(f)).includes('NR03: required criterion was excluded.'));
 const g=syntheticFixture();g.output.review.criteria[0].finding_refs=['FND-0002'];assert.ok(errors(check(g)).includes('NR01: finding FND-0002 belongs to another criterion.'));
 const h=syntheticFixture();h.output.review.criteria[0].finding_refs=[];assert.ok(errors(check(h)).includes("FND-0001: finding lacks its applied criterion's reverse link."));
});

test('conflict distinctness uses actual cited line sets and retains task links',()=>{
 const f=syntheticFixture();addTask(f);f.output.review.conflicts=[{id:'CFL-0001',sides:[
  {claim:'가상 주장',time_scope:'현재',source_refs:[{source_id:'SRC-0001',line_start:1,line_end:2}]},
  {claim:'가상 반대 주장',time_scope:'현재',source_refs:[f.ref(1),f.ref(2)]}],impact:'가상 영향',needed_check:'가상 확인',task_refs:['TSK-0001']}];
 assert.equal(check(f).status,'passed');f.output.review.conflicts[0].sides[1].claim=' 가상 주장 ';
 singleFailure(f,6,'CFL-0001: duplicated conflict side.');
});

test('action IDs, array order and dependencies on earlier actions stay enforced',()=>{
 const f=syntheticFixture();f.output.review.next_actions.push({...structuredClone(f.output.review.next_actions[0]),id:'ACT-0002',order:2,depends_on:['ACT-0001']});assert.equal(check(f).status,'passed');
 f.output.review.next_actions[0].depends_on=['ACT-0002'];singleFailure(f,6,'ACT-0001: action may depend only on an earlier action.');
});

test('exact input binding, existing source lines and forbidden model approval declarations are preserved',()=>{
 const f=syntheticFixture();f.output.input_sha256='0'.repeat(64);singleFailure(f,2,'Request/turn/exact input hash differs');
 const g=syntheticFixture();g.output.summary_items[0].source_refs[0].line_end=5;assert.equal(check(g).rows[2].status,'failed');
 const h=syntheticFixture();h.output.user_final='confirmed';assert.equal(check(h).rows[0].status,'failed');
 const duplicate=bytes(syntheticFixture().output).toString('utf8').replace('"status": "review"','"status": "review", "status": "review"');
 assert.equal(validateBaseline({inputBytes:bytes(syntheticFixture().input),outputBytes:Buffer.from(duplicate)}).rows[0].status,'failed');
});

test('actual new generation path exposes contract material through the receipt-bound adapter',async()=>{
 const h=setup('capture'),outcome=await h.run();assert.equal(outcome.result.accepted,true,JSON.stringify(outcome.result.error));h.verify(outcome.result);
 assert.equal(h.calls(),1);assert.equal(outcome.result.simulated_model_calls,1);assert.equal(h.meaningCalls(),0);
 const request=h.captured();assert.deepEqual(request.inputBytes,bytes(h.fixture.input));
 assert.deepEqual(request.outputSchema,{$ref:'#/definitions/BaselineTurn',definitions:SCHEMA.definitions});
 assert.ok(request.system.includes('M1-BASELINE-RELATIONAL-CONTRACT-0.1'),'actual transport system instructions must contain the versioned relational contract');
 const material=readFileSync(join(here,'baseline-contract.txt'),'utf8');assert.ok(request.system.endsWith(material));
 assert.ok(request.system.startsWith(readFileSync(join(records,'wholeflow-baseline-proposal-v02/baseline-prompt.txt'),'utf8')));
 assert.match(material,/goal.*key_conditions.*done_criteria/);assert.match(material,/critical=true/);assert.match(material,/reasoning/);
 assert.match(material,/hold.*clarify_condition.*obtain_evidence/);assert.match(material,/needs_evidence.*obtain_evidence.*clarify_condition/);
 assert.doesNotMatch(material,/D\d{2}-R\d|58\s*\/\s*72|Graphify|POL05-R1-U01|U03|fixture|정답표.*:/i);
 assert.equal(runner.readBaselineOutcome(outcome.artifact,[h.options.roots[0]]).value.user_final,'not_run');
});

test('actual new turn rejects synthetic contract failure before meaning, preserves raw, and makes no retry',async()=>{
 const h=setup('reject-before-meaning',{semanticRequired:true,mutateOutput:out=>{out.summary_items[4].reasoning=null;}}),outcome=await h.run();
 h.verify(outcome.result);assert.equal(outcome.result.accepted,false);assert.equal(outcome.result.error.code,'CHECK_FAILED');assert.equal(outcome.result.report_ref,null);
 assert.equal(h.calls(),1);assert.equal(h.meaningCalls(),0);assert.equal(outcome.result.semantic_review.ai_status,'not_run');assert.ok(outcome.result.raw_output_ref);
 assert.deepEqual(JSON.parse(h.read(outcome.result.check_ref)).rows[3].errors,['SUM-0005: inference/proposal needs reasoning']);
});

test('required semantic comparison is not fabricated by a structurally valid synthetic output',async()=>{
 const h=setup('meaning-unavailable',{semanticRequired:true}),outcome=await h.run();h.verify(outcome.result);
 assert.equal(outcome.result.accepted,false);assert.equal(outcome.result.error.code,'MEANING_UNAVAILABLE');assert.equal(outcome.result.report_ref,null);
 assert.equal(h.meaningCalls(),1);assert.equal(outcome.result.semantic_review.ai_status,'not_run');assert.equal(h.calls(),1);
});

test('unchanged current control blocks a paused new turn before transport',async()=>{
 const h=setup('pause');h.control.control='pause';const outcome=await h.run();h.verify(outcome.result);
 assert.equal(outcome.result.accepted,false);assert.equal(outcome.result.state,'on_hold');assert.equal(h.calls(),0);assert.equal(outcome.result.adapter_invocations,0);
});

test('synthetic transport failure retains raw bytes and accounting with zero automatic retry',async()=>{
 const h=setup('transport-failure',{transportFailure:true}),outcome=await h.run();h.verify(outcome.result);
 assert.equal(outcome.result.accepted,false);assert.ok(outcome.result.raw_output_ref);assert.equal(outcome.result.check_ref,null);assert.equal(outcome.result.simulated_model_calls,1);assert.equal(h.calls(),1);
});

test('missing or wrong bound material fails closed before a runner can import instructions',async()=>{
 const loader=readFileSync(join(here,'instructions.mjs'));
 const base=readFileSync(join(records,'wholeflow-baseline-proposal-v02/baseline-prompt.txt'));
 const material=readFileSync(join(here,'baseline-contract.txt'));
 for(const mode of ['missing-material','wrong-material','wrong-base']){
  const root=join(attempt,'isolated-loader',mode),dir=join(root,'baseline-contract-alignment-v01');mkdirSync(dir,{recursive:true});mkdirSync(join(root,'wholeflow-baseline-proposal-v02'));
  writeFileSync(join(dir,'instructions.mjs'),loader,{flag:'wx'});
  writeFileSync(join(root,'wholeflow-baseline-proposal-v02/baseline-prompt.txt'),mode==='wrong-base'?Buffer.from('wrong base'):base,{flag:'wx'});
  if(mode!=='missing-material')writeFileSync(join(dir,'baseline-contract.txt'),mode==='wrong-material'?Buffer.from('wrong material'):material,{flag:'wx'});
  await assert.rejects(import(pathToFileURL(join(dir,'instructions.mjs')).href),mode==='missing-material'?/ENOENT/:/SHA-256/);
 }
});

test('all frozen imported sources and existing original artifacts remain byte-identical after tests',()=>{
 for(const ref of frozen.sources)read(ref);for(const ref of Object.values(frozen.original))read(ref);
 for(const b of frozen.boundaries)for(const key of ['input','raw','check','outcome'])read(b[key]);
});
