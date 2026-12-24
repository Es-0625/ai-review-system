import assert from 'node:assert/strict';import fs from 'node:fs';import fsp from 'node:fs/promises';import path from 'node:path';import {pathToFileURL} from 'node:url';import {syncBuiltinESMExports} from 'node:module';import child from 'node:child_process';import net from 'node:net';import http from 'node:http';import https from 'node:https';
export const B=path.resolve(import.meta.dirname,'..'),R=path.resolve(B,'..'),W=path.resolve(R,'../../../..'),run=process.env.M1_STAGE_BINDING_TEST_RUN,attempts=[];
assert.ok(run&&path.resolve(run).startsWith(B+path.sep));
const deny=kind=>(...args)=>{attempts.push(kind);throw new Error('Forbidden local operation: '+kind);};
for(const k of ['spawn','spawnSync','exec','execSync','execFile','execFileSync','fork'])child[k]=deny('child_process.'+k);
net.connect=deny('network');net.createConnection=deny('network');for(const m of [http,https])for(const k of ['get','request'])m[k]=deny('network');globalThis.fetch=deny('network');
const before=fs.readFileSync,beforeAsync=fsp.readFile;const check=p=>{if(/(?:^|[\\/])auth\.json$/i.test(String(p)))deny('auth_read')();};
fs.readFileSync=function(p,...args){check(p);return before.call(this,p,...args);};fsp.readFile=async function(p,...args){check(p);return beforeAsync.call(this,p,...args);};syncBuiltinESMExports();
export async function api(){const p=path.join(B,'binding.mjs');assert.ok(fs.existsSync(p),'New execution binding implementation required');return import(pathToFileURL(p));}
export function file(name,value){const p=path.join(run,name);fs.writeFileSync(p,typeof value==='string'?value:JSON.stringify(value,null,2)+'\n',{flag:'wx'});return p;}
export const limits={R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false};
export async function grantFixture(name){
 const a=await api(),i=a.currentInputs(),plan=a.desc(file(name+'-plan.json',a.buildPlan(i.sourceManifestRef,{live:true}))),quote='LOCAL SYNTHETIC FIXTURE: evaluate the fixed 156 conversations; not an actual user authorization.';
 const binding={preparation_coordinates:a.desc(file(name+'-coordinates.json',{synthetic:true})),plan_template:plan,source_manifest:i.sourceManifestRef,local_proof:i.probe.coordinates.local_proof,probe_result:i.pins.probe_result};
 const grant={schema_version:'M1-STAGE-EVALUATION-AUTHORIZATION-0.1',status:'APPROVED_FOR_FIXED156',scope:'whole_conversation_evaluation',live_evaluation:true,actual_execution_authority:true,source_kind:'explicit_user_message',user_message:a.desc(file(name+'-message.txt',quote)),authorization_quote:quote,planned_conversations:156,automatic_retries:0,model_switch:false,...binding,...limits};
 return {a,i,binding,grant,ref:()=>a.desc(file(name+'-grant.json',grant)),plan};
}
