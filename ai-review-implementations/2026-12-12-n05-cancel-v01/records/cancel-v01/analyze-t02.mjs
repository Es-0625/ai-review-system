import fs from 'node:fs';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {readTrace} from '../phase-v01/trace-reader.mjs';
const HERE=import.meta.dirname,RUN=join(HERE,'t02-run-01'),load=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const summary=load(join(RUN,'summary.json')),bytes=fs.readFileSync(join(RUN,'detail.jsonl')),text=bytes.toString('utf8');
if(!text.endsWith('\n'))throw new Error('Incomplete aggregate tail');
const rows=text.trim().split('\n').map(JSON.parse),checks=[];function check(name,ok){checks.push({name,passed:!!ok});if(!ok)throw new Error(name);}
const streams=fs.readdirSync(join(RUN,'traces')).filter(n=>n.endsWith('.jsonl')).map(n=>({name:n,...readTrace(join(RUN,'traces',n))}));
check('all_phase_streams_valid',streams.every(s=>s.record_integrity==='passed'));
const main=streams.filter(s=>s.rows[0]?.main_thread);check('one_main_stream',main.length===1);
const phase=main[0],reads=phase.closed.filter(s=>s.test_id==='T02'&&s.stage==='evidence.read_batch');
check('root_count_matches_observed_reads',rows.length===reads.length&&rows.length>0);
for(let i=0;i<rows.length;i++){
 const r=rows[i],p=reads[i];
 check('root_'+i+'_identity',r.schema_version==='N05-EVIDENCE-DETAIL-0.1'&&r.sequence===i+1&&r.case_id==='T02'&&r.pid===p.pid&&r.thread_id===p.thread_id&&r.stage==='evidence.read_batch'&&r.clock==='performance.now:per_thread');
 check('root_'+i+'_coverage',!r.async_unsupported&&r.previous_trace_errors===0&&r.status==='returned');
 check('root_'+i+'_phase_containment',r.start_ms>=p.start_ms&&r.end_ms<=p.end_ms);
 check('root_'+i+'_arithmetic',r.end_ms>=r.start_ms&&Math.abs(r.end_ms-r.start_ms-r.duration_ms)<1e-6&&Math.abs(r.duration_ms-r.root_observed_children_ms-r.root_unattributed_ms)<1e-6&&Math.abs(r.duration_ms-r.root_unattributed_ms-r.stages.reduce((n,s)=>n+s.exclusive_ms,0))<.001);
 check('root_'+i+'_stage_arithmetic',r.stages.every(s=>Number.isSafeInteger(s.calls)&&s.calls>0&&s.threw>=0&&s.threw<=s.calls&&s.exclusive_ms>=0&&Math.abs(s.inclusive_ms-s.observed_children_ms-s.exclusive_ms)<.001));
}
const stageMap=new Map();for(const r of rows)for(const s of r.stages){const a=stageMap.get(s.stage)??{stage:s.stage,calls:0,threw:0,inclusive_ms:0,exclusive_ms:0,max_ms:0};for(const key of ['calls','threw','inclusive_ms','exclusive_ms'])a[key]+=s[key];a.max_ms=Math.max(a.max_ms,s.max_ms);stageMap.set(s.stage,a);}
const aggregate=[...stageMap.values()].sort((a,b)=>b.exclusive_ms-a.exclusive_ms),rootMs=rows.reduce((n,r)=>n+r.duration_ms,0);
check('sum_exclusive_is_root_duration_less_unattributed',Math.abs(rootMs-rows.reduce((n,r)=>n+r.root_unattributed_ms,0)-aggregate.reduce((n,s)=>n+s.exclusive_ms,0))<.001);
check('same_diagnostic_code',summary.candidate_sha256===summary.candidate_sha256_after);
check('no_observer_write_errors',!fs.readFileSync(join(RUN,'raw.stderr.txt'),'utf8').includes('N05_DETAIL_WRITE_FAILED'));
const rootRows=phase.rows.filter(r=>r.test_id==='T02'),enter=rootRows.find(r=>r.stage==='test.enter'),abort=rootRows.find(r=>r.stage==='test.signal_abort'),created=rootRows.filter(r=>r.stage==='worker.created'),exited=rootRows.filter(r=>r.stage==='worker.exit'),cleanup=phase.closed.find(r=>r.test_id==='T02'&&r.stage==='test.cleanup');
const result={schema_version:'N05-T02-DETAIL-ANALYSIS-0.1',status:'analyzed',measurement_status:summary.status,test_status:summary.test_status,test_counts:{passed:summary.passed,failed:summary.failed,cancelled:summary.cancelled},original_test_timeout_ms:45000,root_reads:rows.length,root_inclusive_ms:rootMs,outer_phase_read_ms:reads.reduce((n,r)=>n+r.duration_ms,0),detail_file_sha256:createHash('sha256').update(bytes).digest('hex'),roots:rows.map(r=>({sequence:r.sequence,status:r.status,duration_ms:r.duration_ms,unattributed_ms:r.root_unattributed_ms,stages:r.stages})),aggregate_stages:aggregate,phase_streams:streams.map(s=>({file:s.name,record_integrity:s.record_integrity,coverage:s.coverage,censored:s.censored.length,main_thread:s.rows[0]?.main_thread})),cancellation:{signal_after_enter_ms:abort?abort.t_ms-enter.t_ms:null,nominal_lag_ms:abort?abort.t_ms-enter.t_ms-45000:null,abort_to_cleanup_end_ms:abort&&cleanup?cleanup.end_ms-abort.t_ms:null,workers_created:created.length,worker_exits_observed:exited.length,workers_created_after_signal:abort?created.filter(r=>r.t_ms>abort.t_ms).length:null,workers_without_internal_trace:created.filter(r=>!streams.some(s=>s.rows[0]?.pid===r.pid&&s.rows[0]?.thread_id===r.meta.worker_thread_id)).length},checks,actual_model_calls:0,actual_environment_or_transport_probes:0,full_suite:false,limits:['Inclusive timings nest; exclusive removes observed synchronous child durations only, not all overhead.','These are elapsed wall times, not CPU or physical disk I/O time. Path checks include unseparated realpath/stat and runtime overhead.','Only completed synchronous readBatch calls are aggregated. Each retains fresh original checks; no cache or count reduction is implemented.','Only functions using shared artifacts helpers are counted as path/read/hash; direct filesystem use elsewhere remains in its parent.','One instrumented T02 run cannot estimate a performance improvement or recurrence rate.','Timer delivery can lag a nominal deadline while synchronous code runs; already-aborted admission differs from an overdue undelivered timer.','The selected legacy controller-v05/meaning0.5 path tests shared controller mechanics; it is not an actual meaning0.8 evaluation.']};
fs.writeFileSync(join(HERE,'t02-analysis.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
const sec=n=>(n/1000).toFixed(3),md=['# T02 근거 재검사 내부 계측','', '**M1 미완료 · N05-P3 · 실제 모델 호출0 · 계측1회.**','','포함 시간은 중첩되므로 합산하지 않는다. 관찰 자식 제외 시간의 합은 전체 근거 읽기 시간에서 루트 미계측 잔여를 뺀 값과 대조했다.','', '| 단계 | 호출 수 | 포함 누계(초) | 관찰 자식 제외(초) | 최대(초) |','|---|---:|---:|---:|---:|'];
for(const s of aggregate)md.push('| '+[s.stage,s.calls,sec(s.inclusive_ms),sec(s.exclusive_ms),sec(s.max_ms)].join(' | ')+' |');
md.push('','근거 읽기 '+rows.length+'회, 내부 포함 누계 '+sec(rootMs)+'초. 검사 판정: 통과'+summary.passed+'·실패'+summary.failed+'·취소'+summary.cancelled+'.','',...result.limits.map(s=>'- '+s),'');fs.writeFileSync(join(HERE,'t02-detail-table.md'),md.join('\n'),{flag:'wx'});
console.log(JSON.stringify({status:result.status,test_counts:result.test_counts,reads:rows.length,root_seconds:rootMs/1000,top:aggregate.slice(0,6),cancellation:result.cancellation,checks:checks.length}));
