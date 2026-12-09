import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {observeChild} from './legacy/diagnostic-observer.mjs';
import {verifyPreparation} from './protection.mjs';
import {initialState,beginCell,finishCell} from './sequence.mjs';
import {TASK_ROOT,fixtureSource,fixtureDescriptors,validateLaunchConfig,verifyFixtureInventory} from './synthetic-fixtures.mjs';
import {writeJSON,readJSON,stable} from './io.mjs';
import {calibrateClock} from './clock-check.mjs';
import {auditTap} from './tap-audit.mjs';
import {auditLifecycle} from './lifecycle-audit.mjs';
import {auditTargetTrace} from './target-trace.mjs';
import {auditExposure} from './exposure.mjs';
import {auditCell} from './cell-audit.mjs';
import {nativeReportArgs,collectNativeReports} from './native-reports.mjs';
import {createProtectionTracker} from './protection-tracker.mjs';
import {inspectFixtureInventory,recordPrecheckFailure} from './precheck.mjs';
export async function runLocalSelftest(options={}){
 if(Object.keys(options).some(k=>k!=='scenario')||!['normal','target_exit7'].includes(options.scenario??'normal'))throw new Error('Unsupported request: only fixed internally authored synthetic scenarios are allowed');
 if(process.env.NODE_TEST_CONTEXT!==undefined)throw new Error('NODE_TEST_CONTEXT is inherited: refuse nested runner; invoke standalone local-selftest without clearing the guard');
 if(process.env.NODE_OPTIONS)throw new Error('Inherited NODE_OPTIONS is unsupported for fixed synthetic execution');
 const scenario=options.scenario??'normal',preparation=verifyPreparation(TASK_ROOT);if(!preparation.complete)throw new Error('Preparation blocked before spawn: '+JSON.stringify(preparation.issues));
 const directory=path.join(TASK_ROOT,'records','local-synthetic-'+crypto.randomUUID());fs.mkdirSync(directory);
 const nonce=crypto.randomUUID(),fixture_directory=path.join(directory,'fixtures');fs.mkdirSync(fixture_directory);
 const descriptors=fixtureDescriptors(fixture_directory,preparation.plan);
 for(const file of descriptors){fs.mkdirSync(path.dirname(file.entry),{recursive:true});fs.writeFileSync(file.entry,fixtureSource(file.id),{flag:'wx'});}
 const fixtureBefore=verifyFixtureInventory(descriptors);writeJSON(path.join(directory,'fixtures-before.json'),fixtureBefore);writeJSON(path.join(directory,'protection-before.json'),preparation);writeJSON(path.join(directory,'run-plan.json'),{synthetic_only:true,scenario,nonce,plan:preparation.plan,actual_cells:preparation.plan.schedule.map(c=>({...c,status:'not_run'})),future_actual_target_tracer:preparation.target_tracer,actual_execution_disabled:true});
 let state=initialState(preparation.plan);writeJSON(path.join(directory,'state-000.json'),state);
 fs.mkdirSync(path.join(directory,'cells'));for(const cell of preparation.plan.schedule){const dir=path.join(directory,'cells',cell.cell_id);fs.mkdirSync(dir);writeJSON(path.join(dir,'planned.json'),{...cell,synthetic_only:true,actual_execution:'not_run'});}
 const protectionTracker=createProtectionTracker(TASK_ROOT,preparation),clock=await calibrateClock(directory,nonce),cells=[],precheck_failures=[];let synthetic_workers=0;
 if(!clock.complete){const blocked=recordPrecheckFailure({directory,state,cellId:preparation.plan.schedule[0].cell_id,checks:{clock}});state=blocked.state;precheck_failures.push({record_path:blocked.record_path,...blocked.record});}
 if(clock.complete)for(const cell of preparation.plan.schedule){
  if(state.cells.some(c=>c.status==='closed'&&!c.can_continue))break;
  const before=protectionTracker.captureBefore(cell.cell_id),fixturesPrecheck=inspectFixtureInventory(descriptors,fixtureBefore);writeJSON(path.join(directory,'cells',cell.cell_id,'protection-before.json'),before);writeJSON(path.join(directory,'cells',cell.cell_id,'fixtures-precheck.json'),fixturesPrecheck);
  if(!before.complete||!fixturesPrecheck.complete){const blocked=recordPrecheckFailure({directory,state,cellId:cell.cell_id,checks:{protection:before,fixtures:fixturesPrecheck}});state=blocked.state;precheck_failures.push({record_path:blocked.record_path,...blocked.record});break;}
  state=beginCell(state,cell.cell_id);writeJSON(path.join(directory,`state-${String(state.revision).padStart(3,'0')}.json`),state);
  const cellDirectory=path.join(directory,'cells',cell.cell_id),trace_directory=path.join(cellDirectory,'target-trace'),barrier_directory=path.join(cellDirectory,'synthetic-barriers'),native_report_directory=path.join(cellDirectory,'native-reports');fs.mkdirSync(trace_directory);fs.mkdirSync(barrier_directory);fs.mkdirSync(native_report_directory);
  const cellNonce=crypto.randomUUID(),config={kind:'internally_authored_local_synthetic',task_root:TASK_ROOT,run_directory:directory,fixture_directory,cell_directory:cellDirectory,trace_directory,barrier_directory,native_report_directory,nonce:cellNonce,scenario,cell,files:descriptors,observer_pid:process.pid};validateLaunchConfig(config);
  const configPath=path.join(cellDirectory,'synthetic-config.json');writeJSON(configPath,config);
  const argv=[...nativeReportArgs(native_report_directory),'--require',path.join(import.meta.dirname,'parent-preload.cjs'),'--test','--test-reporter=tap',`--test-concurrency=${cell.file_concurrency}`,...descriptors.map(f=>f.entry)];
  const outer=await observeChild({directory:path.join(cellDirectory,'outer'),cwd:TASK_ROOT,argv,env:{...process.env,M07_COMPARISON_OBSERVER_CONFIG:configPath}});
  let events=[],eventReadError=null;try{const text=fs.readFileSync(path.join(cellDirectory,'file-events.jsonl'),'utf8');if(!text.endsWith('\n'))throw new Error('Unterminated parent event JSONL');events=text.trimEnd().split('\n').map(line=>JSON.parse(line));}catch(error){eventReadError=error.message;}
  const lifecycle=auditLifecycle({outer,events,files:descriptors.map(f=>({...f,absolute_path:f.entry})),nonce:cellNonce});if(eventReadError){lifecycle.complete=false;lifecycle.issues.push({code:'PARENT_EVENT_READ_ERROR',message:eventReadError});}
  const tap=auditTap(fs.readFileSync(path.join(cellDirectory,'outer/stdout.log'),'utf8'),preparation.expected_names,descriptors.map(f=>f.entry));
  let targetIdentity=null;try{targetIdentity=readJSON(path.join(cellDirectory,'target-identity.json'));}catch{/* Missing identity is independently blocked by the trace audit. */}
  const target=lifecycle.file_lifetimes.find(f=>f.role==='target'),trace=auditTargetTrace({directory:trace_directory,expectedNames:descriptors.find(f=>f.role==='target').expected_names,targetPid:target?.pid,runnerPid:outer.child_pid,identity:targetIdentity,expectedNonce:cellNonce,expectedEntry:target?.entry,targetLifetime:target});
  const exposure=auditExposure({arm:cell.arm,windows:trace.windows,peers:lifecycle.file_lifetimes.filter(f=>f.role==='peer'),clock,target});
  const protection=protectionTracker.captureAfter(cell.cell_id);writeJSON(path.join(cellDirectory,'protection-after.json'),protection);if(protection.complete)protectionTracker.accept(protection);const fixturesPostcheck=inspectFixtureInventory(descriptors,fixtureBefore);writeJSON(path.join(cellDirectory,'fixtures-postcheck.json'),fixturesPostcheck);if(!fixturesPostcheck.complete){protection.complete=false;protection.issues.push(...fixturesPostcheck.issues);}
  const native_reports=collectNativeReports({directory:native_report_directory,argv});writeJSON(path.join(cellDirectory,'native-report-inventory.json'),native_reports);
  const audit=auditCell({started:true,tap,lifecycle,trace,clock,exposure,protection,native_reports,provider_calls:0,closed:Boolean(outer.close)&&lifecycle.closed});
  const detail={synthetic_only:true,directory:cellDirectory,cell,files:descriptors.map(f=>f.entry),argv,tap,lifecycle,trace,clock,exposure,protection_before:before,protection,native_reports,audit,provider_calls:0,provider_evidence:'Fixed authored synthetic sources import only audited local observer modules and Node built-ins; no provider transport exists.'};writeJSON(path.join(cellDirectory,'audit.json'),detail);cells.push(detail);synthetic_workers+=trace.strict.workers.length;
  state=finishCell(state,cell.cell_id,audit);writeJSON(path.join(directory,`state-${String(state.revision).padStart(3,'0')}.json`),state);if(!audit.can_continue)break;
 }
 const after=protectionTracker.captureFinal(),fixturesFinal=inspectFixtureInventory(descriptors,fixtureBefore);writeJSON(path.join(directory,'protection-after.json'),after);writeJSON(path.join(directory,'fixtures-after.json'),fixturesFinal.actual);writeJSON(path.join(directory,'fixtures-final-check.json'),fixturesFinal);
 const result={schema_version:'M07-LOCAL-SYNTHETIC-RESULT-0.1',synthetic_only:true,authority:false,product_test_proof:false,directory,scenario,complete:precheck_failures.length===0&&cells.length===4&&cells.every(c=>c.audit.can_continue)&&after.complete&&fixturesFinal.complete,state,cells,clock,precheck_failures,final_protection_complete:after.complete,final_fixture_check:fixturesFinal,synthetic_workers,actual_product_workers:0,actual_product_tests:0,actual_comparison_cells:0,provider_calls:0,genuine_probe_calls:0,model_calls:0,retries:0};writeJSON(path.join(directory,'result.json'),result);return result;
}
