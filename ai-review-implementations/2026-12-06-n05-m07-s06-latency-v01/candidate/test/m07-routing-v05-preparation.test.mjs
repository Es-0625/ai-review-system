import test from 'node:test';
import assert from 'node:assert/strict';
import {syncBuiltinESMExports} from 'node:module';
import {api,context,replaceExpected,read,directory,fs,join,ROOT} from './m07-routing-v05-fixtures.mjs';
for(const kind of ['missing','unreadable','changed bytes'])test('v05 pre-dispatch '+kind+' expected preserves source diagnostic in every private artifact',async()=>{
 const {runControllerV05}=await import('../controller-v05/runner.mjs'),c=await context(),original=fs.readFileSync;let calls=0,result;
 fs.readFileSync=function(file,...args){
  if(typeof file==='string'&&file===c.expectedRef.record_ref){if(kind==='changed bytes')return Buffer.from('{}\n');throw Object.assign(new Error('Authored pre-dispatch expected '+kind),{code:kind==='missing'?'ENOENT':'EACCES'});}
  return original.call(this,file,...args);
 };syncBuiltinESMExports();
 try{result=await runControllerV05({protocol:'m07-0.5',executionMode:'simulation',directory:directory(),transportFactory:()=>{calls++;throw new Error('Preflight must stop before transport creation');}});}finally{fs.readFileSync=original;syncBuiltinESMExports();}
 const status=kind==='changed bytes'?'failed':'unavailable',code=kind==='changed bytes'?'EXPECTED_BINDING_MISMATCH':'EXPECTED_UNAVAILABLE';
 assert.equal(calls,0);assert.equal(result.actual_model_calls,0);assert.equal(result.simulated_model_calls,0);assert.equal(result.preflight.status,status);assert.equal(result.report,null);assert.equal(result.report_markdown,null);assert.equal(result.rows.length,0);
 const d=result.preflight.diagnostics?.find(d=>d.code===code);assert.ok(d,'Structured preflight private preparation diagnostic is required');assert.equal(d.source_id,'D11-R1-B');assert.ok(d.actual);assert.equal(d.comparison_scope,'fixed_development_expectation');assert.equal(d.semantic_truth,'not_established_by_automatic_checks');
 assert.deepEqual(result.diagnostics,result.preflight.diagnostics);assert.deepEqual(read(result.preflight_record).diagnostics,result.diagnostics);assert.deepEqual(read(result.artifact).diagnostics,result.diagnostics);assert.ok(result.failure);const failure=read(result.failure);assert.deepEqual(failure.diagnostics,result.diagnostics);assert.equal(failure.preflight_status,status);assert.equal(failure.user_final,'not_run');assert.ok(failure.errors.length);
 const markdown=fs.readFileSync(result.failure_markdown.record_ref,'utf8');for(const token of [code,'D11-R1-B',d.actual,...result.preflight.errors])assert.ok(markdown.includes(token),token);
});
for(const kind of ['pending','audit contradiction'])test('v05 preparation gate preserves '+kind+' private inspection diagnostics without wrapping them away',async()=>{
 const file=join(ROOT,'candidate/controller-v05/preparation.mjs');assert.ok(fs.existsSync(file),'Missing private preparation diagnostic gate');
 const {requireExpectedPreparation}=await import('../controller-v05/preparation.mjs'),m=await api(),c=replaceExpected(await context(),{auditChange:a=>{if(kind==='pending')a.decisions[17].ai_review_status='pending';else a.decisions[17].after.target='transformation';}}),checked=m.inspectExpected(c);
 assert.equal(checked.status,kind==='pending'?'unavailable':'failed');
 assert.throws(()=>requireExpectedPreparation(c),error=>{assert.equal(error.status,checked.status);assert.deepEqual(error.diagnostics,checked.diagnostics);assert.deepEqual(error.preparation_errors,checked.errors);assert.equal(error.source_id,c.source_id);return true;});
});
