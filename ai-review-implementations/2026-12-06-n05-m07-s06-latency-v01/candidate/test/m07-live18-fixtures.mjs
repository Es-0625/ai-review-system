// Synthetic test-only data. Never captures user consent or invokes runtime/auth/network.
import assert from 'node:assert/strict';
import test from 'node:test';
import fs from 'node:fs';
import cp from 'node:child_process';
import http from 'node:http';
import https from 'node:https';
import net from 'node:net';
import tls from 'node:tls';
import {syncBuiltinESMExports} from 'node:module';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {ArtifactStore,readPath,jsonBytes,sha256} from '../src/artifacts.mjs';
import {candidateSnapshot} from '../evaluation/preflight.mjs';
import {createN05Transport} from '../transport/n05.mjs';
export {fs,join,resolve,readPath,jsonBytes,sha256,candidateSnapshot,ArtifactStore,syncBuiltinESMExports};
export const ROOT=resolve(import.meta.dirname,'../..'),ORIGIN='authored_synthetic_live18_test_not_user_consent_or_model_result';
const restores=[],forbidden=[];
function forbid(object,key){const value=object[key];restores.push(()=>object[key]=value);object[key]=()=>{forbidden.push(key);throw new Error('Forbidden real process/network/auth in local live18 tests: '+key);};}
for(const key of ['spawn','spawnSync','exec','execSync','execFile','execFileSync','fork'])forbid(cp,key);
for(const object of [http,https])for(const key of ['request','get'])forbid(object,key);
for(const object of [net,tls])forbid(object,'connect');forbid(net,'createConnection');forbid(globalThis,'fetch');syncBuiltinESMExports();
test.after(()=>{for(const restore of restores)restore();syncBuiltinESMExports();assert.deepEqual(forbidden,[]);});
export const read=p=>JSON.parse(fs.readFileSync(typeof p==='string'?p:p.record_ref));
export const ref=p=>readPath(p,{roots:[ROOT]}).descriptor;
export async function api(name){const file=join(ROOT,'candidate/controller-v06',name+'.mjs');assert.ok(fs.existsSync(file),'Missing live18 '+name+' implementation');return import(pathToFileURL(file).href);}
export function dir(){const base=join(ROOT,'records/live-connection-v01/tests');fs.mkdirSync(base,{recursive:true});return fs.mkdtempSync(join(base,'case-'));}
export function put(value,directory,name='value.json'){const file=join(directory,name);fs.writeFileSync(file,typeof value==='string'?value:jsonBytes(value),{flag:'wx'});return ref(file);}
export async function fixture({alter,unknown=false,pending,rawEvent}={}){
 const p=await api('plan'),plan=p.loadLive18Plan(),directory=dir(),calls=[],inputs=[],controlFile=join(directory,'control.json');
 const requestRef=ref(join(ROOT,'records/live-connection-v01/current-user-request.md'));
 const control={schema_version:'N05-M07-LIVE18-CONTROL-0.6',action:'none',authorized:true,revision:1,plan_sha256:plan.plan_sha256,candidate_sha256:candidateSnapshot().sha256,directory,request:requestRef};
 fs.writeFileSync(controlFile,jsonBytes(control));put({origin:ORIGIN,actual_model_calls:0},directory,'synthetic-origin.json');
 const options={executionMode:'simulation',directory,controlFile,requestRef,batchId:'EP01',transportFactory:({slot,directory:td})=>createN05Transport({executionMode:'simulation',artifactDirectory:td,workingDirectory:directory,runner:async args=>{
  calls.push(slot.slot_id);inputs.push(args);
  if(unknown){const error=new Error('Synthetic dispatched state unavailable');error.record={kind:'synthetic_app_server_transport',status:'failed',spawn_count:0,turn_start_dispatch_count:null,turn_start_acknowledged_count:null,start_uncertain:true,terminal_event_observed:false,automatic_retries:0};throw error;}
  await args.onEvent?.({type:'turn_started',dispatch_count:1});if(pending)await pending({args,slot,controlFile,control,directory});
  const assessment=read(join(ROOT,'plan-v05/samples',slot.source_id+'.meaning.json'));if(alter)alter(assessment,slot);
  const outputBytes=jsonBytes(assessment);
  return {outputBytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0},usage:null};
 }})};
 if(rawEvent)options.onEvent=e=>rawEvent({event:e,controlFile,control,directory});
 return {plan,directory,calls,inputs,options,control,controlFile};
}
export function changeControl(f,patch){fs.writeFileSync(f.controlFile,jsonBytes({...f.control,...patch}));}
export async function run(f,batchId='EP01'){return (await api('runner')).runLive18Batch({...f.options,batchId});}
