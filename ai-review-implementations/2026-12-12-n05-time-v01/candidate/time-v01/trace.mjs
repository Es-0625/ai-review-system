import fs from 'node:fs';
import {join} from 'node:path';
import {parseTrace,intervalUnion} from './trace-reader.mjs';
import {REQUIRED_PHASES} from './policy.mjs';
export function summarizeTrace(directory,{caseId,collected}){
 const entries=fs.existsSync(directory)?fs.readdirSync(directory).filter(n=>/^trace-\d+-\d+\.jsonl$/.test(n)):[];
 const records=entries.map(name=>({name,...parseTrace(fs.readFileSync(join(directory,name),'utf8'))}));
 const host=collected?.files?.[0]?.host_pid,main=records.filter(r=>r.identity===host+':0');
 const errors=[];if(main.length>1)errors.push('duplicate primary trace');
 const primary=main[0],phases=[];
 if(primary){
  if(primary.record_integrity!=='passed')errors.push(...primary.errors);
  for(const stage of REQUIRED_PHASES){
   const rows=primary.closed.filter(r=>r.test_id===caseId&&r.stage===stage),open=primary.censored.filter(r=>r.test_id===caseId&&r.stage===stage);
   if(rows.length>1||open.length>1||rows.length&&open.length)errors.push('duplicate phase '+stage);
   phases.push({stage,status:rows.length===1?rows[0].status:open.length?'incomplete':'not_observed',duration_ms:rows.length===1?rows[0].duration_ms:null,start_ms:rows[0]?.start_ms??open[0]?.start_ms??null,end_ms:rows[0]?.end_ms??null});
  }
 }
 const complete=primary?.coverage==='complete'&&phases.length===REQUIRED_PHASES.length&&phases.every(p=>['fulfilled','returned'].includes(p.status))&&primary.rows.some(r=>r.test_id===caseId&&r.stage==='diagnostic.assertions_complete'&&r.meta?.status==='passed');
 const knownPids=new Set(collected?.job?.processes?.map(p=>p.pid));
 if(host!==undefined&&!knownPids.has(host))errors.push('primary host not owned');
 for(const r of records){
  if(r.record_integrity!=='passed')errors.push(...r.errors.map(e=>r.name+': '+e));
  const [pid,thread]=r.identity?.split(':').map(Number)??[];
  if(!knownPids.has(pid))errors.push('trace process not owned');
  if(thread!==0&&!collected.workers.some(w=>w.pid===pid&&w.thread_id===thread))errors.push('trace Worker not observed');
 }
 const related=primary?.closed.filter(r=>r.test_id===caseId&&r.stage==='evidence.read_batch')??[];
 return {status:errors.length?'failed':complete?'passed':records.length?'partial':'unavailable',errors,case_id:caseId,phases,main_thread_evidence:{count:related.length,interval_union_ms:intervalUnion(related.map(r=>[r.start_ms,r.end_ms])),nested_intervals_not_summed:true},records:records.map(r=>({name:r.name,identity:r.identity,integrity:r.record_integrity,coverage:r.coverage,open_spans:r.censored.length,errors:r.errors})),worker_partial_records_allowed_as_observation_limit:true,cross_thread_times_subtracted:false};
}
