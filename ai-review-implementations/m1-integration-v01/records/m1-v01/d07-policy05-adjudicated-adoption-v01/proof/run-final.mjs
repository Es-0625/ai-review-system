import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {inspectProtection,descriptor,digest} from './protection.mjs';
const home=path.resolve(import.meta.dirname,'..'),dir=path.join(home,'proof/final-001');
const planPath=path.join(home,'fixed-suite-plan.json'),plan=JSON.parse(fs.readFileSync(planPath));
assert.equal(process.argv.length,2,'Fixed final suite accepts no overrides');
assert.equal(plan.expected_tests,27);assert.equal(plan.repetitions,1);assert.equal(plan.automatic_retry,false);
fs.mkdirSync(dir);
const write=(name,value,raw=false)=>fs.writeFileSync(path.join(dir,name),raw?value:JSON.stringify(value,null,2)+'\n',{flag:'wx'});
const snapshot=[];
for(const ref of plan.sources) {
  const source=path.join(home,ref.path),bytes=fs.readFileSync(source);
  assert.equal(digest(bytes),ref.sha256);assert.equal(bytes.length,ref.bytes);
  const destination=path.join(dir,'source-snapshot',ref.path);
  fs.mkdirSync(path.dirname(destination),{recursive:true});fs.writeFileSync(destination,bytes,{flag:'wx'});
  snapshot.push(descriptor(source));
}
write('source-snapshot.json',{files:snapshot});write('frozen-plan.json',plan);
const before=inspectProtection();write('preservation-before.json',before);assert.equal(before.status,'passed');
const args=['--test','--test-reporter=tap',path.join(home,'tests/adoption.test.mjs')];
const started=new Date().toISOString();
const child=spawnSync(process.execPath,args,{encoding:'utf8',maxBuffer:20*1024*1024});
write('stdout.tap',child.stdout??'',true);write('stderr.txt',child.stderr??'',true);
const launch={kind:'node_test_runner',executable:process.execPath,node_version:process.version,args,started_at:started,ended_at:new Date().toISOString(),
  exit_code:child.status,signal:child.signal,error:child.error?.message??null,normal_exit:child.status===0&&child.signal===null&&!child.error};
write('exit.json',launch);
const lines=(child.stdout??'').split(/\r?\n/),counts={},errors=[];
for(const key of ['tests','suites','pass','fail','cancelled','skipped','todo']) {
  const rows=lines.filter(l=>new RegExp(`^# ${key}(?:\\s|$)`).test(l));
  const match=rows.length===1&&new RegExp(`^# ${key} (0|[1-9][0-9]*)$`).exec(rows[0]);
  counts[key]=match?Number(match[1]):null;
}
if(lines.filter(l=>/^TAP version/.test(l)).join('|')!=='TAP version 13')errors.push('TAP header');
if(lines.filter(l=>/^1\.\./.test(l)).join('|')!==`1..${plan.expected_tests}`)errors.push('TAP plan');
const results=lines.filter(l=>/^(?:not )?ok(?:\s|$)/.test(l));
if(results.length!==plan.expected_tests)errors.push('Result count');
for(const [i,name] of plan.scenarios.entries())if(results[i]!==`ok ${i+1} - ${name}`)errors.push(`Failed/reordered/skipped scenario ${i+1}`);
if(counts.tests!==27||counts.pass!==27||['suites','fail','cancelled','skipped','todo'].some(k=>counts[k]!==0))errors.push('Incomplete counters');
if(!launch.normal_exit)errors.push('Real Node process did not exit normally');
if(child.stderr)errors.push('Unexpected stderr');
if(lines.some(l=>/^Bail out!/.test(l)))errors.push('TAP bailout');
const after=inspectProtection();write('preservation-after.json',after);
if(after.status!=='passed')errors.push('Protected source changed');
for(const ref of plan.sources)if(digest(fs.readFileSync(path.join(home,ref.path)))!==ref.sha256)errors.push(`Proof source changed: ${ref.path}`);
const summary={schema_version:'D07-ADJUDICATION-LOCAL-PROOF-0.1',status:errors.length?'failed':'passed',complete_fixed_suite:errors.length===0,
  launch,counts,scenario_count:plan.expected_tests,scenario_order_verified:!errors.some(e=>/scenario|Result/.test(e)),errors,
  source_unchanged:!errors.some(e=>e.startsWith('Proof source')),preservation:{before:before.status,after:after.status,files:after.files_checked,actual18_files:after.actual18_files},
  artifacts:{plan:descriptor(planPath),stdout:descriptor(path.join(dir,'stdout.tap')),stderr:descriptor(path.join(dir,'stderr.txt')),exit:descriptor(path.join(dir,'exit.json')),
    source_snapshot:descriptor(path.join(dir,'source-snapshot.json')),preservation_before:descriptor(path.join(dir,'preservation-before.json')),preservation_after:descriptor(path.join(dir,'preservation-after.json'))},
  actual_model_calls:0,auth_or_environment_probes:0,full156_preparations:0,full156_executions:0,
  production_adoption_created:false,synthetic_fixtures:'proof/synthetic-fixtures; test only; exclude from public selection',
  independent_accuracy_proof:false,original_trial_passed:false,M1_complete:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false};
write('summary.json',summary);
console.log(JSON.stringify({status:summary.status,counts,errors,preservation:summary.preservation}));
process.exitCode=summary.status==='passed'?0:1;
