import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {syncBuiltinESMExports} from 'node:module';
import {ROOT,IDS,read,directory,put,api,context,fs,join,jsonBytes} from './m07-routing-v05-fixtures.mjs';
async function run(id='D11-R1-B',change=()=>{},bytes=null){
 const m=await api(['workflow','report','contracts']),a=(await context(id)).assessment;change(a);const answer=bytes??Buffer.from(' '+JSON.stringify(a,null,1)+'\r\n'),dir=directory(),answerRef=put(answer);
 return {m,a,answer,dir,result:m.runLocalV05({sourceId:id,answerFile:answerRef.record_ref,directory:dir})};
}
const good=r=>assert.equal(r.status,'passed',JSON.stringify(r.errors??r));
const blocked=r=>{assert.equal(r.record,null);assert.equal(r.report,null);assert.equal(r.report_markdown,null);assert.equal(r.actual_model_calls,0);assert.equal(r.attempts,1);assert.ok(r.raw_response);assert.ok(r.validation);assert.ok(r.failure);};
test('T16 v05 excluded candidates remain fully visible with binding constraints',async()=>{
 const {result:r,m,answer}=await run();good(r);assert.deepEqual(fs.readFileSync(r.raw_response.record_ref),answer);const report=read(r.report),md=fs.readFileSync(r.report_markdown.record_ref,'utf8'),c=await context();
 for(const d of c.expected.decisions.filter(d=>d.route==='excluded')){const candidate=c.catalog.candidates.find(c=>c.candidate_id===d.candidate_id),actual=report.assessment.other_review.decisions.find(x=>x.candidate_id===d.candidate_id);assert.ok(md.includes(candidate.statement));assert.ok(md.includes(actual.reason));for(const q of candidate.evidence)assert.ok(md.includes(q.quote));}
 assert.match(md,/constraints remain binding/i);assert.equal(report.user_final,'not_run');assert.equal(report.m07_user_final,'not_run');good(m.validateReport(report,md));
 assert.equal(m.validateReport(report,md.replace(c.catalog.candidates[28].statement,'')).status,'failed');
});
test('T21 v05 target diagnostics survive local validation failure JSON and Markdown exactly',async()=>{
 const {result:r}=await run('D11-R1-B',a=>{for(const id of ['OC-0018','OC-0024'])a.other_review.decisions.find(d=>d.candidate_id===id).target='transformation';});assert.equal(r.status,'failed');blocked(r);
 const v=read(r.validation),f=read(r.failure),ds=v.policy_coverage.diagnostics;assert.equal(ds.length,2);assert.deepEqual(f.policy_coverage.diagnostics,ds);assert.deepEqual(f.diagnostics,ds);assert.ok(r.failure_markdown);const md=fs.readFileSync(r.failure_markdown.record_ref,'utf8');
 for(const d of ds){for(const token of [d.code,d.source_id,d.candidate_id,d.field,d.expected,d.actual,...d.rule_ids,d.comparison_scope,d.semantic_truth,...d.source_evidence.map(e=>e.quote)])assert.ok(md.includes(token),token);}
 assert.equal(f.user_final,'not_run');assert.equal(f.source_kind,'authored_synthetic_answer');assert.equal(f.actual_model_calls,0);
});
test('T21 v05 safe failure retains diagnostics even when validation persistence fails',async()=>{
 const m=await api(['workflow']),c=await context();c.assessment.other_review.decisions[17].target='transformation';const out=directory(),answer=put(c.assessment),original=fs.writeFileSync;let r;
 fs.writeFileSync=function(path,...args){if(typeof path==='string'&&path.startsWith(out)&&path.endsWith('-v05-validation.json'))throw Object.assign(new Error('Authored validation-storage failure'),{code:'EIO'});return original.call(this,path,...args);};syncBuiltinESMExports();
 try{r=m.runLocalV05({sourceId:'D11-R1-B',answerFile:answer.record_ref,directory:out});}finally{fs.writeFileSync=original;syncBuiltinESMExports();}
 assert.equal(r.status,'failed','Known mismatch cannot become unavailable due to later storage failure');assert.equal(r.validation,null);assert.ok(r.raw_response);assert.ok(r.failure);assert.equal(read(r.failure).diagnostics[0].candidate_id,'OC-0018');assert.ok(read(r.failure).validation_persistence_error);assert.equal(r.report,null);
});
test('T14 v05 raw is saved before missing subject dependency and no adoption follows',async()=>{
 const m=await api(['workflow']),bytes=Buffer.from('{"authored":"raw before missing subject"}\r\n'),a=put(bytes),r=m.runLocalV05({sourceId:'D11-NONEXISTENT',answerFile:a.record_ref,directory:directory()});assert.equal(r.status,'failed');blocked(r);assert.deepEqual(fs.readFileSync(r.raw_response.record_ref),bytes);
});
test('T12 v05 malformed raw is preserved with failed diagnostics',async()=>{const bytes=Buffer.from('{"schema_version":"x","schema_version":"y"}\r\n'),{result:r}=await run('D11-R1-B',()=>{},bytes);assert.equal(r.status,'failed');blocked(r);assert.deepEqual(fs.readFileSync(r.raw_response.record_ref),bytes);});
test('T14 v05 catalog gaps remain unavailable in validation failure and no report',async()=>{const c=await context(),{result:r}=await run('D11-R1-B',a=>a.other_review.catalog_gaps.push({statement:'Authored gap',reason:'Review required',evidence:c.catalog.candidates[0].evidence}));assert.equal(r.status,'unavailable');blocked(r);assert.equal(read(r.failure).catalog_gaps.length,1);});
test('T17 v05 local CLI rejects live probe and expectation injection',async()=>{
 await api(['workflow']);const file=join(ROOT,'candidate/scripts/m07-routing-v05-local.mjs');assert.ok(fs.existsSync(file));
 for(const args of [[],['--live'],['--probe'],['--source','D11-R1-B','--answer','a','--directory','b','--expected','x']]){const p=spawnSync(process.execPath,[file,...args],{cwd:ROOT,encoding:'utf8'});assert.equal(p.status,2,p.stderr);}
});
