import fs from 'node:fs';
import {join,resolve,relative} from 'node:path';
import {hash,put,versions,environmentShape} from '../auxiliary-v01/common.mjs';

// Authored data, not observations of OS processes. Expected statuses live in the
// separate frozen plan; this builder never calls the product journal writer.
export function makeFixture(root,directory,caseId,variant){
 fs.mkdirSync(directory,{recursive:true});
 const host=join(root,'candidate/test/aux-static-check.mjs'),fixture=join(root,'candidate/test/support/fake-appserver.mjs');
 const source=p=>({path:relative(root,p).replaceAll('\\','/'),sha256:hash(fs.readFileSync(p)),bytes:fs.statSync(p).size});
 const expectedPath=join(directory,'expected.json'),artifact=relative(root,join(directory,'transport')).replaceAll('\\','/');
 let terminal={code:0,signal:null},controls=[],spawnError=false,ownContext=false;
 if(variant==='expected_nonzero_19_preserved')terminal.code=19;
 if(variant==='sent_signal_node_code_null'){terminal={code:null,signal:'SIGTERM'};controls=['sent'];ownContext=true;}
 if(variant.startsWith('not_sent_'))controls=['not_sent'];
 if(variant.startsWith('threw_'))controls=['threw'];
 if(variant==='authored_missing_executable_no_child')spawnError=true;
 if(variant==='sent_without_close_or_job_exit')controls=['sent'];
 if(variant.endsWith('only_context_start'))ownContext=true;
 let expectation={terminal:variant==='authored_expectation_mismatch'?{code:19,signal:null}:terminal,controls,process_errors:[],...(spawnError?{spawn_error:'ENOENT'}:{})};put(expectedPath,expectation);
 const target=spawnError?{path:join(directory,'authored-missing.exe'),target_kind:'authored_missing_target',sha256:null,expected_absent:true}:{path:process.execPath,target_kind:'runtime_binary',sha256:hash(fs.readFileSync(process.execPath))};
 const c={case_id:caseId,role:'local_fixture_auxiliary',process_role:'local_fake_server',invocations:1,expected_workers:0,expected_descendants:0,owner_source:source(host),fixture:source(fixture),executable:target,environment:environmentShape({},'empty'),argv_template:['<ROOT>/candidate/test/support/fake-appserver.mjs','success'],artifact_rel:artifact,expectation_ref:source(expectedPath)};
 c.argv_shape=hash(JSON.stringify(c.argv_template));
 const plan={schema_version:versions.plan,scope:'local_check',actual_model_execution_allowed:false,automatic_retry:false,cases:[c]};
 const bindings={run_id:'authored-static-run',candidate_sha256:'a'.repeat(64),execution_scope:'local_check'};
 const input={schema_version:'N05-OWNED-SHARD-0.1',evidence_origin:'authored_static_fixture_not_actual_processes',root,files:[host],bindings,bindings_sha256:hash(JSON.stringify(bindings)),shard_id:'static',pattern:null,concurrency:1,execution_context:{scope:'local_check'}};
 const id='aux-static',intent={schema_version:versions.intent,run_id:bindings.run_id,shard_id:input.shard_id,bindings_sha256:input.bindings_sha256,scope:'local_check',invocation_id:id,case_id:caseId,owner_pid:11,role:'local_fixture_auxiliary'};
 for(const key of ['owner_source','fixture','executable','environment','argv_shape','artifact_rel','expectation_ref'])intent[key]=structuredClone(c[key]);
 const processRow=(pid,code=0)=>({pid,image:process.execPath,created_ms:1,exit_ms:10,exit_upper_bound_ms:11,exit_code:code,exit_observation:'completion_notification'});
 const job={status:'passed',run_id:bindings.run_id,shard_id:'static',root_pid:10,supervisor_pid:9,root_exit_code:0,assigned_before_resume:true,kill_on_close:true,breakaway_allowed:false,total_processes:spawnError?2:3,active_processes:0,owned_tree_observation_complete:true,quiescent:true,interventions:[],processes:[processRow(10),processRow(11),...(spawnError?[]:[processRow(12,terminal.signal?1:terminal.code)])]};
 const jobEvents=job.processes.map((p,i)=>({seq:i+1,run_id:bindings.run_id,shard_id:'static',event:'process_created',pid:p.pid,t_ms:1,image:p.image}));
 const hostRows=[{event:'context_start',main_thread:true,root_file:host,parent_pid:10},{event:'test_start',name:'authored host case',nesting:0,test_type:'test',source_file:host,root_file:host},{event:'test_end',name:'authored host case',nesting:0,test_type:'test',source_file:host,root_file:host},{event:'context_exit',exit_code:0,worker_export_intact:true}].map((r,i)=>({seq:i+1,run_id:bindings.run_id,shard_id:'static',bindings_sha256:input.bindings_sha256,pid:11,thread_id:0,t_ms:i,...r}));
 const childRows=ownContext?[{...hostRows[0],pid:12,parent_pid:11,root_file:fixture}]:[];
 const nativeCounts={tests:1,passed:1,failed:0,cancelled:0,skipped:0,todo:0};
 const native=[{type:'collector:start'}, {type:'test:pass',data:{name:'authored host case',nesting:0,testNumber:1,testId:1,file:host,details:{type:'test'}}},{type:'test:summary',data:{file:host,counts:nativeCounts,success:true}},{type:'test:summary',data:{counts:nativeCounts,success:true}},{type:'collector:end'}].map((r,i)=>({seq:i+1,run_id:bindings.run_id,shard_id:'static',bindings_sha256:input.bindings_sha256,pid:10,...r}));
 let eventRows=[{event:'spawn_attempt',child_pid:null},...(spawnError?[{event:'spawn_error',child_pid:null,code:'ENOENT',phase:'spawn'},{event:'close_observed',child_pid:null,code:-4058,signal:null}]:[{event:'spawn_observed',child_pid:12},...controls.flatMap((result,i)=>[{event:'control_requested',child_pid:12,control_id:'control-'+i,reason:'authored_cancel',signal:'SIGTERM'},{event:'control_result',child_pid:12,control_id:'control-'+i,result,api_return:result==='sent'?true:result==='not_sent'?false:null}]),{event:'exit_observed',child_pid:12,...terminal},{event:'close_observed',child_pid:12,...terminal}])];
 // Variants intentionally keep their downstream hashes consistent, unless the
 // failure under test is hash integrity. The verdict cannot rely on hashes alone.
 if(variant==='wrong_owner')intent.owner_pid=99;
 if(variant==='child_from_other_job'){job.processes=job.processes.filter(p=>p.pid!==12);job.total_processes=job.processes.length;}
 if(variant==='duplicate_pid_creation'){job.processes.push({...job.processes.at(-1)});job.total_processes++;jobEvents.push({...jobEvents.at(-1),seq:jobEvents.length+1});}
 if(variant==='wrong_fixture_hash')intent.fixture.sha256='b'.repeat(64);
 if(variant==='wrong_executable_hash')intent.executable.sha256='b'.repeat(64);
 if(variant==='wrong_argv_shape')intent.argv_shape='b'.repeat(64);
 if(variant==='wrong_environment_profile')intent.environment.profile='systemroot_only';
 if(variant.endsWith('role_spoof'))c.process_role=variant.replace('_role_spoof','');
 if(variant==='outside_root'){c.artifact_rel='../forbidden';intent.artifact_rel=c.artifact_rel;}
 let pathKind='ordinary_files';
 if(['symlink','reparse_point'].includes(variant)){
  const targetDir=join(directory,'real-artifact'),alias=join(directory,'artifact-alias');fs.mkdirSync(targetDir);fs.symlinkSync(targetDir,alias,'junction');
  pathKind='Windows directory junction (Node symbolic-link flag and reparse alias)';c.artifact_rel=relative(root,alias).replaceAll('\\','/');intent.artifact_rel=c.artifact_rel;
 }
 if(variant==='sent_without_close_or_job_exit')eventRows=eventRows.filter(r=>!['exit_observed','close_observed'].includes(r.event));
 if(variant==='unregistered_unobserved_node'){job.processes.push(processRow(13));job.total_processes++;jobEvents.push({seq:jobEvents.length+1,run_id:bindings.run_id,shard_id:'static',event:'process_created',pid:13,t_ms:1,image:process.execPath});}
 if(variant==='contradictory_context_identity')childRows.push({...hostRows[0],pid:12,parent_pid:11,root_file:fixture,run_id:'foreign'});
 if(variant==='contradictory_worker_record')childRows.push({...hostRows[0],pid:12,parent_pid:11,root_file:fixture},{...hostRows[0],seq:2,pid:12,event:'worker_create',worker_thread_id:1});
 const json=b=>Buffer.from(JSON.stringify(b,null,2)+'\n');
 const planBytes=json(plan);input.aux_plan={path:'aux-plan.json',sha256:hash(planBytes)};
 const inputBytes=json(input);intent.input_sha256=hash(inputBytes);intent.plan_sha256=hash(planBytes);
 if(variant==='wrong_run')intent.run_id='foreign';
 if(variant==='wrong_shard')intent.shard_id='foreign';
 if(variant==='wrong_plan_hash')intent.plan_sha256='b'.repeat(64);
 const intentBytes=json(intent),ih=hash(intentBytes);
 eventRows=eventRows.map((e,i)=>({schema_version:versions.event,run_id:intent.run_id,shard_id:intent.shard_id,bindings_sha256:input.bindings_sha256,invocation_id:id,intent_sha256:ih,owner_pid:intent.owner_pid,owner_clock_id:'authored-clock',owner_monotonic_ms:i,seq:i+1,...e}));
 if(variant==='sequence_gap')eventRows[1].seq=77;
 if(variant==='owner_clock_reversal')eventRows[2].owner_monotonic_ms=0;
 const eventBytes=Buffer.from(eventRows.map(r=>JSON.stringify(r)+'\n').join(''));
 const complete={schema_version:versions.journal,run_id:intent.run_id,shard_id:intent.shard_id,invocation_id:id,intent_sha256:ih,events_sha256:hash(eventBytes),events_bytes:eventBytes.length,last_seq:eventRows.length,finalization_count:1,persistence_errors:[],transport_status:terminal.code===0?'completed':terminal.signal?'cancelled':'failed'};
 if(variant==='closed_journal_hash_mismatch')complete.events_sha256='b'.repeat(64);
 if(variant==='duplicate_finalize')complete.finalization_count=2;
 const write=(name,b)=>{const p=join(directory,name);fs.mkdirSync(join(p,'..'),{recursive:true});fs.writeFileSync(p,b,{flag:'wx'});};
 write('input.json',inputBytes);write('aux-plan.json',planBytes);write('job-summary.json',json(job));write('helper-exit.json',json({code:0,signal:null,spawn_error:null}));
 const counts='tests 1\npass 1\nfail 0\ncancelled 0\nskipped 0\ntodo 0\n';write('raw.spec.txt',counts);write('raw.tap',counts);write('native-events.jsonl',native.map(r=>JSON.stringify(r)+'\n').join(''));write('job-events.jsonl',jobEvents.map(r=>JSON.stringify(r)+'\n').join(''));
 write('context-11-0.jsonl',hostRows.map(r=>JSON.stringify(r)+'\n').join(''));if(childRows.length)write('context-12-0.jsonl',childRows.map(r=>JSON.stringify(r)+'\n').join(''));
 write('aux/'+id+'/intent.json',intentBytes);
 write('aux/'+id+'/events.jsonl',variant==='unfinished_partial_last_line'?eventBytes.subarray(0,eventBytes.length-4):eventBytes);
 if(!['required_journal_missing','unfinished_partial_last_line'].includes(variant))write('aux/'+id+'/journal-complete.json',variant==='closed_journal_bad_json'?'{broken}\n':json(complete));
 return {input,path_kind:pathKind,evidence_origin:'authored_static_fixture',actual_child_spawns:0};
}
