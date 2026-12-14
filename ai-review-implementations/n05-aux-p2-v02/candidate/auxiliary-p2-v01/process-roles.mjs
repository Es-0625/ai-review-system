import {win32} from 'node:path';
import {isDeepStrictEqual as same} from 'node:util';
const pathKey=p=>typeof p==='string'?win32.normalize(p).toLowerCase():null;
export const expectedRoles=id=>({root:1,host:1,auxiliary:id==='R05'?0:1,support_min:0,support_max:id==='R05'?1:2});
export function assessProcessRoles(c,expected,collected,report,events){
 const job=collected?.job,errors=[],roles=[],need=(ok,code)=>{if(!ok&&!errors.includes(code))errors.push(code);};
 need(same(expected.expected_job_roles,expectedRoles(c.id)),'P2_ROLE_EXPECTATION');
 need(job?.assigned_before_resume===true&&job.kill_on_close===true&&job.breakaway_allowed===false&&job.owned_tree_observation_complete===true&&job.quiescent===true&&job.active_processes===0,'P2_ROLE_OWNERSHIP');
 const processes=job?.processes??[],want=expectedRoles(c.id),ids={root:job?.root_pid,host:collected?.files?.[0]?.host_pid};
 if(want.auxiliary)ids.auxiliary=report?.child_pid;
 need(Object.values(ids).every(Number.isSafeInteger)&&new Set(Object.values(ids)).size===Object.values(ids).length,'P2_ROLE_IDENTITY');
 need(report?.owner_pid===ids.host&&collected?.files?.length===1,'P2_ROLE_HOST_LINK');
 need(Array.isArray(events)&&events.every((e,i)=>e.seq===i+1&&e.run_id===collected?.bindings?.run_id&&e.shard_id===collected?.shard_id),'P2_ROLE_EVENTS_BINDING');
 const lifecycle=['root_suspended','root_assigned','root_resumed'].map(name=>(events??[]).filter(e=>e.event===name));
 need(lifecycle.every(rows=>rows.length===1&&rows[0].pid===job?.root_pid)&&lifecycle[0]?.[0]?.seq<lifecycle[1]?.[0]?.seq&&lifecycle[1]?.[0]?.seq<lifecycle[2]?.[0]?.seq&&lifecycle[1]?.[0]?.kill_on_close===true&&lifecycle[1]?.[0]?.breakaway_allowed===false,'P2_ROLE_ROOT_LINK');
 need(processes.length===job?.total_processes&&new Set(processes.map(p=>p.pid)).size===processes.length,'P2_ROLE_ACCOUNTING');
 for(const p of processes){
  const designated=Object.entries(ids).find(([,pid])=>pid===p.pid)?.[0];
  const pin=designated?c.process_images?.node:c.process_images?.console_host;
  const image=p.image_identity,role=designated??'support';
  need(pin&&image?.status==='verified'&&image.source==='process_handle_and_file_sha256'&&pathKey(p.image)===pathKey(pin.path)&&pathKey(image.canonical_path)===pathKey(pin.path)&&image.sha256===pin.sha256,'P2_ROLE_IMAGE_IDENTITY');
  need(p.in_owned_job===true&&typeof p.creation_filetime==='string'&&/^[1-9]\d+$/.test(p.creation_filetime),'P2_ROLE_PROCESS_IDENTITY');
  const starts=(events??[]).filter(e=>e.event==='process_created'&&e.pid===p.pid),ends=(events??[]).filter(e=>e.event==='process_exited'&&e.pid===p.pid);
  need(starts.length===1&&starts[0]?.t_ms===p.created_ms&&starts[0]?.creation_filetime===p.creation_filetime&&starts[0]?.in_owned_job===true&&same(starts[0]?.image_identity,image),'P2_ROLE_CREATION_LINK');
  const closed=Number.isFinite(p.exit_upper_bound_ms)&&p.exit_upper_bound_ms>=p.created_ms&&(
   p.exit_observation==='completion_notification'?ends.length===1&&ends[0].t_ms===p.exit_ms&&ends[0].creation_filetime===p.creation_filetime&&p.exit_ms>=p.created_ms:
   p.exit_observation==='kernel_job_active_zero'&&ends.length===0&&p.exit_ms===null&&(events??[]).some(e=>e.event==='kernel_active_zero_verified'&&e.total===job.total_processes&&e.t_ms===p.exit_upper_bound_ms));
  need(closed,'P2_ROLE_EXIT_LINK');
  if(role==='support')need(p.exit_code===0&&c.process_images?.console_host?.source==='GetSystemDirectoryW','P2_ROLE_SUPPORT_POLICY');
  roles.push({pid:p.pid,role,creation_filetime:p.creation_filetime??null});
 }
 const counts=Object.fromEntries(['root','host','auxiliary','support'].map(r=>[r,roles.filter(x=>x.role===r).length]));
 need(counts.root===want.root&&counts.host===want.host&&counts.auxiliary===want.auxiliary&&counts.support>=want.support_min&&counts.support<=want.support_max,'P2_ROLE_COUNTS');
 need(job?.total_processes===counts.root+counts.host+counts.auxiliary+counts.support,'P2_ROLE_TOTAL');
 return {status:errors.length?'failed':'passed',errors,counts,total:job?.total_processes??null,roles,unknown_processes_allowed:false};
}
