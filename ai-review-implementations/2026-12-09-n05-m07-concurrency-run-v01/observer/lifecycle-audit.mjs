const integer=value=>Number.isSafeInteger(value)&&value>0;
const normal=row=>row&&row.code===0&&!row.signal;
const validTerminal=row=>row&&(Number.isInteger(row.code)&&row.signal===null||row.code===null&&typeof row.signal==='string'&&row.signal.length>0);
const stamp=value=>typeof value==='string'&&/^\d+$/.test(value)?BigInt(value):null;
export function auditLifecycle({outer,events=[],files=[],nonce}={}){
 const issues=[],lifetimes=[];const issue=(code,detail={})=>issues.push({code,...detail});
 let failed=Boolean(outer?.spawn_error),aborted=false;
 const checkExit=row=>{if(row&&!validTerminal(row))issue('TERMINAL_METADATA_INVALID',{event:row.event??null,code:row.code??null,signal:row.signal??null});if(row?.signal)aborted=true;else if(row&&Number.isInteger(row.code)&&row.code!==0)failed=true;};
 const runnerPid=outer?.child_pid,observerPid=outer?.observer_pid;
 if(!integer(runnerPid)||!integer(observerPid)||runnerPid===observerPid)issue('OUTER_IDENTITY_INVALID');
 const outerEvents=outer?.events??[];
 for(const event of ['spawn','exit','close'])if(outerEvents.filter(r=>r.event===event).length!==1)issue('OUTER_EVENT_COUNT',{event});
 const spawn=outerEvents.find(r=>r.event==='spawn');
 if(spawn?.child_pid!==runnerPid)issue('OUTER_SPAWN_PID_MISMATCH');
 for(const event of ['exit','close']){const captured=outerEvents.find(r=>r.event===event);if(!outer?.[event]||captured?.code!==outer[event].code||captured?.signal!==outer[event].signal)issue('OUTER_RESULT_MISMATCH',{event});checkExit(captured);}
 let prior=null;for(const row of outerEvents){const now=stamp(row.monotonic_ns);if(now===null||prior!==null&&now<prior)issue('OUTER_CLOCK_INVALID',{event:row.event});prior=now;}
 if(outerEvents.findIndex(r=>r.event==='spawn')>=outerEvents.findIndex(r=>r.event==='exit')||outerEvents.findIndex(r=>r.event==='exit')>=outerEvents.findIndex(r=>r.event==='close'))issue('OUTER_EVENT_ORDER');
 if(outer?.spawn_error||outerEvents.some(r=>['error','spawn.throw'].includes(r.event)))issue('OUTER_ERROR');
 if(events.filter(r=>r.event==='runner.start').length!==1)issue('RUNNER_START_COUNT');
 if(events[0]?.event!=='runner.start'||events.at(-1)?.event!=='runner.exit')issue('RUNNER_LIFETIME_EVENT_ORDER');
 const runnerExits=events.filter(r=>r.event==='runner.exit');
 if(runnerExits.length!==1)issue('RUNNER_EXIT_COUNT');
 else if(runnerExits[0].code!==outer?.exit?.code||runnerExits[0].signal!==outer?.exit?.signal)issue('RUNNER_EXIT_MISMATCH');
 prior=null;
 for(const [index,row] of events.entries()){
  if(row.sequence!==index+1)issue('PARENT_SEQUENCE_GAP',{index});
  const now=stamp(row.monotonic_ns);if(now===null||prior!==null&&now<prior)issue('PARENT_CLOCK_INVALID',{index});prior=now;
  if(row.nonce!==nonce||!nonce||row.pid!==runnerPid||row.parent_pid!==observerPid)issue('PARENT_IDENTITY_INVALID',{index});
  if(!['runner.start','runner.exit','file.spawn','file.error','file.exit','file.close','file.spawn.throw'].includes(row.event))issue('UNKNOWN_LIFECYCLE_EVENT',{index,event:row.event});
  if(row.event.startsWith('file.')){const expected=files.find(f=>f.absolute_path===row.entry);if(!expected||expected.role!==row.role||!integer(row.child_pid)||row.child_pid===runnerPid||row.child_pid===observerPid)issue('FILE_IDENTITY_INVALID',{index});if(['file.error','file.spawn.throw'].includes(row.event)){failed=true;issue('FILE_ERROR',{index,error:row.error??null});}}
 }
 const childPids=new Set();
 for(const file of files){
  const rows=events.filter(r=>r.entry===file.absolute_path),find=event=>{const selected=rows.filter(r=>r.event===event);if(selected.length!==1)issue('FILE_EVENT_COUNT',{entry:file.absolute_path,event,count:selected.length});return selected[0]??null;};
  const a=find('file.spawn'),b=find('file.exit'),c=find('file.close');
  if(new Set(rows.map(r=>r.child_pid)).size!==1)issue('FILE_PID_CHANGED',{entry:file.absolute_path});
  if(a){if(childPids.has(a.child_pid))issue('CHILD_PID_REUSED',{pid:a.child_pid});childPids.add(a.child_pid);}
  if(a&&b&&c&&!(a.sequence<b.sequence&&b.sequence<c.sequence))issue('FILE_EVENT_ORDER',{entry:file.absolute_path});
  if(b&&c&&(b.code!==c.code||b.signal!==c.signal))issue('FILE_EXIT_CLOSE_MISMATCH',{entry:file.absolute_path});
  checkExit(b);checkExit(c);
  lifetimes.push({entry:file.absolute_path,role:file.role,pid:a?.child_pid??null,start_ns:a?.monotonic_ns??null,end_ns:b?.monotonic_ns??null,spawn:a,exit:b,close:c,normal:normal(b)&&normal(c)});
 }
 if(files.length!==4||files.filter(f=>f.role==='target').length!==1||files.filter(f=>f.role==='peer').length!==3||new Set(files.map(f=>f.absolute_path)).size!==4)issue('EXPLICIT_FOUR_FILES_REQUIRED');
 return {complete:issues.length===0,failed,aborted,closed:Boolean(outer?.close)&&lifetimes.every(f=>f.close),outer:outer??null,events,file_lifetimes:lifetimes,issues};
}
