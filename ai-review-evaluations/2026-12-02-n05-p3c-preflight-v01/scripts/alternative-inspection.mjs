import {spawnSync} from 'node:child_process';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {createHash} from 'node:crypto';
const root=resolve(import.meta.dirname,'..'),exe='C:/Program Files/WindowsApps/OpenAI.Codex_26.1120.6357.0_x64__2p2nqsd0c76g0/app/resources/codex.exe',rows=[];
for(const args of [['--version'],['app-server','--help']]){const r=spawnSync(exe,args,{cwd:root,encoding:'utf8',windowsHide:true,shell:false});rows.push({args,exit_code:r.status,stdout:r.stdout??'',stderr:r.stderr??''});}
const result={kind:'installed_alternative_read_only_inspection',observed_at:new Date().toISOString(),path:exe,sha256:createHash('sha256').update(readFileSync(exe)).digest('hex'),candidate_path_modified:false,installed:false,evaluation_model_calls:0,rows};
writeFileSync(join(root,'records','alternative-cli.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({path:exe,version:rows[0].stdout,exit_codes:rows.map(x=>x.exit_code)}));
