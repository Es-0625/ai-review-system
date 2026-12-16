import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdirSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';

const [label,...args]=process.argv.slice(2);
assert.match(label??'',/^[a-z0-9-]+$/);assert.ok(args.length);
const directory=join(import.meta.dirname,'attempts',label);
mkdirSync(join(import.meta.dirname,'attempts'),{recursive:true});mkdirSync(directory);
const started_at=new Date().toISOString();
const result=spawnSync(process.execPath,args,{cwd:import.meta.dirname,encoding:'utf8',
 env:{...process.env,BASELINE_CONTRACT_ATTEMPT:directory},maxBuffer:16*1024*1024});
writeFileSync(join(directory,'stdout.tap'),result.stdout??'',{flag:'wx'});
writeFileSync(join(directory,'stderr.txt'),result.stderr??'',{flag:'wx'});
const counts={};for(const key of ['tests','pass','fail','cancelled','skipped','todo']){
 const m=(result.stdout??'').match(new RegExp('^# '+key+' (\\d+)$','m'));if(m)counts[key]=Number(m[1]);
}
const record={label,node:process.version,args,started_at,finished_at:new Date().toISOString(),
 actual_exit:result.status,signal:result.signal,spawn_error:result.error?.message??null,counts,
 actual_model_calls:0,automatic_retries:0,note:'Local command only; each attempt directory is created exclusively and retained.'};
writeFileSync(join(directory,'command.json'),JSON.stringify(record,null,2)+'\n',{flag:'wx'});
process.stdout.write(result.stdout??'');process.stderr.write(result.stderr??'');console.log(JSON.stringify(record));
process.exitCode=result.status??1;
