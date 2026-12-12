// One fixed diagnostic run; no model/runtime dispatch and no full acceptance proof.
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {spawn,execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {candidateSnapshot} from '../../candidate/evaluation/preflight.mjs';
import {inspectPreparation} from '../../candidate/preparation/readiness.mjs';
import {countsOf} from '../../candidate/scripts/test-run-profile-latency-v01.mjs';
const HERE=import.meta.dirname,ROOT=resolve(HERE,'../..'),selection=JSON.parse(fs.readFileSync(join(HERE,'fixed-selection.json'),'utf8'));
const sha=b=>createHash('sha256').update(b).digest('hex');
const put=(file,value)=>fs.writeFileSync(file,JSON.stringify(value,null,2)+'\n',{flag:'wx'});
const unitDirectories=fs.readdirSync(HERE).filter(n=>n.startsWith('observer-check-'));
const unitReports=unitDirectories.map(n=>join(HERE,n,'summary.json')).filter(p=>fs.existsSync(p));
if(unitReports.length!==1||JSON.parse(fs.readFileSync(unitReports[0],'utf8')).status!=='passed_observer_checks')throw new Error('Exactly one passing observer check is required');
const manifest=JSON.parse(fs.readFileSync(join(HERE,'instrumentation-manifest.json'),'utf8'));
for(const row of manifest.changed_files)if(sha(fs.readFileSync(join(ROOT,row.path)))!==row.after_sha256)throw new Error('Instrumented file changed before run');
if(selection.cases.length!==10||selection.files.length!==5||new Set(selection.cases.map(x=>x.name)).size!==10||selection.file_concurrency!==1)throw new Error('Fixed diagnostic scope differs');
for(const row of selection.cases){
 const edit=manifest.changed_files.find(x=>x.path===row.file);
 if((edit?.before_sha256??sha(fs.readFileSync(join(ROOT,row.file))))!==row.original_source_sha256)throw new Error('Selected original test identity differs');
}
if(fs.existsSync(join(HERE,'fixed-run-v01')))throw new Error('Fixed run already exists; never overwrite or automatically retry');
const directory=join(HERE,'fixed-run-v01');fs.mkdirSync(directory);
const traces=join(directory,'traces');fs.mkdirSync(traces);
const code=candidateSnapshot().sha256,preparation=inspectPreparation(ROOT);
put(join(directory,'preparation.json'),preparation);
if(preparation.status!=='passed')throw new Error('Local copy/dependency readiness failed');
const escape=s=>[...s].map(c=>'\\^$.*+?()[]{}|'.includes(c)?'\\'+c:c).join('');
const pattern='^(?:'+selection.cases.map(x=>escape(x.name)).join('|')+')$';
const tap=join(directory,'raw.tap'),args=['--test','--test-concurrency=1','--test-name-pattern='+pattern,'--test-reporter=spec','--test-reporter-destination=stdout','--test-reporter=tap','--test-reporter-destination='+tap,...selection.files.map(p=>join(ROOT,p))];
const env={...process.env,N05_PHASE_ROOT:ROOT,N05_PHASE_TRACE_DIR:traces,N05_PHASE_CASE_MAP:JSON.stringify(Object.fromEntries(selection.cases.map(c=>[c.name,c.case_id])))};
delete env.N05_PHASE_ACTIVE_CASE;
const start={status:'started_local_measurement',selection,code_sha256:code,observer_check:unitReports[0],instrumentation_manifest_sha256:sha(fs.readFileSync(join(HERE,'instrumentation-manifest.json'))),command:[process.execPath,...args],timeout_literals_changed:false,cleanup_behavior_changed:false,full_suite:false,actual_model_calls:0,actual_environment_or_transport_probes:0,automatic_retry:false,collection_guard:'Only after all ten named tests have reported and trace/TAP activity is absent for60s; record and terminate only verified remaining test children; never grant a pass.'};
put(join(directory,'start.json'),start);
const out=fs.openSync(join(directory,'raw.spec.txt'),'wx'),err=fs.openSync(join(directory,'raw.stderr.txt'),'wx');
const child=spawn(process.execPath,args,{cwd:ROOT,env,stdio:['ignore','pipe','pipe'],windowsHide:true});let stdout='',stderr='',spawnError=null,intervention=null,reported=0,busy=false;
child.stdout.on('data',b=>{stdout+=b.toString('utf8');fs.writeSync(out,b);});child.stderr.on('data',b=>{stderr+=b.toString('utf8');fs.writeSync(err,b);});child.on('error',e=>{spawnError=e.message;});
put(join(directory,'process.json'),{pid:child.pid,parent_pid:process.pid,owned_by:'fixed_phase_measurement',actual_model_calls:0});
console.log(JSON.stringify({status:'running_fixed_measurement',directory,pid:child.pid,selected:10,code_sha256:code}));
const timer=setInterval(()=>{
 if(busy)return;busy=true;
 try{
  const text=fs.existsSync(tap)?fs.readFileSync(tap,'utf8'):'';
  const names=[...text.matchAll(/^(?:not )?ok \d+ - (.+)$/gm)].map(m=>m[1]).filter(n=>selection.cases.some(c=>c.name===n));
  if(names.length!==reported){reported=names.length;console.log(JSON.stringify({status:'measurement_progress',reported,selected:10,last_case:selection.cases.find(c=>c.name===names.at(-1))?.case_id??null}));}
  const files=[tap,...fs.readdirSync(traces).filter(n=>n.endsWith('.jsonl')).map(n=>join(traces,n))].filter(p=>fs.existsSync(p));
  const last=Math.max(...files.map(p=>fs.statSync(p).mtimeMs));
  if(intervention||new Set(names).size!==10||Date.now()-last<60000)return;
  const expected=selection.files.map(f=>resolve(ROOT,f)),quoted=s=>"'"+s.replaceAll("'","''")+"'";
  const query="$ErrorActionPreference='Stop'; Get-CimInstance Win32_Process -Filter "+quoted('ParentProcessId='+child.pid)+" | Where-Object { $_.Name -eq 'node.exe' } | Select-Object ProcessId,ParentProcessId,CreationDate,CommandLine | ConvertTo-Json -Compress";
  const raw=execFileSync('powershell.exe',['-NoProfile','-Command',query],{encoding:'utf8',windowsHide:true}).trim(),found=raw?JSON.parse(raw):[];
  const list=Array.isArray(found)?found:[found];
  const owned=list.filter(p=>expected.some(path=>p.CommandLine.endsWith(path)||p.CommandLine.endsWith('"'+path+'"')));
  intervention={status:'collection_guard_observation',all_named_tests_reported:true,idle_ms:Date.now()-last,root_pid:child.pid,children:owned,artifact_hashes:files.map(p=>({path:p,bytes:fs.statSync(p).size,sha256:sha(fs.readFileSync(p))})),verdict_replaced:false};
  put(join(directory,'collection-intervention.json'),intervention);
  for(const p of owned){
   const suffix=expected.find(path=>p.CommandLine.endsWith(path)||p.CommandLine.endsWith('"'+path+'"'));
   const script="$ErrorActionPreference='Stop'; $p=Get-CimInstance Win32_Process -Filter "+quoted('ProcessId='+p.ProcessId)+"; if(-not $p -or $p.Name -ne 'node.exe' -or $p.ParentProcessId -ne "+child.pid+" -or -not ($p.CommandLine.EndsWith("+quoted(suffix)+") -or $p.CommandLine.EndsWith("+quoted('"'+suffix+'"')+"))){throw 'Owned child identity changed'}; Stop-Process -Id "+p.ProcessId;
   execFileSync('powershell.exe',['-NoProfile','-Command',script],{encoding:'utf8',windowsHide:true});
  }
  console.log(JSON.stringify({status:'recorded_test_child_cleanup',count:owned.length,full_acceptance:false}));
 }catch(e){console.log(JSON.stringify({status:'collection_observation_error',name:e.name}));}
 finally{busy=false;}
},5000);
const ended=await new Promise(resolve=>child.on('close',(exit_code,signal)=>resolve({exit_code,signal})));
clearInterval(timer);fs.closeSync(out);fs.closeSync(err);
const tapText=fs.existsSync(tap)?fs.readFileSync(tap,'utf8'):'',counts=countsOf(stdout),tapCounts=countsOf(tapText.replace(/^# /gm,''));
const named=[...tapText.matchAll(/^(not )?ok \d+ - (.+)$/gm)].map(m=>({name:m[2],ok:!m[1]})).filter(r=>selection.cases.some(c=>c.name===r.name));
const after=candidateSnapshot().sha256;
const countMatch=['test_count','passed','failed','cancelled','skipped','todo'].every(k=>counts[k]===tapCounts[k]);
const summary={schema_version:'N05-PHASE-RUN-0.1',status:spawnError||intervention||named.length!==10||!countMatch||code!==after?'measurement_incomplete':'measurement_collected',test_status:ended.exit_code===0?'passed':'failed_or_cancelled',...ended,spawn_error:spawnError,...counts,tap_counts:tapCounts,count_match:countMatch,named,candidate_sha256:code,candidate_sha256_after:after,intervention:intervention?{record:'collection-intervention.json',children:intervention.children.length}:null,actual_model_calls:0,actual_environment_or_transport_probes:0,full_suite:false,new_full_proof:null,automatic_retry:false};
put(join(directory,'summary.json'),summary);
console.log(JSON.stringify({directory,...summary}));process.exitCode=summary.status==='measurement_collected'?0:1;
