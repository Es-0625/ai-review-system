import {readFile,writeFile,stat} from 'node:fs/promises';
import {execFile} from 'node:child_process';
import {promisify} from 'node:util';
import {CODEX,sha256} from '../candidate/transport/codex.mjs';
const version=await promisify(execFile)(CODEX,['--version'],{windowsHide:true,encoding:'utf8'});
const files=[];
for(const file of [process.execPath,CODEX])files.push({path:file,bytes:(await stat(file)).size,sha256:sha256(await readFile(file))});
const environment={kind:'local_environment_before_f01_multiturn',date:'2026-12-01',timezone:'Asia/Seoul',versions:{node:process.version,codex:version.stdout.trim()},files,install_performed:false,configuration_changed:false,model:'gpt-6.2-astra',reasoning_effort:'xhigh',service_tier:'default',cost_policy:'record_only',user_final_semantic:'not_run'};
await writeFile('records/environment-before-live.json',JSON.stringify(environment,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({environment:'recorded',versions:environment.versions,files:files.length,actual_model_calls:0}));

