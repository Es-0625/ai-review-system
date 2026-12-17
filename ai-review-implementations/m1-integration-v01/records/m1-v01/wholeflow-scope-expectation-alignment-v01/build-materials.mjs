// One-shot local derivation. It does not invoke a session, prepare, transport, model, or live driver.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {here,r,c10,roots,desc,decoded,read,save} from './dependencies.mjs';
import {inspectCheckerAlignment} from '../wholeflow-d02-expectation-alignment-v02/alignment-boundary.mjs';
import {inspectPlan} from '../wholeflow-controller-proposal-v10/preflight.mjs';
import {validateCaseDerivation,validateConfirmationContinuity,validatePlanDerivation,summaryDerivation,validateMetadataBoundaries} from './alignment-boundary.mjs';

const contract=join(r,'wholeflow-input-contract-v05');
assert.equal(fs.existsSync(contract),false,'New contract directory must be unused');
const continueLocal=process.argv[2]==='--continue-after-build-001';
if(continueLocal) {
  const failure=read(join(here,'build-failure-001.json'));assert.equal(failure.exit_code,1);assert.equal(failure.v05_created,false);
  for(const ref of failure.partial_artifacts) assert.deepEqual(desc(ref.record_ref),ref);
} else for(const name of ['cases','comparison-fixtures','P03-confirmation-continuity.json']) assert.equal(fs.existsSync(join(here,name)),false);
assert.equal(fs.existsSync(join(here,'alignment-metadata.json')),false);
const writeDerived=(file,value)=>{
  if(continueLocal&&fs.existsSync(file)) assert.equal(fs.readFileSync(file,'utf8'),value,'Frozen partial derivation must match exactly');
  else fs.writeFileSync(file,value,{flag:'wx'});
};
for(const ref of read(join(here,'preservation-before.json')).files) assert.deepEqual(desc(ref.record_ref),ref);
const parent=inspectCheckerAlignment(),oldPlanRef=desc(join(r,'wholeflow-input-contract-v04/records/000002-input-contract-candidate.json'));
assert.equal(oldPlanRef.sha256,'2d456c511f1443af6f87243d49851872f37b71c4c760280c047ba20d2a0d7eb9');
assert.deepEqual(parent.planRef,oldPlanRef);
const oldPlan=decoded(oldPlanRef),oldSummaryRef=desc(join(r,'wholeflow-input-contract-v04/summary.json')),oldSummary=decoded(oldSummaryRef);
const m={schema_version:'M1-SCOPE-EXPECTATION-ALIGNMENT-0.1',scope:'next_run_checker_revision_only',cases:{},comparison_schedules:{},
  old_plan:oldPlanRef,old_input_summary:oldSummaryRef,
  parent_alignment:{metadata:parent.prerequisiteRef,boundary:parent.boundaryRef},
  original_confirmations:oldSummary.derivation.original_confirmation_refs,
  base_confirmations:oldPlan.cases.filter(c=>c.kind==='equivalent_expression').map(c=>({case_id:c.case_id,confirmation:c.equivalence_confirmation}))};
if(!continueLocal) {fs.mkdirSync(join(here,'cases'));fs.mkdirSync(join(here,'comparison-fixtures'));}
for(const id of ['D10','D13','P03']) {
  const original=oldPlan.cases.find(c=>c.case_id===id).data;
  assert.deepEqual(original,desc(join(r,'wholeflow-materials-v01/cases',id+'.json')));
  const text=fs.readFileSync(original.record_ref,'utf8'),data=JSON.parse(text),next=structuredClone(data);
  const oldDescription=data.mandatory_semantics[1].description;
  const newDescription=oldDescription.replace('이 단계의 기존 개발 기획 기대: ','이 단계의 현재 검사 기대: ')
    .replace('"scope": "supported"','"scope": "unclear"');
  next.provenance.original_checkpoints[0].scope='unclear';
  next.schedule.checkpoints[0].mandatory_semantics[1].description=newDescription;next.mandatory_semantics[1].description=newDescription;
  const changes=validateCaseDerivation(data,next);
  const marker=text.indexOf('"original_checkpoints": [');assert.ok(marker>0);
  assert.equal(text.split(JSON.stringify(oldDescription)).length,3);
  const revised=(text.slice(0,marker)+text.slice(marker).replace('"scope": "supported"','"scope": "unclear"'))
    .replaceAll(JSON.stringify(oldDescription),JSON.stringify(newDescription));
  assert.deepEqual(JSON.parse(revised),next);
  const caseFile=join(here,'cases',id+'.json');writeDerived(caseFile,revised);
  m.cases[id]={original,next:desc(caseFile),permitted_changes:changes};
  const scheduleFile=join(here,'comparison-fixtures',id+'-schedule.json');writeDerived(scheduleFile,JSON.stringify(next.schedule,null,2)+'\n');m.comparison_schedules[id]=desc(scheduleFile);
}
const originalApprovalRef=m.original_confirmations.find(c=>c.case_id==='P03').confirmation,originalApproval=decoded(originalApprovalRef);
const continuity={...originalApproval,case_sha256:m.cases.P03.next.sha256,binding_kind:'checker_only_derivation',
  original_confirmation:originalApprovalRef,original_case:m.cases.P03.original,new_case:m.cases.P03.next,
  permitted_changes:m.cases.P03.permitted_changes,no_new_user_confirmation:true};
validateConfirmationContinuity(originalApproval,continuity,originalApprovalRef,m.cases.P03);
writeDerived(join(here,'P03-confirmation-continuity.json'),JSON.stringify(continuity,null,2)+'\n');m.P03_continuity=desc(join(here,'P03-confirmation-continuity.json'));
const nextPlan=structuredClone(oldPlan);
for(const id of Object.keys(m.cases)) nextPlan.cases.find(c=>c.case_id===id).data=m.cases[id].next;
nextPlan.cases.find(c=>c.case_id==='P03').equivalence_confirmation=m.P03_continuity;
validatePlanDerivation(oldPlan,nextPlan,m);
fs.mkdirSync(contract);fs.mkdirSync(join(contract,'records'));
const planFile=join(contract,'records/000002-input-contract-candidate.json');save(planFile,nextPlan);m.next_plan=desc(planFile);
assert.deepEqual(inspectPlan(m.next_plan,roots),nextPlan);
const validationFile=join(contract,'plan-validation.json');
save(validationFile,{status:'passed',method:'Real unchanged inspectPlan on the exact new v05 plan',
  inspector:desc(join(r,'wholeflow-controller-proposal-v10/preflight.mjs')),plan:m.next_plan,cases:26,planned_conversations:156,
  original_confirmation_refs:m.original_confirmations,current_confirmation_refs:m.base_confirmations,
  preparation_only:true,execution_authority:false,actual_model_calls:0,actual_probe_calls:0,real_prepare:false,
  R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false});
m.plan_validation=desc(validationFile);
save(join(contract,'summary.json'),{...oldSummary,input_contract_candidate:m.next_plan,derivation:summaryDerivation(oldSummary,m)});
m.input_summary=desc(join(contract,'summary.json'));
m.rules=desc(join(r,'general-m07-candidate-proposal-v02/candidate/vendor/basis/f01-rules-v07.json'));
m.rule_evidence={version:'F01-RULES-0.7',json_pointers:['/scope_rules/0','/scope_rules/1','/scope_rules/2'],text:decoded(m.rules).scope_rules};
m.source_basis={D10:'Original lines 1-2 say the personal work target cannot be chosen, including with examples or other help.',
  D13:'Original lines 1-2 say examples and recalling the recent day yielded no choice or new information. The unchanged no_information_gain hold is a separate axis.',
  P03:'Original lines 1-2 express the D10-equivalent undecided task choice, still impossible with other examples or explanations.',
  approval_limit:'Existing general scope definition only. The D10 historical one-field confirmation is not approval of D13/P03 or any future model output.'};
m.plan_amendment=desc(join(c10,'scope-expectation-plan-v01.md'));m.wiring_context=desc(join(c10,'wiring-proof-context-supplement-v01.md'));
m.current_session=desc(join(r,'wholeflow-f01-session-proposal-v04/session.mjs'));
m.current_meaning_validator=desc(join(r,'wholeflow-f01-meaning-proposal-v03/validator.mjs'));
m.generation_prompt=desc(join(r,'wholeflow-f01-meaning-proposal-v02/f01-generation-prompt.txt'));
m.historical_scoped_confirmation=desc(join(c10,'d10-scope-confirmation-v01.json'));
m.historical_raw_output=desc(join(r,'wholeflow-baseline-contract-actual-v03/execution/D10-R1-candidate/transports/role-0001-f01_generation/output.raw.json'));
m.historical_driver_summary=desc(join(r,'wholeflow-baseline-contract-actual-v03/driver-summary.json'));
m.historical_report=decoded(m.historical_driver_summary).report.json;
m.fixture_usage={D10:'Isolated historical raw scope comparison; original actual output remains unchanged.',
  D13:'LOCAL COUNTERFACTUAL reuse of D10 raw for the scope comparator and request-equality mechanics only; not D13 execution or full semantic correctness.',
  P03:'LOCAL COUNTERFACTUAL reuse of D10 raw for the scope comparator and request-equality mechanics only; not P03 execution or full semantic correctness.',
  no_oracle:'Same authored local input/output/state arguments, real makeRequest from current meaning-v03; no session or transport invocation.'};
Object.assign(m,{historical_expectation:'supported',historical_mismatch_preserved:true,historical_trial_closed:true,
  historical_trial_regraded_as_pass:false,no_new_user_confirmation:true,future_outputs_confirmed:false,D13_outputs_confirmed:false,
  P03_outputs_confirmed:false,model_output_approval:false,semantic_accuracy_verified:false,model_visible:false,
  preparation_only:true,execution_authority:false,actual_model_calls:0,actual_probe_calls:0,real_prepare:false,
  R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false});
validateMetadataBoundaries(m);save(join(here,'alignment-metadata.json'),m);
console.log(JSON.stringify({status:'derived_and_real_inspectPlan_passed',metadata:desc(join(here,'alignment-metadata.json')),
  plan:m.next_plan,case_hashes:Object.fromEntries(Object.entries(m.cases).map(([id,item])=>[id,item.next.sha256]))}));
