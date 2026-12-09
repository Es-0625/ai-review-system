import {spawnSync} from 'node:child_process';
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {createHash} from 'node:crypto';
const root=resolve(import.meta.dirname,'..'),exe='<USER_HOME>/AppData/Local/Programs/OpenAI/Codex/bin/codex.exe';
const allowed=new Set(['--version','--help','login --help','login status','app-server --help','app-server generate-json-schema --help']);
const args=process.argv.slice(2);
const schemaOnly=args.length===5&&args[0]==='app-server'&&args[1]==='generate-json-schema'&&args[2]==='--experimental'&&args[3]==='--out'&&resolve(args[4])===join(root,'protocol-schema');
if(!allowed.has(args.join(' '))&&!schemaOnly)throw new Error('Inspection allowlist rejected command');
const sha=b=>createHash('sha256').update(b).digest('hex');
const started_at=new Date().toISOString(),r=spawnSync(exe,args,{cwd:root,windowsHide:true,shell:false,encoding:'utf8',maxBuffer:2*1024*1024});
// Do not echo credentials or identity if a CLI emits them in status diagnostics.
const clean=s=>(s??'').replace(/\b(Bearer|Basic)\s+\S+/gi,'$1 [REDACTED]').replace(/\bsk-[A-Za-z0-9_-]+/g,'[REDACTED]').replace(/\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b/gi,'[EMAIL REDACTED]');
const value={kind:'actual_installed_cli_inspection',started_at,ended_at:new Date().toISOString(),executable:exe,executable_sha256:sha(readFileSync(exe)),args,exit_code:r.status,signal:r.signal,error:r.error?.message??null,stdout:clean(r.stdout),stderr:clean(r.stderr),raw_stdout_sha256:sha(r.stdout??''),raw_stderr_sha256:sha(r.stderr??''),evaluation_model_calls:0};
const name=args.join('-').replace(/[^a-z0-9-]/gi,'')+'-'+Date.now()+'.json';
writeFileSync(join(root,'records',name),JSON.stringify(value,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({record:name,exit_code:r.status,stdout:value.stdout,stderr:value.stderr}));process.exitCode=r.status??1;
