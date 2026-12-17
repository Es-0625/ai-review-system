import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
import {join,resolve,dirname} from 'node:path';
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
const root=resolve(import.meta.dirname,'..'),label=process.argv[2],tests=process.argv.slice(3);
if(!/^[a-z][a-z0-9-]*$/.test(label??'')||!tests.length)throw new Error('Explicit unique proof label and tests required');
const directory=join(root,'proof',label);if(existsSync(directory))throw new Error('Proof is single use');mkdirSync(directory,{recursive:true});
const expectedTests=process.env.OVERLAY_EXPECTED_TESTS===undefined?null:Number(process.env.OVERLAY_EXPECTED_TESTS);
if(expectedTests!==null&&(!Number.isSafeInteger(expectedTests)||expectedTests<1))throw new Error('Invalid fixed expected test count');
const hash=b=>createHash('sha256').update(b).digest('hex');
const descriptor=p=>{const b=readFileSync(p);return {record_ref:p,sha256:hash(b),bytes:b.length};};
const files=new Set(),visit=p=>{p=resolve(p);if(files.has(p))return;files.add(p);if(!p.endsWith('.mjs'))return;const t=readFileSync(p,'utf8');for(const m of t.matchAll(/(?:from\s*|import\s*\(\s*|new URL\(\s*|\bread\(\s*|\breadBound\(\s*)['"](\.[^'"]+)['"]/g)){const next=resolve(dirname(p),m[1]);if(existsSync(next))visit(next);}};
for(const t of tests)visit(join(root,t));visit(import.meta.filename);
for(const n of ['bindings.json','source-lock.json','pins.mjs','evidence-direction.txt'])if(existsSync(join(root,n)))files.add(join(root,n));
if(existsSync(join(root,'source-lock.json')))for(const ref of JSON.parse(readFileSync(join(root,'source-lock.json'))).sources)files.add(ref.record_ref);
for(const [test,version] of [['tests/red-v01-mixed.test.mjs','v01'],['tests/red-v02-cancel.test.mjs','v02']])if(tests.includes(test)){
 const prior=resolve(root,'../wholeflow-prompt-overlay-'+version);
 for(const name of ['bindings.json','source-lock.json','pins.mjs'])files.add(join(prior,name));
 for(const ref of JSON.parse(readFileSync(join(prior,'source-lock.json'))).sources)files.add(ref.record_ref);
}
// Dynamic plan prompt filenames are explicit; no directory or descriptor-graph crawl.
for(const n of ['shared-mandatory-rules.txt','shared-output-checks.txt','candidate-review.txt'])files.add(resolve(root,'../general-m07-candidate-proposal-v02/plan/prompts',n));
const before=[...files].sort().map(descriptor),args=['--test','--test-reporter=tap','--test-concurrency=1',...tests];
const snapshots=join(directory,'source-snapshot');mkdirSync(snapshots);const sourceSnapshots=before.map((ref,i)=>{const path=join(snapshots,String(i+1).padStart(3,'0')+'.bin');writeFileSync(path,readFileSync(ref.record_ref),{flag:'wx'});return {source:ref,snapshot:descriptor(path)};});
writeFileSync(join(directory,'plan.json'),JSON.stringify({label,cwd:root,executable:descriptor(process.execPath),args,expected_tests:expectedTests,sources:before,source_snapshots:sourceSnapshots,automatic_retries:0},null,2)+'\n',{flag:'wx'});
writeFileSync(join(directory,'fixture-origin.json'),JSON.stringify({fixture_scope:'All fixtures under this proof directory are authored local synthetic test data, including live-shaped receipt fields. They are not actual evaluation output or authority.',actual_model_calls:0,auth_probe_model_executed:false},null,2)+'\n',{flag:'wx'});
const journal=join(directory,'local-call-journal.jsonl');writeFileSync(journal,'',{flag:'wx'});
const result=spawnSync(process.execPath,args,{cwd:root,encoding:'utf8',windowsHide:true,env:{...process.env,OVERLAY_FIXTURE_ROOT:join(directory,'fixtures'),OVERLAY_LOCAL_CALL_JOURNAL:journal},maxBuffer:20*1024*1024});
writeFileSync(join(directory,'stdout.tap'),result.stdout??'',{flag:'wx'});writeFileSync(join(directory,'stderr.txt'),result.stderr??'',{flag:'wx'});
const after=before.map(ref=>descriptor(ref.record_ref)),stable=JSON.stringify(before)===JSON.stringify(after);
const metric=name=>Number(result.stdout?.match(new RegExp('^# '+name+' (\\d+)$','m'))?.[1]??NaN),tap={tests:metric('tests'),pass:metric('pass'),fail:metric('fail'),cancelled:metric('cancelled'),skipped:metric('skipped'),todo:metric('todo')};
const planMatches=expectedTests===null||tap.tests===expectedTests,localCalls=readFileSync(journal,'utf8').trim().split('\n').filter(Boolean).length;
const summary={label,exit_code:result.status,signal:result.signal,error:result.error?.message??null,tap,expected_test_count_matches:planMatches,source_count:before.length,sources_unchanged:stable,stdout:descriptor(join(directory,'stdout.tap')),stderr:descriptor(join(directory,'stderr.txt')),after,local_runner_invocations:localCalls,local_call_journal:descriptor(journal),actual_model_calls:0,live_auth_probe_prepare_execute:false};
writeFileSync(join(directory,'result.json'),JSON.stringify(summary,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({label,exit_code:result.status,sources_unchanged:stable,source_count:before.length,stdout:summary.stdout.record_ref,stderr_bytes:summary.stderr.bytes}));
console.log(result.stdout);process.exitCode=result.status===0&&stable&&planMatches?0:1;
