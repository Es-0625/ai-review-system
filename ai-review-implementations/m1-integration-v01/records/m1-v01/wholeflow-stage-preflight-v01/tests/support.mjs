import assert from 'node:assert/strict';import fs from 'node:fs';import fsp from 'node:fs/promises';import path from 'node:path';import {pathToFileURL} from 'node:url';import {syncBuiltinESMExports} from 'node:module';import child from 'node:child_process';import net from 'node:net';import http from 'node:http';import https from 'node:https';
export const P=path.resolve(import.meta.dirname,'..'),R=path.resolve(P,'..'),E=path.join(R,'wholeflow-stage-evaluation-v01'),W=path.resolve(R,'../../../..'),run=process.env.M1_STAGE_PREFLIGHT_TEST_RUN;
assert.ok(run&&path.resolve(run).startsWith(P+path.sep));export const attempts=[];
const deny=kind=>(...args)=>{attempts.push(kind);throw new Error('Forbidden local operation: '+kind);};
for(const k of ['spawn','spawnSync','exec','execSync','execFile','execFileSync','fork'])child[k]=deny('child_process.'+k);
net.connect=deny('network');net.createConnection=deny('network');for(const m of [http,https])for(const k of ['get','request'])m[k]=deny('network');globalThis.fetch=deny('network');
const before=fs.readFileSync,beforeAsync=fsp.readFile;
const check=p=>{if(/(?:^|[\\/])auth\.json$/i.test(String(p)))deny('auth_read')();};
fs.readFileSync=function(p,...args){check(p);return before.call(this,p,...args);};fsp.readFile=async function(p,...args){check(p);return beforeAsync.call(this,p,...args);};syncBuiltinESMExports();
export const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
export async function api(name='preparation.mjs'){const p=path.join(P,name);assert.ok(fs.existsSync(p),'New preparation implementation required: '+name);return import(pathToFileURL(p));}
export function fixture(name,value){const p=path.join(run,name+'.json');fs.writeFileSync(p,JSON.stringify(value,null,2)+'\n',{flag:'wx'});return p;}
export function limits(value){for(const [k,v]of Object.entries({R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false}))assert.equal(value[k],v,k);}
