// Read-only analysis of the single fixed run. Test verdicts come from TAP, never spans.
import fs from 'node:fs';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {readTrace,intervalUnion} from './trace-reader.mjs';
const HERE=import.meta.dirname,RUN=join(HERE,'fixed-run-v01');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const summary=read(join(RUN,'summary.json')),selection=read(join(HERE,'fixed-selection.json'));
const tap=fs.readFileSync(join(RUN,'raw.tap'),'utf8');
const sha=b=>createHash('sha256').update(b).digest('hex');
const streams=fs.readdirSync(join(RUN,'traces')).filter(n=>n.endsWith('.jsonl')).sort().map(name=>{
 const file=join(RUN,'traces',name),bytes=fs.readFileSync(file),trace=readTrace(file);
 return {name,sha256:sha(bytes),bytes:bytes.length,...trace};
});
function parseCase(name){
 const lines=tap.split('\n'),index=lines.findIndex(l=>/^\s*(?:not )?ok \d+ - /.test(l)&&l.replace(/^\s*(?:not )?ok \d+ - /,'')===name);
 if(index<0)throw new Error('Missing fixed TAP result');
 let end=index+1;while(end<lines.length&&!/^# Subtest:|^(?:not )?ok \d+ - |^1\.\./.test(lines[end]))end++;
 const block=lines.slice(index,end).join('\n'),ok=!lines[index].startsWith('not ');
 const failure=block.match(/failureType: '([^']+)'/)?.[1]??null;
 const duration=Number(block.match(/duration_ms: ([\d.]+)/)?.[1]);
 if(!Number.isFinite(duration))throw new Error('Missing TAP duration');
 return {status:ok?'passed':failure==='testTimeoutFailure'?'cancelled_timeout':'failed',failure_type:failure,duration_ms:duration};
}
function aggregate(spans,censored){
 const stages=[...new Set([...spans,...censored].map(s=>s.stage))].sort();
 return stages.map(stage=>{
  const closed=spans.filter(s=>s.stage===stage),open=censored.filter(s=>s.stage===stage);
  const exclusive=closed.map(s=>{
   const children=spans.filter(c=>c.parent_id===s.span_id).map(c=>[Math.max(s.start_ms,c.start_ms),Math.min(s.end_ms,c.end_ms)]).filter(([a,b])=>b>=a);
   // Unknown child end cannot be treated as zero or a complete exclusive duration.
   const unknownChild=censored.some(c=>c.parent_id===s.span_id&&c.start_ms<s.end_ms);
   return unknownChild?null:Math.max(0,s.duration_ms-intervalUnion(children));
  });
  return {stage,completed_count:closed.length,censored_count:open.length,inclusive_sum_ms:closed.reduce((n,s)=>n+s.duration_ms,0),min_ms:closed.length?Math.min(...closed.map(s=>s.duration_ms)):null,max_ms:closed.length?Math.max(...closed.map(s=>s.duration_ms)):null,exclusive_observed_sum_ms:exclusive.some(x=>x===null)?null:exclusive.reduce((a,b)=>a+b,0),outcomes:closed.reduce((m,s)=>(m[s.status]=(m[s.status]??0)+1,m),{})};
 });
}
const cases=selection.cases.map(spec=>{
 const mainStreams=streams.filter(s=>s.rows[0]?.main_thread&&s.rows.some(r=>r.test_id===spec.case_id&&r.stage==='test.enter'));
 if(mainStreams.length!==1)throw new Error('Expected one main thread for '+spec.case_id);
 const stream=mainStreams[0],rows=stream.rows.filter(r=>r.test_id===spec.case_id),closed=stream.closed.filter(r=>r.test_id===spec.case_id),open=stream.censored.filter(r=>r.test_id===spec.case_id),enter=rows.find(r=>r.stage==='test.enter');
 const verdict=parseCase(spec.name),aborts=rows.filter(r=>r.stage==='test.signal_abort'),abort=verdict.status==='cancelled_timeout'?aborts[0]??null:null;
 const workers=streams.filter(s=>!s.rows[0]?.main_thread&&s.rows.some(r=>r.test_id===spec.case_id));
 const workerClosed=workers.flatMap(s=>s.closed.filter(r=>r.test_id===spec.case_id)),workerOpen=workers.flatMap(s=>s.censored.filter(r=>r.test_id===spec.case_id));
 const nominal=enter.t_ms+spec.timeout_ms;
 const timeline=closed.filter(s=>['fixture.isolated_total','fixture.create','fixture.synthetic_probe','preparation.inspect','evidence.read_batch','monitor.gate','worker.terminate','test.cleanup','test.body','runner.batch'].includes(s.stage)).map(s=>({stage:s.stage,start_after_enter_ms:s.start_ms-enter.t_ms,end_after_enter_ms:s.end_ms-enter.t_ms,duration_ms:s.duration_ms,status:s.status,parent_id:s.parent_id}));
 const at=moment=>[...closed.filter(s=>s.start_ms<=moment&&s.end_ms>=moment),...open.filter(s=>s.start_ms<=moment)].map(s=>({stage:s.stage,span_id:s.span_id,start_after_enter_ms:s.start_ms-enter.t_ms,end_observed:'end_ms' in s}));
 const cleanup=closed.filter(s=>s.stage==='test.cleanup');
 const created=rows.filter(r=>r.stage==='worker.created'),exits=rows.filter(r=>r.stage==='worker.exit');
 return {...spec,verdict,main_trace:stream.name,main_coverage:stream.coverage,worker_trace_count:workers.length,worker_partial_streams:workers.filter(s=>s.coverage==='partial').length,main_stages:aggregate(closed,open),worker_stages:aggregate(workerClosed,workerOpen),main_timeline:timeline,timeout_observation:{nominal_deadline_after_enter_ms:spec.timeout_ms,nominal_deadline_is_estimate:true,signal_observed:!!abort,signal_after_enter_ms:abort?abort.t_ms-enter.t_ms:null,signal_lag_from_nominal_ms:abort?abort.t_ms-nominal:null,active_at_nominal_deadline:verdict.status==='cancelled_timeout'?at(nominal):[],active_at_abort:abort?at(abort.t_ms):[]},cleanup_observation:{observed_count:cleanup.length,completed_ms:cleanup.map(s=>s.duration_ms),outcomes:cleanup.map(s=>s.status),abort_to_cleanup_end_ms:abort&&cleanup.length?Math.max(...cleanup.map(s=>s.end_ms))-abort.t_ms:null,registered_resources:rows.filter(r=>r.stage==='cleanup.register').length,workers_created:created.length,workers_exit_observed:exits.length,workers_missing_exit:created.filter(c=>!exits.some(e=>e.meta.worker_thread_id===c.meta.worker_thread_id)).map(c=>c.meta.worker_thread_id),worker_exits:exits.map(r=>({thread_id:r.meta.worker_thread_id,exit_code:r.meta.exit_code,after_enter_ms:r.t_ms-enter.t_ms,after_abort_ms:abort?r.t_ms-abort.t_ms:null}))},censored:[...open,...workerOpen].map(s=>({stage:s.stage,pid:s.pid,thread_id:s.thread_id,span_id:s.span_id,completed_duration_ms:null}))};
});
const integrityErrors=streams.flatMap(s=>s.errors.map(e=>({trace:s.name,error:e})));
const result={schema_version:'N05-PHASE-ANALYSIS-0.1',status:integrityErrors.length?'trace_integrity_failed':'analyzed',measurement_status:summary.status,test_status:summary.test_status,counts:{selected:cases.length,passed:cases.filter(c=>c.verdict.status==='passed').length,cancelled:cases.filter(c=>c.verdict.status==='cancelled_timeout').length,failed:cases.filter(c=>c.verdict.status==='failed').length},traces:{count:streams.length,record_integrity:integrityErrors.length?'failed':'passed',complete:streams.filter(s=>s.coverage==='complete').length,partial:streams.filter(s=>s.coverage==='partial').length,main_complete:streams.filter(s=>s.rows[0]?.main_thread&&s.coverage==='complete').length,main_partial:streams.filter(s=>s.rows[0]?.main_thread&&s.coverage==='partial').length,errors:integrityErrors,streams:streams.map(s=>({file:s.name,sha256:s.sha256,bytes:s.bytes,record_integrity:s.record_integrity,coverage:s.coverage,partial_tail:s.partial_tail,process_exit_observed:s.process_exit_observed,main_thread:s.rows[0]?.main_thread,rows:s.rows.length,censored_count:s.censored.length}))},cases,limits:['One fixed diagnostic execution; no retry or causal estimate.','A returned or fulfilled span is not a passed test.','Inclusive nested durations are not additive wall time.','Exclusive observed duration removes only recorded direct-child interval unions; remainder includes uninstrumented work or waits, not CPU time.','No cross-thread timestamp subtraction. Worker stage totals cannot be added to main wall time.','Missing end events remain censored. Missing Worker process-exit/footer does not prove a leak if the parent observed worker.exit.','Nominal deadline uses test.enter plus configured timeout, not the unobserved internal node:test start.','Observation overhead is not quantified.'],actual_model_calls:0,actual_environment_or_transport_probes:0,full_suite:false,new_full_proof:null,user_final_semantic_review:'not_run'};
if(result.counts.passed!==summary.passed||result.counts.cancelled!==summary.cancelled||result.counts.failed!==summary.failed)throw new Error('TAP summary and case outcomes disagree');
fs.writeFileSync(join(HERE,'measurement-analysis.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
const stage=(c,name)=>c.main_stages.find(s=>s.stage===name);
const seconds=n=>n==null?'—':(n/1000).toFixed(3);
const md=['# 고정 10개 단계 계측 대조표','', '**M1 미완료 · N05-P3 · 2026-12-12 Asia/Seoul · 실제 모델 호출0 · 전체 검사 통과 증명 아님.**','', '| 항목 | 제한(초) | 이전 직렬 | 이번 판정 | TAP 경과(초) | 준비/사본(초) | 근거 재검사 횟수/누계(초) | 취소→정리 끝(초) | Worker 생성/종료 |','|---|---:|---|---|---:|---:|---:|---:|---:|'];
for(const c of cases){const evidence=stage(c,'evidence.read_batch'),prep=stage(c,'fixture.isolated_total')??stage(c,'fixture.create');md.push('| '+[c.case_id,c.timeout_ms/1000,c.prior_serial_status,c.verdict.status,seconds(c.verdict.duration_ms),seconds(prep?.inclusive_sum_ms),evidence?evidence.completed_count+' / '+seconds(evidence.inclusive_sum_ms):'0 / 0',seconds(c.cleanup_observation.abort_to_cleanup_end_ms),c.cleanup_observation.workers_created+' / '+c.cleanup_observation.workers_exit_observed].join(' | ')+' |');}
md.push('','준비/사본은 T01의 fixture.isolated_total 또는 나머지 fixture.create이며 중첩된 구간을 다시 합산하지 않는다. 근거 재검사 누계는 주 스레드 evidence.read_batch의 완료 구간만 집계한다. TAP 경과와 함수 경과는 서로 다른 관찰 범위다.','', '## 항목별 상세','');
for(const c of cases){md.push('### '+c.case_id,'', '- 이름: '+c.name, '- 원래 파일: '+c.file, '- 주 스레드 기록: '+c.main_coverage+'; Worker 기록 '+c.worker_trace_count+'개 중 부분 기록 '+c.worker_partial_streams+'개.', '- 취소 신호: '+seconds(c.timeout_observation.signal_after_enter_ms)+'초; 관찰 시작+제한 시간 대비 지연 추정 '+seconds(c.timeout_observation.signal_lag_from_nominal_ms)+'초.', '- 미종료 구간 '+c.censored.length+'개는 시간/판정으로 보충하지 않았다.','', '| 주 스레드 단계 | 완료 횟수 | 미종료 | 포함 누계(초) | 관찰 자식 제외 누계(초) | 최대(초) |','|---|---:|---:|---:|---:|---:|');for(const s of c.main_stages)md.push('| '+[s.stage,s.completed_count,s.censored_count,seconds(s.inclusive_sum_ms),seconds(s.exclusive_observed_sum_ms),seconds(s.max_ms)].join(' | ')+' |');md.push('');}
md.push('## 해석 한계','',...result.limits.map(s=>'- '+s),'','자동 검사는 기록 형식과 산술, 고정 결과 연결을 확인했다. 의미 정확성의 사용자 최종 승인은 수행하지 않았다.','');
fs.writeFileSync(join(HERE,'phase-comparison.md'),md.join('\n'),{flag:'wx'});
console.log(JSON.stringify({status:result.status,counts:result.counts,traces:{count:result.traces.count,integrity:result.traces.record_integrity,complete:result.traces.complete,partial:result.traces.partial},cases:cases.map(c=>({case_id:c.case_id,status:c.verdict.status,seconds:c.verdict.duration_ms/1000,evidence_count:stage(c,'evidence.read_batch')?.completed_count??0,evidence_seconds:(stage(c,'evidence.read_batch')?.inclusive_sum_ms??0)/1000,abort_lag_ms:c.timeout_observation.signal_lag_from_nominal_ms,cleanup_ms:c.cleanup_observation.abort_to_cleanup_end_ms,workers:[c.cleanup_observation.workers_created,c.cleanup_observation.workers_exit_observed]}))}));
