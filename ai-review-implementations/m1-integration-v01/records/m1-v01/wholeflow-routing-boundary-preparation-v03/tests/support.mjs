import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {syncBuiltinESMExports} from 'node:module';
import child from 'node:child_process';
import net from 'node:net';
import http from 'node:http';
import https from 'node:https';
import {readPath,readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
export const H=resolve(import.meta.dirname,'..'),R=resolve(H,'..'),D=join(R,'wholeflow-routing-boundary-proposal-v01');
export const roots=[resolve(R,'../../../..')];
export const run=process.env.M1_PREPARATION_TEST_RUN;
assert.ok(run&&resolve(run).startsWith(H+process.platform.replace(/.*/,process.platform==='win32'?'\\':'/')),'Isolated run directory required');
export const parse=p=>JSON.parse(fs.readFileSync(p,'utf8'));
export const desc=p=>readPath(p,{roots}).descriptor;
export const read=r=>JSON.parse(readArtifact(r,{roots}));
export const attempts=[];
const denied=kind=>(...args)=>{attempts.push(kind);throw new Error('Forbidden local-proof operation: '+kind);};
for(const key of ['spawn','spawnSync','exec','execSync','execFile','execFileSync','fork'])child[key]=denied('child_process.'+key);
net.connect=denied('net.connect');net.createConnection=denied('net.createConnection');
for(const mod of [http,https])for(const key of ['request','get'])mod[key]=denied('network.'+key);
globalThis.fetch=denied('fetch');
const originalRead=fs.readFileSync;
fs.readFileSync=function(path,...args){if(/(?:^|[\\/])auth\.json$/i.test(String(path))){attempts.push('auth_read');throw new Error('Forbidden auth read');}return originalRead.call(this,path,...args);};
syncBuiltinESMExports();
export async function api(name='preparation.mjs'){
 const p=join(H,name);assert.ok(fs.existsSync(p),'Missing preparation implementation: '+name);return import(pathToFileURL(p));
}
export function fixture(name,value){const directory=join(run,'fixtures');fs.mkdirSync(directory,{recursive:true});const p=join(directory,name+'.json');fs.writeFileSync(p,JSON.stringify(value,null,2)+'\n',{flag:'wx'});return desc(p);}
export const output=name=>join(run,'outputs',name);
export const proofRef=()=>parse(process.env.M1_PREPARATION_PROOF_SUMMARY).proof;
export function assertLimits(value){for(const [key,expected] of Object.entries({R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,closed_trial_resume:false}))assert.equal(value[key],expected,key);}
