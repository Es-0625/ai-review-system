import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {candidateSnapshot} from '../../candidate/evaluation/preflight.mjs';
import {inspectPreparation} from '../../candidate/preparation/readiness.mjs';
import {countsOf} from '../../candidate/scripts/test-run-profile-latency-v01.mjs';
const HERE=import.meta.dirname,ROOT=resolve(HERE,'../..'),group=process.argv[2],version=process.argv[3]??'01';
const name='latency SPEC02 syntactically valid receipt byte mismatch cannot authorize a later independent read';
const groups={unit:{files:['fixed-read-scope-v01.test.mjs'],count:11},integration:{files:['fixed-read-integration-v01.test.mjs'],count:14},cancel:{files:['m07-cancel-admission-v01.test.mjs','m07-latency-monitor.test.mjs','m07-latency-test-lifecycle.test.mjs','m07-latency-track.test.mjs'],count:47},storage:{files:['m07-latency-storage.test.mjs'],pattern:'^latency (?:lock|preflight_storage) failure disposes created real worker and preserves zero new calls$',count:2},t02:{files:['m07-latency-failure-priority.test.mjs'],pattern:'^'+name+'$',count:1}};
if(!groups[group]||!/^\d{2}$/.test(version)||group==='t02'&&version!=='01')throw new Error('Unknown fixed group or T02 retry');
const def=groups[group],priorLocal=[];
if(group==='t02'){
 // The frozen implementation plan requires one diagnostic T02 even if a local
 // group fails. Preserve every completed group's outcome; never grant adoption.
 for(const g of ['unit','integration','cancel','storage']){const reports=fs.readdirSync(HERE).filter(n=>n.startsWith(g+'-run-')&&fs.existsSync(join(HERE,n,'summary.json'))).sort();if(!reports.length)throw new Error('Local group not recorded: '+g);const r=JSON.parse(fs.readFileSync(join(HERE,reports.at(-1),'summary.json')));if(r.candidate_sha256_after!==candidateSnapshot().sha256)throw new Error('Current local code differs: '+g);priorLocal.push({group:g,status:r.status,record:reports.at(-1)+'/summary.json'});}
 const bytes=fs.readFileSync(join(ROOT,'candidate/test',def.files[0]));if(createHash('sha256').update(bytes).digest('hex')!=='62af545ec99dec543d9d8490eb6e30fcaead0af108698b1f419639f6eb26c21b')throw new Error('Original T02 file changed');
}
const dir=join(HERE,group+'-run-'+version);fs.mkdirSync(dir);const put=(n,v)=>fs.writeFileSync(join(dir,n),JSON.stringify(v,null,2)+'\n',{flag:'wx'});
const env={...process.env};for(const k of Object.keys(env))if(k.startsWith('N05_PHASE_')||k.startsWith('N05_DETAIL_'))delete env[k];
if(group==='t02'){
 const prep=inspectPreparation(ROOT);put('preparation.json',prep);if(prep.status!=='passed')throw new Error('Copy not ready');fs.mkdirSync(join(dir,'traces'));Object.assign(env,{N05_PHASE_ROOT:ROOT,N05_PHASE_TRACE_DIR:join(dir,'traces'),N05_PHASE_CASE_MAP:JSON.stringify({[name]:'T02'})});
}
const before=candidateSnapshot().sha256,args=['--test','--test-concurrency=1',...(def.pattern?['--test-name-pattern='+def.pattern]:[]),'--test-reporter=spec','--test-reporter-destination=stdout','--test-reporter=tap','--test-reporter-destination='+join(dir,'raw.tap'),...def.files.map(f=>join(ROOT,'candidate/test',f))];
put('start.json',{group,def,command:[process.execPath,...args],candidate_sha256:before,full_suite:false,actual_model_calls:0,actual_environment_or_transport_probes:0,automatic_retry:false});
if(group==='t02')put('prior-local-outcomes.json',{outcomes:priorLocal,diagnostic_only:true,can_authorize_full_suite_or_live:false,implementation_plan_requires_one_run_regardless_of_prior_outcomes:true});
const out=fs.openSync(join(dir,'raw.spec.txt'),'wx'),err=fs.openSync(join(dir,'raw.stderr.txt'),'wx');let stdout='',error=null;
const child=spawn(process.execPath,args,{cwd:ROOT,env,stdio:['ignore','pipe','pipe'],windowsHide:true});child.stdout.on('data',b=>{stdout+=b.toString();fs.writeSync(out,b);});child.stderr.on('data',b=>fs.writeSync(err,b));child.on('error',e=>{error=e.message;});put('process.json',{pid:child.pid,parent_pid:process.pid});console.log(JSON.stringify({group,status:'running',pid:child.pid,code_sha256:before}));
const ended=await new Promise(resolve=>child.on('close',(exit_code,signal)=>resolve({exit_code,signal})));fs.closeSync(out);fs.closeSync(err);
const counts=countsOf(stdout),tap=fs.existsSync(join(dir,'raw.tap'))?fs.readFileSync(join(dir,'raw.tap'),'utf8'):'',tapCounts=countsOf(tap.replace(/^# /gm,'')),after=candidateSnapshot().sha256;
const same=Object.keys(counts).every(k=>counts[k]===tapCounts[k]),pass=ended.exit_code===0&&!error&&counts.test_count===def.count&&counts.passed===def.count&&['failed','cancelled','skipped','todo'].every(k=>counts[k]===0)&&same&&before===after;
const result={status:pass?'passed_local_group':'failed_local_group',...ended,error,...counts,tap_counts:tapCounts,count_match:same,expected_count:def.count,candidate_sha256:before,candidate_sha256_after:after,full_suite:false,new_full_proof:null,actual_model_calls:0,actual_environment_or_transport_probes:0,automatic_retry:false};put('summary.json',result);console.log(JSON.stringify({group,...result}));process.exitCode=pass?0:1;
