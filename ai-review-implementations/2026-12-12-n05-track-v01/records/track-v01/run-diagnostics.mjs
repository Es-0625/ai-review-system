import fs from 'node:fs';import {join,resolve} from 'node:path';import {spawn} from 'node:child_process';
const HERE=import.meta.dirname,ROOT=resolve(HERE,'../..'),results=[];
for(const [version,root,sha] of [['prior',join(HERE,'baseline'),'7fa9935915bbc60852497ef2222b461bc77d4ea6258794619a1141845c91f1fe'],['shared',ROOT,'4d209d2813bebbd2b5a07e84b2c8ce2a6f2c10a90be9015daf85996c479aae9d']])for(const kind of ['H1','H2']){
 const out=join(HERE,'diagnostic-'+version+'-'+kind);fs.mkdirSync(out);const env={...process.env};for(const k of Object.keys(env))if(k.startsWith('N05_PHASE_')||k.startsWith('N05_DETAIL_'))delete env[k];
 const fd=fs.openSync(join(out,'raw.stdout.txt'),'wx'),fe=fs.openSync(join(out,'raw.stderr.txt'),'wx');
 const c=spawn(process.execPath,[join(HERE,'diagnostic-child.mjs'),root,kind,out],{cwd:ROOT,env,stdio:['ignore',fd,fe],windowsHide:true});let killed=false;const timer=setTimeout(()=>{killed=true;c.kill();},30000);
 const ended=await new Promise(r=>c.on('close',(code,signal)=>r({code,signal})));clearTimeout(timer);fs.closeSync(fd);fs.closeSync(fe);
 const observation=fs.existsSync(join(out,'observation.json'))?JSON.parse(fs.readFileSync(join(out,'observation.json'))):null;
 const expected=kind==='H1'?0:1,ok=!killed&&ended.code===expected&&ended.signal===null&&observation?.candidate_sha256===sha&&observation?.candidate_sha256_after===sha&&observation?.worker_thread_id===-1&&observation?.dispatches===0;
 const row={version,kind,...ended,expected_exit_code:expected,external_guard_fired:killed,status:ok?'expected_diagnostic_observation':'unexpected_diagnostic_result',candidate_sha256:sha,observation};fs.writeFileSync(join(out,'summary.json'),JSON.stringify(row,null,2)+'\n',{flag:'wx'});results.push(row);console.log(JSON.stringify({version,kind,status:row.status,exit_code:ended.code}));if(!ok)break;
}
fs.writeFileSync(join(HERE,'diagnostic-comparison.json'),JSON.stringify({scope:'controlled_local_diagnostics_not_product_tests',actual_model_calls:0,results},null,2)+'\n',{flag:'wx'});if(results.length!==4||results.some(r=>r.status!=='expected_diagnostic_observation'))process.exitCode=1;
