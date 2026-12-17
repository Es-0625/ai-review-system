import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,existsSync,readdirSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {ArtifactStore,readPath,readArtifact,jsonBytes} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
import {verifyHandoff} from './verify-handoff.mjs';
import {observeFinalReview} from './observer.mjs';
const here=import.meta.dirname,R=resolve(here,'..'),W=resolve(R,'../../../..'),roots=[W],label=process.argv[2];
assert.match(label??'',/^verify-[0-9]{3}$/);assert.equal(existsSync(join(here,'result.json')),false);
const ref=p=>readPath(p,{roots}).descriptor,read=p=>JSON.parse(readFileSync(p)),proofDir=join(here,'proof',label),summary=read(join(proofDir,'summary.json'));
assert.equal(summary.exit_code,0);assert.equal(summary.source_unchanged,true);assert.deepEqual(summary.counts,{tests:135,pass:135,fail:0,cancelled:0,skipped:0,todo:0});
const plan=read(join(proofDir,'plan.json')),after=read(join(proofDir,'source-after.json'));assert.deepEqual(plan.hashes,after);
for(const [path,hash] of Object.entries(after))assert.equal(ref(path).sha256,hash,'Final proof source changed: '+path);
const preservation=verifyHandoff(),diagnostics={},store=new ArtifactStore(join(here,'diagnostics'));
for(const arm of ['baseline','candidate']){
 const conversationRef=ref(join(R,'wholeflow-baseline-contract-actual-v03/execution/D11-R1-'+arm+'/conversation/records/000004-conversation-result.json'));
 const observation=await observeFinalReview({conversationRef,roots,purpose:'historical_diagnostic'});assert.equal(observation.observation_status,'valid');assert.equal(observation.next_independent_case.allowed,false);
 diagnostics[arm]=store.append('d11-'+arm+'-observation',observation);
}
const proofs=readdirSync(join(here,'proof')).filter(n=>/^(red|green|verify)-\d+$/.test(n)).map(n=>({label:n,summary:ref(join(here,'proof',n,'summary.json')),result:read(join(here,'proof',n,'summary.json')),termination:existsSync(join(here,'proof',n,'termination.json'))?ref(join(here,'proof',n,'termination.json')):null}));
const old=join(R,'wholeflow-observation-quality-v03'),review=join(W,'ai-review-runs/m1-completion-v01/m1-completion-continuation-v10');
const final={schema_version:'M1-OBSERVATION-IMPLEMENTATION-RESULT-0.1',status:'DONE_WITH_CONCERNS',scope:'Isolated minimal v04 correction of OBS-QUALITY-02-PLAN-READSET; original117 unchanged plus18 new boundary tests; successor spec then quality review pending',
 prior_version:{result:ref(join(old,'result.json')),final_summary:ref(join(old,'proof/verify-001/summary.json')),authentic_117pass:true,subsequent_spec_review:'FAIL: OBS-QUALITY-02-PLAN-READSET',explanation:'The old117 local tests remain authentic. The independent follow-up found one conditional read-set omission. Prior fixes remain and no old proof/review is retroactively relabeled.',spec_review:ref(join(review,'observation-spec-review-v03.md')),spec_review_result:ref(join(review,'observation-spec-review-v03.json')),remaining_required_findings:1},
 corrections:[{id:'OBS-QUALITY-02-PLAN-READSET',files:[ref(join(here,'reader-evidence.mjs')),ref(join(here,'report.mjs'))],change:'Finite original inspectPlan adapter captures plan, every case.data and conditional equivalent_expression confirmation/user_message; all are shared report dependencies, including not_run cases. Both existing final barriers remain. Original base inspection is unchanged; earlier failures still throw fail-closed.'}],
 observer:ref(join(here,'observer.mjs')),report_base:ref(join(here,'report-base.mjs')),boundary_tests:ref(join(here,'tests/plan-readset.test.mjs')),spec:ref(join(here,'SPEC.md')),readme:ref(join(here,'README.md')),
 fixed_suite:summary,proof:Object.fromEntries(['plan.json','summary.json','source-after.json','stdout.tap','stderr.txt'].map(n=>[n,ref(join(proofDir,n))])),
 dependencies:ref(join(here,'dependency-manifest.json')),preservation,diagnostics,proof_history:proofs,
 final_snapshot_files:Object.keys(after).length,original_regression_tests:117,new_boundary_tests:18,report_schema_and_public_api_changed:false,additive_observer_diagnostics:[],additive_report_diagnostics:[],runtime_files_changed_from_v03:['reader-evidence.mjs','report.mjs'],closed_trial:{planned:156,valid:21,invalid:1,not_run:134,actual_model_calls:102,automatic_retries:0,regraded:false,resumed:false},
 actual_model_calls:0,actual_transport_calls:0,actual_auth_reads:0,actual_probe_calls:0,actual_prepare:false,actual_execute:false,publication:false,
 R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,automatic_retries:0,
 proof_notes:{'red-001':'Frozen v03:18 completed,9pass/9 expected failures, ordinary exit1/source unchanged. Normal P01/P02/P03 and six early-reader fail-closed cases pass; seven save-boundary and two after-original-reader build variants fail. These are one read-set issue, not nine unique causes.','green-001':'All18 new conditional-plan cases pass after the two-file correction, ordinary exit0/source unchanged. Existing v03 interrupted/red/green history remains in its frozen original location.'},
 limitations:['Independent successor spec and quality review pending.','No real-driver/prepare/execute wiring or live model compliance verified.','Original product modules are unchanged; this inspects immutable returned conversation/raw checkpoint, not an in-product adoption hook.','Finite read-set adapters are bound to the exact original reader versions; changing readers requires dependency review and fresh tests.','N05 row comparisons are not unique important error causes; B family remains separate.','User policy choice does not approve report meaning or R3-B.','Synthetic transports and permission fixtures carry no actual execution authority.']};
verifyHandoff();writeFileSync(join(here,'preservation-after.json'),jsonBytes(preservation),{flag:'wx'});writeFileSync(join(here,'result.json'),jsonBytes(final),{flag:'wx'});
console.log(JSON.stringify({status:final.status,tests:summary.counts,preserved_originals:preservation.preserved_originals,preserved_v01_records:preservation.preserved_v01_records,preserved_v02_records:preservation.preserved_v02_records,preserved_v03_records:preservation.preserved_v03_records,conditional_plan_inputs:preservation.conditional_plan_inputs,runtime_files:preservation.runtime_files,diagnostics,actual_model_calls:0}));
