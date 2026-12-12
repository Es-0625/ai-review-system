import fs from 'node:fs';import {join,resolve} from 'node:path';import assert from 'node:assert/strict';import {createHash} from 'node:crypto';
import {candidateSnapshot} from '../../candidate/evaluation/preflight.mjs';
import {readTrace} from '../phase-v01/trace-reader.mjs';
const HERE=import.meta.dirname,ROOT=resolve(HERE,'../..'),load=p=>JSON.parse(fs.readFileSync(p,'utf8')),put=(n,v)=>fs.writeFileSync(join(HERE,n),JSON.stringify(v,null,2)+'\n',{flag:'wx'});
const sha=b=>createHash('sha256').update(b).digest('hex');
const groups=['focused','unit','integration','storage'].map(g=>({group:g,...load(join(HERE,g+'-run-'+(g==='integration'?'02':'01')+'/summary.json'))}));
const code=candidateSnapshot();assert.ok(groups.every(g=>g.status==='passed_local_group'&&g.candidate_sha256===code.sha256&&g.candidate_sha256_after===code.sha256));assert.equal(groups.reduce((s,g)=>s+g.passed,0),77);
const traces=fs.readdirSync(join(HERE,'focused-run-01/traces')).filter(n=>n.endsWith('.jsonl')).map(name=>({name,...readTrace(join(HERE,'focused-run-01/traces',name))}));assert.ok(traces.every(t=>t.record_integrity==='passed'));
const events=traces.flatMap(t=>t.rows),creates=events.filter(r=>r.stage==='worker.created'),exits=events.filter(r=>r.stage==='worker.exit');const key=r=>r.pid+':'+r.meta.worker_thread_id;
const created=new Set(creates.map(key)),exited=new Set(exits.map(key));assert.equal(creates.length,created.size);assert.deepEqual([...created].sort(),[...exited].sort());
const base=join(ROOT,'records/live-connection-v01/latency-tests'),newDirs=[];
const copied=load(join(HERE,'copied-before.json')),inherited=new Set(copied.files.map(r=>r.path));
for(const d of fs.readdirSync(base,{withFileTypes:true}))if(d.isDirectory()){
 const dir=join(base,d.name);for(const f of fs.readdirSync(dir)){const rel='records/live-connection-v01/latency-tests/'+d.name+'/'+f;if(inherited.has(rel)||!f.endsWith('-track-fixture-cleanup.json'))continue;newDirs.push({file:rel,...load(join(ROOT,rel))});}
}
assert.equal(newDirs.length,11);assert.ok(newDirs.every(r=>r.worker_thread_id===-1&&r.monitor_aborted&&r.actual_model_calls===0));
const before=fs.readFileSync(join(HERE,'before-tests/candidate/test/m07-latency-track.test.mjs'),'utf8'),after=fs.readFileSync(join(ROOT,'candidate/test/m07-latency-track.test.mjs'),'utf8');
// The moved polling helper is separately checked for the same 10-second bound.
// Compare existing test assertions from the unchanged usage/test section only.
const assertions=s=>s.slice(s.indexOf('const usage=')).split(/\r?\n/).filter(l=>l.includes('assert.')).map(s=>s.trim());assert.deepEqual(assertions(before),assertions(after));assert.deepEqual(before.match(/timeout:\d+/g),after.match(/timeout:\d+/g));
assert.ok(before.includes('performance.now()-start<10000'));assert.ok(fs.readFileSync(join(ROOT,'candidate/test/support/track-fixture-v01.mjs'),'utf8').includes('periodicReady=state=>observe('));assert.ok(fs.readFileSync(join(ROOT,'candidate/test/m07-latency-test-lifecycle.mjs'),'utf8').includes('timeout=10000'));
const changed=load(join(HERE,'test-changes.json'));assert.ok(changed.changed_files.every(r=>sha(fs.readFileSync(join(ROOT,r.path)))===r.after_sha256));
const baseline=load(join(HERE,'baseline-before.json'));const baselineProduct=baseline.files.filter(r=>r.path.startsWith('candidate/'));
for(const r of baselineProduct)assert.equal(sha(fs.readFileSync(join(HERE,'baseline',r.path))),r.sha256);
put('candidate-code-lock.json',code);
const result={status:'passed',candidate_sha256:code.sha256,local_groups:groups,local_passed:77,new_boundary_tests:3,existing_track_tests:8,raw_assertion_lines_preserved:assertions(before).length,existing_track_deadlines_preserved:true,product_files_changed:0,worker_observation:{recorded_creates:creates.length,recorded_exits:exits.length,unmatched:[],coverage:'phaseMakeWorker-observed workers only; not every raw Worker constructor',track_fixture_cleanup_records:newDirs.length,all_track_workers_thread_id_minus_one:true,all_test_processes_exited_naturally:true,trace_streams:traces.map(t=>({file:t.name,integrity:t.record_integrity,coverage:t.coverage,open_spans:t.censored.length}))},private_baseline_candidate_files_unchanged:baselineProduct.length,full_suite:false,actual_model_calls:0,actual_environment_or_transport_probes:0,T02_rerun:false};put('local-analysis.json',result);console.log(JSON.stringify({status:result.status,passed:77,worker_creates:creates.length,worker_exits:exits.length,track_worker_cleanup_records:newDirs.length,candidate_sha256:code.sha256}));
