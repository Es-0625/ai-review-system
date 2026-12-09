export const FOCUS_NAMES=Object.freeze(['latency worker stale result cannot authorize','latency worker mixed result cannot authorize']);
const ns=value=>typeof value==='string'&&/^\d+$/.test(value)?BigInt(value):null;
const pid=value=>Number.isSafeInteger(value)&&value>0;
const containmentInterpretation='Focus windows must lie within recorded target file spawn/exit callback timestamps, inclusive at both edges. A delayed spawn callback can make otherwise plausible evidence unavailable; timestamps are not asserted to be exact OS process-birth times. No clock offset is invented or corrected.';
export function auditTargetContainment({target,windows=[],expectedPid,expectedEntry}={}){
 const issues=[];
 if(!target)issues.push({code:'TARGET_LIFETIME_UNAVAILABLE'});
 else{
  if(target.role!=='target'||!pid(target.pid)||typeof target.entry!=='string'||!target.entry||expectedPid!==undefined&&target.pid!==expectedPid||expectedEntry!==undefined&&target.entry!==expectedEntry)issues.push({code:'TARGET_LIFETIME_IDENTITY_MISMATCH',expected_pid:expectedPid??null,expected_entry:expectedEntry??null});
  const start=ns(target.start_ns),end=ns(target.end_ns),valid=start!==null&&end!==null&&start<end;
  if(!valid)issues.push({code:'TARGET_LIFETIME_INVALID',start_ns:target.start_ns??null,end_ns:target.end_ns??null});
  for(const window of windows){
   if(window.pid!==target.pid||window.entry!==target.entry)issues.push({code:'TARGET_WINDOW_IDENTITY_MISMATCH',test_name:window.test_name,pid:window.pid,entry:window.entry??null});
   const a=ns(window.start_ns),b=ns(window.end_ns);
   if(a===null||b===null||a>=b)issues.push({code:'FOCUS_WINDOW_CLOCK_UNAVAILABLE',test_name:window.test_name});
   else if(valid&&(a<start||b>end))issues.push({code:'FOCUS_WINDOW_OUTSIDE_TARGET_LIFETIME',test_name:window.test_name,window_start_ns:window.start_ns,window_end_ns:window.end_ns,target_start_ns:target.start_ns,target_end_ns:target.end_ns});
  }
 }
 if(windows.length!==2||FOCUS_NAMES.some(name=>windows.filter(w=>w.test_name===name).length!==1))issues.push({code:'FOCUS_WINDOWS_INCOMPLETE'});
 return {complete:issues.length===0,target_lifetime:target??null,issues,boundary_policy:'inclusive_spawn_and_exit_positive_window_duration',interpretation:containmentInterpretation};
}
export function auditClockBrackets({samples=[],nonce}={}){
 const issues=[];let previous=null,parent=null,child=null;
 if(samples.length<2)issues.push({code:'CLOCK_NEEDS_TWO_BRACKETS'});
 for(const [index,row] of samples.entries()){
  const sent=ns(row.parent_send_ns),reply=ns(row.child_ns),received=ns(row.parent_receive_ns);
  if(!nonce||row.nonce!==nonce||!pid(row.parent_pid)||!pid(row.child_pid)||row.parent_pid===row.child_pid)issues.push({code:'CLOCK_IDENTITY_INVALID',index});
  if(parent!==null&&(row.parent_pid!==parent||row.child_pid!==child))issues.push({code:'CLOCK_PROCESS_CHANGED',index});
  parent=row.parent_pid;child=row.child_pid;
  if(sent===null||reply===null||received===null||sent>reply||reply>received||previous!==null&&sent<previous)issues.push({code:'CLOCK_BRACKET_INVALID',index});
  previous=received;
 }
 return {complete:issues.length===0,source:'local_synthetic_request_reply',samples,nonce,issues,interpretation:'Same-host hrtime request/reply bracket check; no CPU or disk contention measurement.'};
}
export function auditExposure({arm,windows=[],peers=[],clock,target}={}){
 const target_containment=auditTargetContainment({target,windows}),issues=[...target_containment.issues],details=[];
 if(!clock?.complete)issues.push({code:'CLOCK_UNAVAILABLE'});
 if(!['A','B'].includes(arm))issues.push({code:'UNKNOWN_ARM'});
 if(windows.length!==2||FOCUS_NAMES.some(name=>windows.filter(w=>w.test_name===name).length!==1))issues.push({code:'FOCUS_WINDOWS_INCOMPLETE'});
 if(peers.length!==3||new Set(peers.map(p=>p.pid)).size!==3||new Set(peers.map(p=>p.entry)).size!==3)issues.push({code:'PEER_IDENTITIES_INCOMPLETE'});
 for(const [kind,rows] of [['window',windows],['peer',peers]])for(const row of rows){const start=ns(row.start_ns),end=ns(row.end_ns);if(!pid(row.pid)||start===null||end===null||start>=end)issues.push({code:'INTERVAL_INVALID',kind,row});}
 if(new Set(windows.map(w=>w.pid)).size!==1||peers.some(p=>windows.some(w=>w.pid===p.pid)))issues.push({code:'TARGET_PEER_IDENTITY_COLLISION'});
 if(issues.length)return {complete:false,exposure:'unavailable',issues,windows:details,target_containment,resource_contention_proven:false};
 for(const window of windows){const start=ns(window.start_ns),end=ns(window.end_ns),overlapping=[],fullySpanning=[];for(const peer of peers){const a=ns(peer.start_ns),b=ns(peer.end_ns);if(a<end&&b>start)overlapping.push(peer.pid);if(a<=start&&b>=end)fullySpanning.push(peer.pid);}details.push({...window,overlapping_peer_pids:overlapping,fully_spanning_peer_pids:fullySpanning});}
 const valid=arm==='A'?details.every(d=>d.overlapping_peer_pids.length===0):details.every(d=>d.fully_spanning_peer_pids.length>=2);
 return {complete:true,exposure:valid?(arm==='A'?'serial_isolated':'concurrent_overlap_valid'):'insufficient',issues,windows:details,target_containment,resource_contention_proven:false,interpretation:'Observed file-process lifetime overlap only; does not prove CPU or disk contention.'};
}
