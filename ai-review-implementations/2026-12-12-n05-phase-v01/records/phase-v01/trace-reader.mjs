import fs from 'node:fs';
export function intervalUnion(intervals){
 const sorted=intervals.map(x=>[...x]).sort((a,b)=>a[0]-b[0]);let total=0,start=null,end=null;
 for(const [a,b] of sorted){if(!Number.isFinite(a)||!Number.isFinite(b)||b<a)throw new Error('Invalid interval');if(start===null){start=a;end=b;}else if(a<=end)end=Math.max(end,b);else{total+=end-start;start=a;end=b;}}
 return total+(start===null?0:end-start);
}
export function parseTrace(text){
 const errors=[],rows=[],starts=new Map(),closed=[],open=new Map();let partialTail=false,lastSeq=0,lastTime=-Infinity,identity=null;
 const lines=text.split('\n'),hasNewline=text.endsWith('\n');
 for(let i=0;i<lines.length;i++){
  if(!lines[i])continue;let row;
  try{row=JSON.parse(lines[i]);}catch{if(i===lines.length-1&&!hasNewline){partialTail=true;continue;}errors.push('Invalid complete JSONL line');continue;}
  if(row.schema_version!=='N05-PHASE-EVENT-0.1'||!Number.isInteger(row.seq)||row.seq!==lastSeq+1||!Number.isFinite(row.t_ms)||row.t_ms<lastTime||row.clock!=='performance.now:per_thread')errors.push('Invalid sequence or clock');
  const key=row.pid+':'+row.thread_id;if(identity===null)identity=key;else if(identity!==key)errors.push('Mixed process/thread stream');
  lastSeq=row.seq;lastTime=row.t_ms;rows.push(row);
  if(row.type==='span_start'){
   if(starts.has(row.span_id)||!Number.isFinite(row.start_ms)||row.start_ms>row.t_ms)errors.push('Invalid span start');
   starts.set(row.span_id,row);open.set(row.span_id,row);
  }else if(row.type==='span_end'){
   const begin=starts.get(row.span_id);
   if(!begin||!open.has(row.span_id)||begin.stage!==row.stage||begin.test_id!==row.test_id||begin.parent_id!==row.parent_id||begin.start_ms!==row.start_ms||!Number.isFinite(row.end_ms)||row.end_ms<row.start_ms||Math.abs((row.end_ms-row.start_ms)-row.duration_ms)>0.000001)errors.push('Invalid span end');
   else{closed.push({...row,start_row:begin});open.delete(row.span_id);}
  }else if(row.type!=='event')errors.push('Unknown event type');
 }
 const ready=rows.find(x=>x.stage==='observer.ready'),exit=rows.findLast(x=>x.stage==='observer.process_exit');
 if(!ready)errors.push('Missing ready record');
 const traceErrors=rows.reduce((n,r)=>Math.max(n,r.meta?.trace_errors??0),0);
 if(traceErrors)errors.push('Observer reported logging failure');
 if(exit&&exit.meta.span_count!==open.size)errors.push('Exit open-span count differs');
 return {record_integrity:errors.length?'failed':'passed',coverage:partialTail||!exit||open.size?'partial':'complete',errors,partial_tail:partialTail,process_exit_observed:!!exit,rows,closed,censored:[...open.values()],identity,trace_errors:traceErrors};
}
export function readTrace(path){return parseTrace(fs.readFileSync(path,'utf8'));}
