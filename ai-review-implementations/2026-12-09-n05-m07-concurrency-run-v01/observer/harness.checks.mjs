// Run as `node observer/harness.checks.mjs`, NOT under node --test: the real
// synthetic CLI parents must not inherit NODE_TEST_CONTEXT from another runner.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {root,files,optional,fn} from './test-support.mjs';
const harness=await optional('synthetic-harness.mjs'),cli=await optional('cli.mjs'),fixtures=await optional('synthetic-fixtures.mjs');
await test('CLI defaults to read-only check and actual activation always rejects',()=>{assert.equal(fn(cli,'parseCommand')([]).command,'check');for(const args of [['run'],['compare'],['actual'],['local-selftest','--synthetic','true'],['local-selftest',files[0].absolute_path]])assert.throws(()=>fn(cli,'parseCommand')(args),/disabled|unsupported|argument|separate/i);});
await test('caller supplied synthetic labels and arbitrary file paths cannot grant launch authority',async()=>{for(const request of [{synthetic:true,files:files.map(f=>f.absolute_path)},{scenario:'actual'},{execPath:process.execPath},{root:path.join(root,'inputs/00-target')}])await assert.rejects(()=>fn(harness,'runLocalSelftest')(request),/unsupported|fixed|disabled|request|scope/i);assert.throws(()=>fn(fixtures,'validateLaunchConfig')({mode:'local_synthetic_only',synthetic:true,files:files.map(f=>({entry:f.absolute_path,role:f.role}))}),/synthetic|config|fixed|nonce/i);});
await test('inherited NODE_TEST_CONTEXT is refused without clearing or replacing it',async()=>{const had=Object.hasOwn(process.env,'NODE_TEST_CONTEXT'),previous=process.env.NODE_TEST_CONTEXT;process.env.NODE_TEST_CONTEXT='synthetic-test-guard';try{await assert.rejects(()=>fn(harness,'runLocalSelftest')(),/NODE_TEST_CONTEXT/);assert.equal(process.env.NODE_TEST_CONTEXT,'synthetic-test-guard');}finally{if(had)process.env.NODE_TEST_CONTEXT=previous;else delete process.env.NODE_TEST_CONTEXT;}});
await test('four real synthetic CLI parents yield exactly ABBA, 43 passed each, direct four-file lifecycle and zero providers',async()=>{
 const result=await fn(harness,'runLocalSelftest')();assert.equal(result.complete,true,JSON.stringify(result.state.cells));
 assert.equal(result.actual_comparison_cells,0);assert.equal(result.actual_product_tests,0);assert.equal(result.provider_calls,0);assert.equal(result.synthetic_workers,104);
 assert.deepEqual(result.state.cells.map(c=>c.arm),['A','B','B','A']);assert.equal(result.cells.length,4);assert.equal(result.precheck_failures.length,0);
 assert.equal(result.clock.complete,true);assert.equal(result.clock.exit.code,0);assert.equal(result.clock.close.code,0);assert.equal(result.final_protection_complete,true);
 const selected=result.cells[0].files;
 for(const cell of result.cells){
  assert.deepEqual(cell.files,selected);assert.equal(cell.tap.passed,43);assert.equal(cell.audit.can_continue,true,JSON.stringify(cell.audit));
  assert.equal(cell.lifecycle.file_lifetimes.length,4);assert.equal(new Set(cell.lifecycle.file_lifetimes.map(f=>f.pid)).size,4);assert.equal(cell.lifecycle.events.filter(e=>e.event==='file.spawn').length,4);assert.ok(cell.lifecycle.file_lifetimes.every(f=>f.pid!==cell.lifecycle.outer.child_pid));
  assert.equal(cell.trace.scope,'target_file_only');assert.equal(cell.trace.strict.tests.length,26);
  assert.equal(cell.trace.target_containment.complete,true);assert.equal(cell.exposure.target_containment.complete,true);assert.equal(cell.trace.target_containment.target_lifetime.pid,cell.lifecycle.file_lifetimes.find(f=>f.role==='target').pid);
  assert.ok(cell.trace.worker_completion_order.length>=52);assert.ok(cell.trace.worker_completion_order.every(row=>row.within_owner_after_hook));
  assert.ok(cell.argv.includes('--report-on-fatalerror'));assert.ok(cell.argv.includes('--report-exclude-env'));assert.ok(cell.argv.includes(`--report-directory=${cell.native_reports.directory}`));
  assert.equal(cell.native_reports.complete,true);assert.equal(cell.native_reports.collection_status,'complete');assert.equal(cell.native_reports.report_observation,'no_report_observed');assert.deepEqual(cell.native_reports.files,[]);
  assert.equal(cell.protection_before.complete,true);assert.equal(cell.protection.complete,true);
  for(const file of ['outer/stdout.log','audit.json','native-report-inventory.json','protection-before.json','protection-after.json','fixtures-precheck.json','fixtures-postcheck.json'])assert.ok(fs.existsSync(path.join(cell.directory,file)));
 }
 assert.equal(new Set(result.cells.map(c=>c.native_reports.directory)).size,4);
 assert.deepEqual(result.state.cells.map(c=>c.exposure),['serial_isolated','concurrent_overlap_valid','concurrent_overlap_valid','serial_isolated']);
 for(const file of ['fixtures-before.json','fixtures-after.json','result.json'])assert.ok(fs.existsSync(path.join(result.directory,file)));
});
await test('real synthetic file exit7 remains failed with runner exit1 and all later cells not_run',async()=>{const result=await fn(harness,'runLocalSelftest')({scenario:'target_exit7'});assert.equal(result.complete,false);assert.equal(result.cells.length,1);const cell=result.cells[0];assert.equal(cell.lifecycle.outer.exit.code,1);assert.equal(cell.lifecycle.file_lifetimes.find(f=>f.role==='target').exit.code,7);assert.equal(cell.audit.execution_outcome,'failed');assert.equal(cell.audit.can_continue,false);assert.equal(cell.tap.file_wrappers[0].exit_code,7);assert.deepEqual(result.state.cells.slice(1).map(c=>c.status),['not_run','not_run','not_run']);assert.equal(result.provider_calls,0);assert.equal(result.actual_comparison_cells,0);assert.ok(fs.readFileSync(path.join(cell.directory,'outer/stdout.log'),'utf8').includes('not ok'));});
