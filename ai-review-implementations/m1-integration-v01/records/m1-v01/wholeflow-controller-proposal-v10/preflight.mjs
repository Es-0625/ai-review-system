import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {candidateSnapshot} from '../../../candidate/evaluation/preflight.mjs';
import {inspectFrozen} from '../../../candidate/acceptance-v02/pipeline.mjs';
import {collectShard} from '../../../candidate/acceptance-v02/collect.mjs';
import {buildCommonReport,formalReportGate} from '../../../candidate/acceptance-v03/report.mjs';
import {readArtifact,sha256} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
const parse=p=>JSON.parse(readFileSync(p));
const read=(ref,roots)=>JSON.parse(readArtifact(ref,{roots}));
export function inspectFormalCore({root,planDirectory,runDirectory}){
 root=resolve(root);const plan=parse(join(planDirectory,'plan.json')),bindings=parse(join(planDirectory,'bindings.json'));
 const frozen={directory:planDirectory,plan,bindings},summary=parse(join(runDirectory,'summary.json')),proof=parse(join(runDirectory,'full-local-proof.json'));
 assert.equal(summary.status,'passed');assert.equal(summary.full_proof_issued,true);assert.equal(proof.schema_version,'N05-FULL-LOCAL-PROOF-0.3');
 assert.deepEqual(summary,Object.fromEntries(Object.entries(proof).filter(([k])=>!['schema_version','source','full_collected','full_common_report_ref','raw_files'].includes(k))));
 assert.equal(inspectFrozen(frozen).status,'passed');assert.equal(candidateSnapshot(join(root,'candidate')).sha256,bindings.candidate_sha256);
 const full=join(runDirectory,'full'),files=plan.files.map(r=>join(root,r.path));
 const collected=collectShard(full,{expectedBindings:bindings,expectedFiles:files,expectedPattern:null,expectedConcurrency:plan.profiles.full_file_concurrency,requireT01:true});
 assert.equal(collected.status,'passed');assert.deepEqual(collected,parse(join(full,'collected.json')));
 const common=buildCommonReport(full,collected,{scope:'formal_acceptance',policy:plan.execution_policy,expectedBindings:bindings});
 assert.ok(formalReportGate([common],bindings,plan.execution_policy,{expectedCount:1}));
 assert.equal(sha256(readFileSync(join(full,'collected.json'))),proof.full_collected.sha256);assert.equal(sha256(readFileSync(join(full,'common-report.json'))),proof.full_common_report_ref.sha256);
 return {status:'passed',candidate_sha256:bindings.candidate_sha256,summary,source:'recomputed_current_formal_core_proof'};
}
export function inspectSourceManifest(ref,roots){
 const m=read(ref,roots);assert.equal(m.schema_version,'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1');assert.ok(Array.isArray(m.files)&&m.files.length>0);
 assert.equal(new Set(m.files.map(f=>f.record_ref)).size,m.files.length);
 for(const f of m.files)readArtifact(f,{roots});
 return {status:'passed',sha256:ref.sha256,files:m.files.length};
}
export function inspectLocalChecks(ref,sourceManifest,roots){
 const v=read(ref,roots),manifest=read(sourceManifest,roots);assert.equal(v.schema_version,'M1-WHOLEFLOW-LOCAL-PROOF-0.1');assert.deepEqual(v.source_manifest,sourceManifest);
 const required=['conversation','accounting','dispatch','dispatch_factory','dispatch_coupling','controller','inspection','environment'];const covered=new Set();assert.deepEqual(v.checks.map(c=>c.role).sort(),required.sort());
 for(const c of v.checks){
  const summary=read(c.summary,roots),plan=read(c.plan,roots);assert.equal(summary.status,'passed');assert.equal(summary.exit_code,0);assert.equal(summary.source_unchanged,true);
  assert.ok(Number.isSafeInteger(summary.counts.tests)&&summary.counts.tests>0);assert.equal(summary.counts.skipped,0);assert.equal(summary.counts.todo,0);assert.equal(summary.counts.pass,summary.counts.tests);assert.equal(summary.counts.fail,0);assert.equal(summary.counts.cancelled,0);assert.equal(summary.actual_model_calls,0);
  assert.equal(plan.expected_tests,summary.counts.tests);assert.equal(plan.repetitions,1);assert.equal(plan.automatic_retry,false);
  assert.ok(Array.isArray(c.covered_sources)&&c.covered_sources.length>0);
  for(const binding of c.covered_sources){const f=manifest.files.find(f=>f.record_ref===binding.record_ref);assert.deepEqual(f,binding);readArtifact(binding,{roots});covered.add(binding.record_ref);assert.ok(Object.values(plan.source_sha256).includes(binding.sha256),'Check plan did not freeze this source');}
  assert.equal(summary.artifacts['plan.json'].sha256,c.plan.sha256);
  const raw=readArtifact(c.stdout,{roots});assert.equal(sha256(raw),summary.artifacts['stdout.tap'].sha256);
  const counts=Object.fromEntries(['tests','pass','fail','cancelled'].map(k=>{const matches=[...raw.toString('utf8').matchAll(new RegExp('^# '+k+' (\\d+)\\s*$','gm'))];assert.equal(matches.length,1);return [k,Number(matches[0][1])];}));
  for(const [k,n] of Object.entries(counts))assert.equal(summary.counts[k],n);
 }
 assert.ok(manifest.files.every(f=>covered.has(f.record_ref)),'Every frozen source needs a binding in an executed local check plan');
 return {status:'passed',checks:v.checks.length};
}
export function inspectPlan(ref,roots){
 const p=read(ref,roots);assert.equal(p.schema_version,'M1-WHOLEFLOW-EXECUTION-PLAN-0.1');assert.equal(p.automatic_retries,0);assert.equal(p.budget_mode,'record_only');assert.equal(p.whole_execution_deadline_ms,null);
 assert.equal(p.user_final,'not_run');assert.equal(p.approval_expanded,false);assert.equal(p.R3_B,'undetermined');
 assert.ok(Array.isArray(p.cases)&&p.cases.length>0&&new Set(p.cases.map(c=>c.case_id)).size===p.cases.length);
 assert.ok(Array.isArray(p.schedule)&&p.schedule.length>0);assert.equal(p.repetitions,3);
 const expected=[];for(let repeat=1;repeat<=3;repeat++)for(let i=0;i<p.cases.length;i++)for(const arm of ((repeat+i)%2?['candidate','baseline']:['baseline','candidate']))expected.push({case_id:p.cases[i].case_id,repeat,arm});
 assert.deepEqual(p.schedule.map(s=>({case_id:s.case_id,repeat:s.repeat,arm:s.arm})),expected,'Fixed repeat-major pair order changed');
 assert.equal(new Set(p.schedule.map(s=>s.slot_id)).size,p.schedule.length);
 for(const c of p.cases){readArtifact(c.data,{roots});if(c.kind==='equivalent_expression'){const approval=read(c.equivalence_confirmation,roots);assert.equal(approval.status,'confirmed');assert.equal(approval.case_sha256,c.data.sha256);assert.equal(approval.source_kind,'explicit_user_message');assert.equal(approval.scope,'expression_equivalence');assert.ok(Array.isArray(approval.approved_case_ids)&&approval.approved_case_ids.includes(c.case_id));assert.equal(approval.approval_expanded,false);assert.ok(typeof approval.confirmation_quote==='string'&&approval.confirmation_quote.trim()&&readArtifact(approval.user_message,{roots}).toString('utf8').includes(approval.confirmation_quote));}}
 return p;
}
export function currentControl(controlFile,{planRef,permissionRef,sourceManifestRef,roots}){
 const bytes=readFileSync(controlFile);assert.ok(bytes.length<=16384,'Control record is unexpectedly large');const c=JSON.parse(bytes);
 assert.equal(c.schema_version,'M1-WHOLEFLOW-CONTROL-0.1');assert.ok(['none','pause','cancel'].includes(c.action));assert.equal(typeof c.authorized,'boolean');
 assert.deepEqual(c.plan,planRef);assert.deepEqual(c.permission,permissionRef);assert.deepEqual(c.source_manifest,sourceManifestRef);
 readArtifact(planRef,{roots});readArtifact(permissionRef,{roots});readArtifact(sourceManifestRef,{roots});
 return c;
}
