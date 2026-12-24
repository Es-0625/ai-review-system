import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {getContract,buildGenerationRequest,prepareLocalBundle,verifyLocalBundle} from '../index.mjs';
import {validateModelOutput,validateInput} from '../vendor/f01/contract.mjs';
import {validateModelOutput as legacyValidate} from '../../general-m07-candidate-proposal-v02/candidate/vendor/f01/contract.mjs';
import {shapeErrors} from '../../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {original,development,syntheticReady,following,check,jsonBytes} from './support.mjs';
const read=name=>JSON.parse(fs.readFileSync(new URL('../schema/'+name,import.meta.url),'utf8'));
const failed=(p,id,pattern)=>{const r=check(validateModelOutput,p);assert.equal(r.automatic.status,'failed');assert.match(r.automatic.checks.find(c=>c.id===id).detail,pattern);return r;};
test('D13 development repair passes structure while preserving hold, unknowns and C03/C04',()=>{
 const old=original(),p=development(),r=check(validateModelOutput,p);assert.equal(r.automatic.status,'passed',JSON.stringify(r.automatic));
 assert.deepEqual(p.output.decision,old.output.decision);assert.deepEqual(p.output.questions,[]);assert.deepEqual(p.output.next_action,old.output.next_action);
 assert.deepEqual(p.output.unknowns.map(u=>[u.id,u.status,u.blocking,u.depends_on]),old.output.unknowns.map(u=>[u.id,u.status,u.blocking,u.depends_on]));
 assert.equal(p.output.completion[2].result,'not_met');assert.equal(p.output.completion[3].result,'not_met');assert.equal(r.semantic.status,'not_run');assert.equal(r.handoff.eligible,false);
});
test('legacy original output gets byte-identical pure validation under explicit 0.3 selection',()=>{
 const p=original(),a=check(getContract('F01-CONTRACT-0.3').validateModelOutput,p),b=check(legacyValidate,p);
 assert.deepEqual(a,b);assert.equal(a.automatic.status,'passed');assert.equal(a.contract_version,'F01-CONTRACT-0.3');
});
test('legacy empty affects failure remains unchanged',()=>{const p=development();p.input.contract_version=p.output.contract_version='F01-CONTRACT-0.3';for(const u of p.output.unknowns)delete u.requirement_stage;const r=check(getContract('F01-CONTRACT-0.3').validateModelOutput,p);assert.equal(r.automatic.status,'failed');assert.match(r.automatic.checks.find(c=>c.id==='V02').detail,/N002: affects empty/);});
test('version selection requires explicit supported version',()=>{for(const v of [undefined,null,'F01-CONTRACT-0.4-draft','F01-CONTRACT-9'])assert.throws(()=>getContract(v),/version/i);});
test('old and new validators reject mixed versions instead of upgrading',()=>{
 const old=original();assert.equal(check(validateModelOutput,old).automatic.status,'failed');const p=development();assert.equal(check(getContract('F01-CONTRACT-0.3').validateModelOutput,p).automatic.status,'failed');p.input.contract_version='F01-CONTRACT-0.3';failed(p,'V01',/contract_version/);
});
for(const [label,mutate,id,pattern]of [
 ['current empty affects',p=>{p.output.unknowns[1].requirement_stage='current_result';},'V02',/current_result.*affects|affects empty/],
 ['later empty affects with summary link',p=>{p.output.unknowns[1].summary_ids=['E001'];},'V02',/empty.*summary|summary.*empty/],
 ['later empty affects missing source context',p=>{p.output.unknowns[1].refs=[];},'V02',/refs|evidence/],
 ['missing stage',p=>{delete p.output.unknowns[1].requirement_stage;},'V01',/requirement_stage/],
 ['unknown stage',p=>{p.output.unknowns[1].requirement_stage='future_implementation';},'V01',/requirement_stage/],
 ['empty impact',p=>{p.output.unknowns[1].impact=' ';},'V01',/impact/],
 ['missing source reference',p=>{p.output.unknowns[1].refs[0].source_id='MISSING';},'V02',/Unresolvable/],
 ['wrong summary field relationship',p=>{p.output.unknowns[0].summary_ids=['E001'];},'V02',/declared affects/],
 ['later C03 direct reference even when not_met',p=>{p.output.completion[2].unknown_ids=['N002'];},'V06',/C03.*later_review/],
 ['later C03 direct reference while met',p=>{p.output.completion[2].unknown_ids=['N002'];p.output.completion[2].result='met';},'V06',/C03.*later_review/],
 ['C04 met with later unresolved blocker',p=>{p.output.completion[3].result='met';},'V06',/Open blocking unknown/],
 ['ready with unresolved blockers',p=>{p.output.decision.status='ready_for_review';p.output.decision.reason_code='understanding_sufficient';p.output.next_action={type:'handoff',target_ids:[],resume_condition:null};},'V07',/ready requires/],
 ['dependency cycle',p=>{p.output.unknowns[0].depends_on=['N002'];},'V08',/cycle/],
 ['false resolution without source',p=>{p.output.unknowns[1].status='resolved';},'V02',/resolved_by/],
 ['question against unresolved prerequisite',p=>{p.output.questions=[{id:'Q001',unknown_ids:['N002'],text:'Premature later question.',purpose:'Test dependency.',prerequisite_ids:['N001'],options:[],recommendation:null,repeat_reason:null}];p.output.decision.status='clarifying';p.output.decision.reason_code='needs_user_decision';p.output.next_action={type:'ask_user',target_ids:['Q001'],resume_condition:null};},'V08',/dependencies/],
])test('rejects '+label,()=>{const p=development();mutate(p);failed(p,id,pattern);});
test('later nonempty context links remain allowed when they match actual summary fields',()=>{const p=development();p.output.unknowns[1].affects=['expected_result'];p.output.unknowns[1].summary_ids=['E001'];assert.equal(check(validateModelOutput,p).automatic.status,'passed');});
test('legacy information-absence nonblocking refs remain allowed with a current nonempty affects field',()=>{const p=syntheticReady();p.output.unknowns[0].requirement_stage='current_result';p.output.unknowns[0].affects=['scope_in'];p.output.unknowns[0].summary_ids=['S2'];p.output.unknowns[0].refs=[];assert.equal(check(validateModelOutput,p).automatic.status,'passed');});
test('later nonblocking task permits ready only with existing completion and C05 coverage',()=>{const p=syntheticReady();assert.equal(check(validateModelOutput,p).automatic.status,'passed');p.output.completion[4].unknown_ids=[];failed(p,'V06',/C05/);});
test('stage change needs new evidence and a change note even if all other links stay unchanged',()=>{const p=following(development());p.output.unknowns[0].requirement_stage='later_review';failed(p,'V05',/reclassification/);p.output.change_notes=[{item_id:'N001',reason:'New source changes stage.',refs:[{source_id:'NEW-USER',line_start:1,line_end:1}]}];assert.equal(check(validateModelOutput,p).automatic.status,'passed');});
test('stage change with only old evidence is rejected',()=>{const p=following(development());p.output.unknowns[0].requirement_stage='later_review';p.output.change_notes=[{item_id:'N001',reason:'Unsupported relabel.',refs:p.output.unknowns[0].refs}];failed(p,'V05',/reclassification/);});
test('open later unknown cannot disappear on next turn',()=>{const p=following(development());p.output.unknowns.pop();p.output.completion[3].unknown_ids=['N001'];p.output.decision.unknown_ids=['N001'];failed(p,'V05',/previous open unknown removed/);});
test('previous old-version state cannot enter a new-version conversation',()=>{const p=following(development());p.input.previous.accepted_output.contract_version='F01-CONTRACT-0.3';failed(p,'V01',/contract_version/);});
test('input and output schemas preserve stage in current and previous output',()=>{const i=read('input.json'),o=read('output.json');for(const p of [development(),syntheticReady(),following(development())]){assert.deepEqual(shapeErrors(i,p.input),[]);assert.deepEqual(shapeErrors(o,p.output),[]);}const p=following(development());delete p.input.previous.accepted_output.unknowns[0].requirement_stage;assert.notEqual(shapeErrors(i,p.input).length,0);});
test('wire schemas reject malformed stage combinations and mixed version',()=>{const s=read('output.json');for(const mutate of [p=>delete p.unknowns[0].requirement_stage,p=>p.unknowns[0].requirement_stage='unknown',p=>p.unknowns[0].affects=[],p=>p.unknowns[1].summary_ids=['E001'],p=>p.unknowns[1].refs=[],p=>p.contract_version='F01-CONTRACT-0.3']){const p=development().output;mutate(p);assert.notEqual(shapeErrors(s,p).length,0);}});
test('provided input identity and independent runtime checks still run',()=>{const p=development();p.runtimeSnapshot.runtime.authorization.next_review=false;const r=validateInput({inputBytes:jsonBytes(p.input),state:p.state,runtimeSnapshot:p.runtimeSnapshot});assert.equal(r.automatic.status,'failed');assert.equal(r.automatic.checks.find(c=>c.id==='V12').result,'failed');});
test('generation bundle pins version, stage policy and source artifacts without live authority',()=>{const p=development(),bundle=prepareLocalBundle({contractVersion:'F01-CONTRACT-0.4',executionMode:'local_replay'});assert.equal(verifyLocalBundle(bundle),true);const request=buildGenerationRequest({inputBytes:jsonBytes(p.input),bundle});assert.match(request.instructions,/requirement_stage/);assert.match(request.instructions,/later_review/);assert.equal(request.contract_version,'F01-CONTRACT-0.4');assert.deepEqual(shapeErrors(request.output_schema,p.output),[]);assert.equal(request.actual_model_calls,0);assert.equal(request.live_execution_authority,false);assert.equal(request.approval_expanded,false);assert.equal(JSON.stringify(request).includes('mandatory_semantics'),false);});
test('bundle rejects live selection, missing version and forged source digest',()=>{assert.throws(()=>prepareLocalBundle({contractVersion:'F01-CONTRACT-0.4',executionMode:'live'}),/local_replay/);assert.throws(()=>prepareLocalBundle({executionMode:'local_replay'}),/version/);const b=prepareLocalBundle({contractVersion:'F01-CONTRACT-0.4',executionMode:'local_replay'});b.files[0].sha256='0'.repeat(64);assert.throws(()=>verifyLocalBundle(b),/digest|hash|differ/i);});
test('generation request rejects legacy input and a mixed previous version',()=>{const bundle=prepareLocalBundle({contractVersion:'F01-CONTRACT-0.4',executionMode:'local_replay'});assert.throws(()=>buildGenerationRequest({inputBytes:jsonBytes(original().input),bundle}),/schema|version/);const p=following(development());p.input.previous.accepted_output.contract_version='F01-CONTRACT-0.3';assert.throws(()=>buildGenerationRequest({inputBytes:jsonBytes(p.input),bundle}),/schema|version/);});
test('both prompts state the same stage reclassification and missing-evidence exception',()=>{
 for(const name of ['generation','meaning']){const text=fs.readFileSync(new URL('../prompts/'+name+'.txt',import.meta.url),'utf8');
  assert.match(text,/blocking·kind·affects·summary_ids·depends_on·requirement_stage 재분류/,name+' must preserve the stage-change rule');
  assert.equal(text.includes('정보 부재이면 refs=[]를 허용하며 존재하지 않는 Ref를 만들지 않는다.'),false,name+' must scope the empty-refs exception');
 }
});
