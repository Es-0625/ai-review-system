import {spawnSync} from 'node:child_process';
import {mkdirSync,readdirSync,writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join,resolve} from 'node:path';
import {randomUUID} from 'node:crypto';
const root=fileURLToPath(new URL('../../',import.meta.url));
const tag=(process.argv[2]??'suite').replace(/[^a-z0-9-]/gi,'-');
const requested=process.argv.slice(3);
const paths=requested.length?requested.map(p=>resolve(root,p)):readdirSync(join(root,'candidate/test')).filter(p=>p.endsWith('.test.mjs')).map(p=>join(root,'candidate/test',p));
const started=new Date().toISOString(),result=spawnSync(process.execPath,['--test',...paths],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024});
const id=tag+'-'+Date.now()+'-'+randomUUID().slice(0,8);const dir=join(root,'records/test-runs');mkdirSync(dir,{recursive:true});
const record={id,started_at:started,command:[process.execPath,'--test',...paths],exit_code:result.status,signal:result.signal,error:result.error?.message??null,stdout:result.stdout??'',stderr:result.stderr??'',actual_model_calls:0};
writeFileSync(join(dir,id+'.json'),JSON.stringify(record,null,2)+'\n',{flag:'wx'});
writeFileSync(join(dir,id+'.txt'),record.stdout+record.stderr,{flag:'wx'});
process.stdout.write(record.stdout+record.stderr);console.log('PRESERVED_TEST_RECORD '+join(dir,id+'.json'));
process.exitCode=typeof result.status==='number'?result.status:1;

