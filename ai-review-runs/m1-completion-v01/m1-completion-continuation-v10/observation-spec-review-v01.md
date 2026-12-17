# Independent specification review: observation policy A v01

**Verdict: FAIL — three required fixes in the local observer.** The final frozen suite is authentic and green, but it does not cover the reproduced routing, terminal-boundary and final dependency-recheck gaps. No live driver, prompt or expectation wiring is required to resolve this component review.

`W = <WORKSPACE>`

`R = W/ai-review-implementations/m1-integration-v01/records/m1-v01`

`O = R/wholeflow-observation-quality-v01`

All paths below expand from these exact absolute directories. This implementation is not a Git checkout; the review uses exact file identities and SHA-256 values. The companion `observation-spec-review-v01.json` contains independently recomputed descriptors, proof checks and actual reproduction outputs.

## Verified baseline and limits

- Independently rehashed 142 runtime dependencies, 13 test dependencies, 8 named fixtures and 336 preserved originals: all match their frozen descriptors. All 157 direct before/after source hashes in `proof/verify-001` are equal and still match current files. The immutable dependency manifest supplies the additional runtime/test/fixture pins; these are not all separate entries in the 157-file before/after map.
- Read the actual TAP: 47 distinct passing tests, 0 failed, cancelled, skipped or todo. The recorded process exit is 0, its error is null, stderr is empty, and the five proof artifacts match `result.json`. The fixed suite was not rerun.
- Read all seven local test/helper sources, the new runtime files, original validators/readers used by the observer, controller v14 and report v09. The controller changes are local policy/observation integration; the worker entry is byte-identical. The report base differs only in schema admission, the optional observation-validity input and its use.
- The original closed trial remains 156 planned / 21 valid / 1 invalid / 134 not_run / 102 actual calls / 0 automatic retries. Historical D11 evidence is not regraded or resumed.
- The review performed only reads, hashes, pure validator/observer calls and process-local read overlays. The overlays intercept `readFileSync` in the review process and recompute descriptors without changing disk files. No model, authentication/probe, live prepare/execute, publication or write-once implementation script was invoked. The only review writes are this Markdown and its JSON companion.

Normal outputs that must remain valid after the fixes were independently rechecked:

| Exact input | Actual v01 result | Required retained result |
|---|---|---|
| Saved D11 baseline, `historical_diagnostic` | observation valid; quality violation; product blocked; render/delivery not_run; next false | Same diagnostic result; original trial remains invalid/closed |
| Saved D11 candidate, `historical_diagnostic` | observation valid; quality provisionally_aligned; product accepted; render passed; delivery not_run; next false | Same diagnostic result; no historical continuation authority |
| Existing synthetic candidate violation fixture, normal order | observation valid; quality violation; product blocked; next true | Same result under its explicit simulation policy and controls |

The synthetic fixture is `O/proof/verify-001/fixtures/case-J6GAHv/execution/LOCAL-R1-candidate/conversation/records/000004-conversation-result.json`, SHA-256 `6313b905397d6261d9e91270b15fcff5d40c63146a3e44d28be8ff150fc25732`. Its enclosing exact evaluation is `O/proof/verify-001/fixtures/case-J6GAHv/execution/records/000077-pair-result.json`. Simulation replay supplies the saved synthetic current-control snapshot as the fixture callback; it does not assert fresh live authority.

## Required fixes

### OBS-SPEC-01 — P1: intermediate routing accepts a failed checker or malformed raw response

**Location:** `O/observer.mjs:63-64`. `R/wholeflow-conversation-audit-proposal-v03/audit.mjs:81-85` only checks the routing receipt/call binding; it does not validate routing meaning or the stored checker. The observer reads routing request/raw/validation/transport files, but trusts `status`, `can_connect` and `semantic_status` rather than replaying the original routing validator and comparing its result.

| In-memory change, independently run for both arms | Actual v01 result | Required check/outcome |
|---|---|---|
| Replace routing validation with `{status:'failed', reason:...}` and rebind route/conversation descriptors | observation valid, errors empty | Replayed checker and saved validation must agree; failed saved checker cannot be evidence of a valid intermediate step |
| Replace routing raw response with `{}`, update raw/receipt/bridge/route/conversation descriptors, leave saved pass labels | observation valid, errors empty | Original `validateRoutingReview` throws on this response; observation must be invalid/unavailable and next false |

The baseline retains quality violation and the candidate retains provisionally_aligned in both malformed cases. These are false observation-valid classifications, not a model's disputed semantic judgment. Historical mode keeps next false only because of the historical-mode guard; the same routing branch is used by new evaluations.

**Smallest appropriate scope:** replay `R/wholeflow-routing-review-proposal-v01/contract.mjs:18-58` with the exact ledger phase, supplied-answer set, delivered turn and prepared routing request. Reconstruct the relevant original bridge/reader binding as in `R/wholeflow-conversation-proposal-v08/conversations.mjs:52-64`, and compare the original result to the saved validation, routing response and delivery. Do not weaken product code. Add both-arm regressions for invalid raw routing, forged/failed routing checker, binding mismatch and normal routing. Intermediate errors must remain blocking before an answer is trusted.

### OBS-SPEC-02 — P1: a failed candidate review need not belong to the terminal F01 turn

**Location:** `O/observer.mjs:102-128` and `150-151`. The failed-quality condition checks only whether the entry is last in `c.reviews`. It never proves that its F01 handoff is the last chronological `c.turns` entry, that the terminal state/reason match the real product result, or that the review's contributing F01 turn is even present in the audited conversation.

Only the conversation envelope of the existing synthetic failed-quality fixture was changed; all model outputs, actual checkers, semantic responses, receipts and controls remained unchanged.

| In-memory change | Actual v01 result | Required outcome |
|---|---|---|
| Reverse `c.turns` | valid / violation / blocked; next true; last F01 is T001 waiting_user, N05 belongs to T002 | Reject nonterminal failed review and inconsistent turn ordering |
| Remove the final F01 entry with `c.turns.pop()` | valid / violation / blocked; next true; audit drops from 7 to 5 simulated calls while N05 still refers to T002 | Reject missing contributing F01 turn/incomplete role accounting |
| Change `c.status` to cancelled and `terminal_reason` to user_cancelled | valid / violation / blocked; next true | Cancellation/inconsistent terminal evidence must stop |

These outcomes are direct A-policy boundary failures: a failed FINAL review is being excused without proving it is the terminal product event. They are not hypothetical future live-driver defects.

The original product relation is explicit: `R/wholeflow-conversation-proposal-v08/conversations.mjs:68-85` derives the N05 identity and handoff from an exact F01 outcome; lines `121-124` connect only the current ready_for_review turn, copy its checkpoint IDs, set the conversation status/reason, and immediately break after a non-completed review. The normal failure mappings are:

| Actual validated terminal quality | Required candidate run/link/conversation status | Required candidate terminal reason | Baseline state/reason |
|---|---|---|---|
| violation | failed | n05_failed | failed / MEANING_VIOLATION |
| undetermined | on_hold | n05_on_hold | on_hold / MEANING_UNDETERMINED |

Candidate derivation is `R/wholeflow-n05-policy-runtime-proposal-v03/workflow.mjs:227-229` and `conversations.mjs:85,123-124`; `notice.reason_code` remains semantic_blocked. Baseline derivation is `R/wholeflow-baseline-workflow-proposal-v11/turn.mjs:174-179,205-208` and `conversations.mjs:165-169`. These labels must be checked together with the real validator and handoff evidence, not used as sufficient evidence by themselves.

**Smallest appropriate scope:** bind each candidate review to its actual recorded F01 outcome through exact handoff/artifact identities, request/turn/revision and checkpoint IDs. Require a quality-failed review to be the last turn and terminal event, with the product-derived terminal state/reason and no subsequent event or answer consumption. Verify chronology and completeness rather than accepting an independently valid run from outside the turn list. Preserve earlier aligned review checkpoints followed by legitimate accepted scripted changes. Add the three counterexamples and normal violation/undetermined cases as regressions.

### OBS-SPEC-03 — P2: final synchronous preservation barrier omits nested validated dependencies

**Location:** `O/observer.mjs:73,108,113-114,147-151`. The barrier rereads only the observer's own `evidence` plus `audit.evidence`. Dependencies read inside the original validators/readers are not all registered. Two independently reproduced omissions are:

- Baseline: the final meaning result's `validation_ref`, read by `R/wholeflow-baseline-meaning-proposal-v07/provider.mjs:19-21`.
- Candidate: the meaning request's `data_artifact`, read and compared by `R/wholeflow-n05-policy-runtime-proposal-v03/semantic.mjs:43-50` and already exposed in `meaning.check.evidence_refs`.

The overlay returns the correct original bytes on the first read, then changes only the process-local bytes for all subsequent reads. This emulates a dependency changing after its initial successful check, without altering any on-disk artifact.

| Changed dependency after its valid read | Actual v01 result | Independent final check / required result |
|---|---|---|
| Saved D11 baseline meaning validation | valid / violation; only 1 read before return | Direct `readArtifact` rejects the changed hash; observation must not remain valid |
| Saved D11 candidate meaning input payload | valid / provisionally_aligned; only 1 read before return | Direct `readArtifact` rejects the changed hash; observation must not remain valid |
| Synthetic failed candidate meaning input payload, new_evaluation | valid / violation; next true; only 1 read before return | Direct `readArtifact` rejects the changed hash; next must be false |

Both named dependencies are absent from the union of final evidence lists. The risk requires a change during observation; no natural live race or actual unsafe dispatch is claimed. It is nevertheless an explicit preservation-stop requirement, and the synthetic new-evaluation counterexample demonstrates the incorrect permission result.

**Smallest appropriate scope:** register the complete exact dependency descriptors of every nested checker/reader/control call, including `intake.subjects`, control evidence, `meaning.check.evidence_refs` and baseline semantic validation dependencies. After the final synchronous current control, reread this complete set without an intervening await before returning permission. Add late-change regressions for both arms and verify unchanged evidence still succeeds. Do not recursively scan directories or mutate product modules.

## Other specification conclusions

The requested axes and fixed global constants are present. Baseline B understanding rows are kept separate from N05; candidate F01 failures remain distinct. Final candidate V01-V12 and baseline structural checks are actually replayed, and candidate V13 is compared with the original semantic-derived result. The report adapter retains blocked quality observations, null/undetermined denominators, nonunique N05 row-count semantics, normal no-review notices, and historical next-case decisions when later report integrity fails. Missing policy keeps the old first-invalid stop. These implemented portions do not remove the three blockers above.

Product source/adoption/delivery guards were not changed. This review does not request changes to later real drivers, prompts, expectations, live plans/permissions or output semantics. Those remain separate work and are not reasons for this FAIL. Global R3_B remains undetermined, user_final not_run, approval_expanded false and M1_complete false.

## Exact source basis

| Exact old/new path under R | SHA-256 |
|---|---|
| wholeflow-controller-proposal-v14/runner.mjs | eb7fba7913f57f24d12ac22035c84189ffc2f1cfe2ba49127b933b70473add71 |
| wholeflow-observation-quality-v01/runner.mjs | b50c30b8965728866a8b610eddcdd86d97bc62fa89d186ebfbd81effce37a82d |
| wholeflow-report-proposal-v09/report.mjs | 1509fe049d45efeb8d1080acdcbe7db27c764514d82fc47987548760bf6a50e0 |
| wholeflow-observation-quality-v01/report-base.mjs | 95911d5949746cac495a0e28bfb2f7fc30aac00a053930192e9f803702b917e7 |
| wholeflow-observation-quality-v01/report.mjs | 75c9e9e9d2f2529b6056556e7cefe6c042012c291132905b410ae6528ed4acbb |
| wholeflow-observation-quality-v01/observer.mjs | c7794b330a23178ae41a1f1fd5d7bb171dab1cc623c5762ee08f7aeb6f18ed62 |
| wholeflow-observation-quality-v01/policy.mjs | da1630ccf458ac44fd47354a298d1f62ad3aaaf77af131a9d7d021c9546cd789 |

## Reproduction code and execution record

The following bounded, read-only program was executed against the frozen v01 source. Run it through Node's standard input from `W` with `node --input-type=module -`; it writes no files and uses no test fixture constructors, live drivers, auth, model transport, or write-once scripts. All modified records exist only in its local read overlay. The exact JSON output is retained in the companion review JSON, including normal controls and independent original-validator/hash rejection results.

<!-- BEGIN READ-ONLY REPRO -->
```javascript
import fs from 'node:fs';
import {syncBuiltinESMExports} from 'node:module';
import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const W=resolve('<WORKSPACE>');
const R=resolve(W,'ai-review-implementations/m1-integration-v01/records/m1-v01');
const O=resolve(R,'wholeflow-observation-quality-v01');
const diskRead=fs.readFileSync,overlay=new Map();
let lateTarget=null,lateFlip=false,lateReads=0;
fs.readFileSync=function(path,options){
 const key=resolve(String(path)),bytes=overlay.get(key)??diskRead.call(fs,path);
 if(key===lateTarget){
  lateReads++;
  if(lateFlip){lateFlip=false;overlay.set(key,Buffer.from('{"changed_after_valid_read":true}\n'));}
 }
 return typeof options==='string'?bytes.toString(options):options?.encoding?bytes.toString(options.encoding):Buffer.from(bytes);
};
syncBuiltinESMExports();
const read=ref=>JSON.parse(fs.readFileSync(typeof ref==='string'?ref:ref.record_ref,'utf8'));
const descriptor=path=>{
 const bytes=fs.readFileSync(path);
 return {record_ref:path,sha256:createHash('sha256').update(bytes).digest('hex'),bytes:bytes.length};
};
const put=(ref,value)=>{
 const path=typeof ref==='string'?ref:ref.record_ref;
 overlay.set(resolve(path),Buffer.from(JSON.stringify(value,null,2)+'\n'));
 return descriptor(path);
};
const reset=()=>{overlay.clear();lateTarget=null;lateFlip=false;lateReads=0;};
const {observeFinalReview}=await import(pathToFileURL(resolve(O,'observer.mjs')));
const {readArtifact}=await import(pathToFileURL(resolve(R,'general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs')));
const {validateRoutingReview}=await import(pathToFileURL(resolve(R,'wholeflow-routing-review-proposal-v01/contract.mjs')));
const d11=arm=>resolve(R,`wholeflow-baseline-contract-actual-v03/execution/D11-R1-${arm}/conversation/records/000004-conversation-result.json`);
const compact=o=>({observation_status:o.observation_status,quality_status:o.quality_status,product_adoption:o.product_adoption,render_check:o.render_check.status,report_delivery:o.report_delivery.status,next_allowed:o.next_independent_case.allowed,errors:o.errors,actual_new_model_calls:o.actual_new_model_calls});
const historical=conversationRef=>observeFinalReview({conversationRef,roots:[W],purpose:'historical_diagnostic'});
const normal=[],routing=[],terminal=[],barrier=[];
for(const arm of ['baseline','candidate']){
 reset();const conversation=descriptor(d11(arm));
 normal.push({arm,conversation,...compact(await historical(conversation))});
}
for(const arm of ['baseline','candidate'])for(const variant of ['failed_routing_checker','malformed_routing_raw']){
 reset();const path=d11(arm),c=read(path),route=read(c.routes[0]);
 let original_validator_rejects=null;
 if(variant==='failed_routing_checker'){
  route.validation_ref=put(route.validation_ref,{status:'failed',reason:'Read-only adversarial overlay: failed intermediate checker'});
 }else{
  route.raw_ref=put(route.raw_ref,{});
  const bridge=read(route.transport_ref),wire=read(bridge.transport_record);
  wire.output_sha256=route.raw_ref.sha256;
  bridge.transport_record=put(bridge.transport_record,wire);bridge.output_sha256=route.raw_ref.sha256;
  route.transport_ref=put(route.transport_ref,bridge);
  const prepared=read(route.request_ref);
  try{validateRoutingReview({ledger:read(c.ledger_ref),supplied_answer_ids:[],turn:prepared.request.turn,routing:prepared,response:{}});original_validator_rejects=false;}
  catch{original_validator_rejects=true;}
 }
 c.routes[0]=put(c.routes[0],route);
 routing.push({arm,variant,original_validator_rejects,...compact(await historical(put(path,c)))});
}
reset();
const evaluationPath=resolve(O,'proof/verify-001/fixtures/case-J6GAHv/execution/records/000077-pair-result.json');
const evaluation=read(evaluationPath),saved=evaluation.rows.find(r=>r.arm==='candidate'&&r.repeat===1);
if(evaluation.execution_mode!=='simulation')throw new Error('Only the named synthetic fixture is permitted');
const syntheticPath=saved.conversation.record_ref;
const newEvaluation=conversationRef=>observeFinalReview({executionMode:'simulation',conversationRef,roots:[W],purpose:'new_evaluation',policyRef:evaluation.policy,planRef:evaluation.plan,permissionRef:evaluation.permission,sourceManifestRef:evaluation.source_manifest,currentControlProvider:()=>structuredClone(saved.observation.current_control.control)});
for(const variant of ['original','reversed_turns_after_failed_review','missing_terminal_f01','cancelled_terminal_state']){
 reset();const c=read(syntheticPath);
 if(variant==='reversed_turns_after_failed_review')c.turns.reverse();
 if(variant==='missing_terminal_f01')c.turns.pop();
 if(variant==='cancelled_terminal_state'){c.status='cancelled';c.terminal_reason='user_cancelled';}
 const observed=await newEvaluation(variant==='original'?descriptor(syntheticPath):put(syntheticPath,c));
 const last=read(c.turns.at(-1).outcome_ref),link=read(c.reviews.at(-1).artifact),run=read(link.run.artifact);
 terminal.push({variant,...compact(observed),last_f01_turn:last.input.turn_id,last_f01_state:last.state.effective_status,review_f01_turn:run.request_identity.turn_id,terminal_state:c.status,terminal_reason:c.terminal_reason,recorded_simulated_calls:saved.simulated_model_calls,rechecked_simulated_calls:observed.audit?.simulated_model_calls});
}
for(const context of ['saved_baseline','saved_candidate','synthetic_candidate']){
 reset();const path=context==='synthetic_candidate'?syntheticPath:d11(context==='saved_baseline'?'baseline':'candidate');
 const conversation=descriptor(path),c=read(path);let target;
 if(context==='saved_baseline')target=read(read(c.turns.at(-1).outcome_ref).semantic_review.artifact).validation_ref;
 else{const link=read(c.reviews.at(-1).artifact),run=read(link.run.artifact);target=read(run.semantic_review.ai.request_record).data_artifact;}
 lateTarget=resolve(target.record_ref);lateFlip=true;
 const observed=await(context==='synthetic_candidate'?newEvaluation(conversation):historical(conversation));
 const readsBeforeExplicitCheck=lateReads;let final_hash_recheck_rejects=false;
 try{readArtifact(target,{roots:[W]});}catch{final_hash_recheck_rejects=true;}
 barrier.push({context,target,...compact(observed),reads_before_explicit_recheck:readsBeforeExplicitCheck,final_hash_recheck_rejects,listed_in_final_evidence:[...observed.evidence,...observed.audit.evidence].some(ref=>ref.record_ref===target.record_ref)});
}
reset();
console.log(JSON.stringify({filesystem_writes:0,normal,routing,terminal,barrier},null,2));
```
<!-- END READ-ONLY REPRO -->

No implementation files, frozen proof contents or historical product records were modified by this review. Required fixes should be made in a separately frozen successor, retaining this failed review and the v01 proof.
