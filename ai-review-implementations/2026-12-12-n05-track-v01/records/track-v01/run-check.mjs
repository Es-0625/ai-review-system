import fs from 'node:fs';import {join,resolve} from 'node:path';import {spawn} from 'node:child_process';
import {candidateSnapshot} from '../../candidate/evaluation/preflight.mjs';
import {inspectPreparation} from '../../candidate/preparation/readiness.mjs';
import {countsOf} from '../../candidate/scripts/test-run-profile-latency-v01.mjs';
const HERE=import.meta.dirname,ROOT=resolve(HERE,'../..'),group=process.argv[2],version=process.argv[3]??'01';
const groups={focused:{files:['m07-cancel-admission-v01.test.mjs','m07-latency-monitor.test.mjs','m07-latency-test-lifecycle.test.mjs','m07-latency-track.test.mjs','track-order-v01.test.mjs'],count:50},unit:{files:['fixed-read-scope-v01.test.mjs'],count:11},integration:{files:['fixed-read-integration-v01.test.mjs'],count:14},storage:{files:['m07-latency-storage.test.mjs'],pattern:'^latency (?:lock|preflight_storage) failure disposes created real worker and preserves zero new calls$',count:2}};
if(!groups[group]||!/^\d{2}$/.test(version))throw new Error('Unknown group/version');const def=groups[group],dir=join(HERE,group+'-run-'+version);fs.mkdirSync(dir);const put=(n,v)=>fs.writeFileSync(join(dir,n),JSON.stringify(v,null,2)+'\n',{flag:'wx'});
const prep=inspectPreparation(ROOT);put('preparation.json',prep);if(prep.status!=='passed')throw new Error('Copy not ready');
const before=candidateSnapshot(),env={...process.env};for(const k of Object.keys(env))if(k.startsWith('N05_PHASE_')||k.startsWith('N05_DETAIL_'))delete env[k];
if(group==='focused'){fs.mkdirSync(join(dir,'traces'));Object.assign(env,{N05_PHASE_ROOT:ROOT,N05_PHASE_TRACE_DIR:join(dir,'traces')});}
const args=['--test','--test-concurrency=1',...(def.pattern?['--test-name-pattern='+def.pattern]:[]),'--test-reporter=spec','--test-reporter-destination=stdout','--test-reporter=tap','--test-reporter-destination='+join(dir,'raw.tap'),...def.files.map(f=>join(ROOT,'candidate/test',f))];
put('start.json',{group,expected_count:def.count,files:def.files,candidate_sha256:before.sha256,file_concurrency:1,actual_model_calls:0,actual_environment_or_transport_probes:0,full_suite:false,automatic_retry:false,outer_test_process_guard_ms:240000});
const out=fs.openSync(join(dir,'raw.spec.txt'),'wx'),err=fs.openSync(join(dir,'raw.stderr.txt'),'wx');let stdout='',error=null,guard=false;const c=spawn(process.execPath,args,{cwd:ROOT,env,stdio:['ignore','pipe','pipe'],windowsHide:true});
put('process.json',{pid:c.pid,parent_pid:process.pid});console.log(JSON.stringify({group,status:'running',pid:c.pid,code_sha256:before.sha256}));c.stdout.on('data',b=>{stdout+=b.toString();fs.writeSync(out,b);});c.stderr.on('data',b=>fs.writeSync(err,b));c.on('error',e=>{error=e.message;});
// Guard is process containment, not a changed test deadline or a passing result.
const timer=setTimeout(()=>{guard=true;spawn('taskkill',['/PID',String(c.pid),'/T','/F'],{windowsHide:true,stdio:'ignore'});},240000);
const ended=await new Promise(r=>c.on('close',(exit_code,signal)=>r({exit_code,signal})));clearTimeout(timer);fs.closeSync(out);fs.closeSync(err);
const counts=countsOf(stdout),tap=fs.readFileSync(join(dir,'raw.tap'),'utf8'),tapCounts=countsOf(tap.replace(/^# /gm,'')),after=candidateSnapshot().sha256,same=Object.keys(counts).every(k=>counts[k]===tapCounts[k]);
const pass=ended.exit_code===0&&!error&&!guard&&counts.test_count===def.count&&counts.passed===def.count&&['failed','cancelled','skipped','todo'].every(k=>counts[k]===0)&&same&&before.sha256===after;
const result={status:pass?'passed_local_group':'failed_local_group',...ended,error,outer_guard_fired:guard,...counts,tap_counts:tapCounts,count_match:same,expected_count:def.count,candidate_sha256:before.sha256,candidate_sha256_after:after,full_suite:false,new_full_proof:null,actual_model_calls:0,actual_environment_or_transport_probes:0,automatic_retry:false};put('summary.json',result);console.log(JSON.stringify({group,...result}));process.exitCode=pass?0:1;
