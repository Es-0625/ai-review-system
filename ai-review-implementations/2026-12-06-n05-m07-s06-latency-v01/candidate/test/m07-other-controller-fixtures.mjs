import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {ArtifactStore,jsonBytes,readPath,sha256} from '../src/artifacts.mjs';
import {createN05Transport} from '../transport/n05.mjs';
export const ROOT=resolve(import.meta.dirname,'../..'),planDirectory=join(ROOT,'controller-plan-v04');
export const read=p=>JSON.parse(fs.readFileSync(p));
export const ref=p=>readPath(p,{roots:[ROOT]}).descriptor;
export function directory(){const base=join(ROOT,'records/other-controller-v04/tests');fs.mkdirSync(base,{recursive:true});return fs.mkdtempSync(join(base,'case-'));}
export async function api(name){const path=join(ROOT,'candidate/controller-v04',name+'.mjs');assert.ok(fs.existsSync(path),'Missing controller 0.4 module '+name);return import(pathToFileURL(path).href);}
export async function run(options){const module=await api('runner');assert.equal(typeof module.runControllerV04,'function','Missing runControllerV04 API');return module.runControllerV04(options);}
export async function setup({alter,wireChange,after,pending=false,fail=false}={}){
 const dir=directory(),calls=[],inputs=[];
 const transportFactory=({slot,directory:transportDirectory})=>createN05Transport({executionMode:'simulation',artifactDirectory:transportDirectory,workingDirectory:dir,runner:async args=>{
  calls.push(slot.slot_id);inputs.push(args);await args.onEvent?.({type:'turn_started',method:'turn/start',dispatch_count:1});
  let answer=read(join(ROOT,'plan-v04/samples',slot.source_id+'.meaning.json'));if(alter)answer=alter(answer,slot);
  const outputBytes=Buffer.isBuffer(answer)?answer:jsonBytes(answer);
  if(pending)await new Promise((done,reject)=>{const timer=setTimeout(()=>reject(new Error('Synthetic pending transport was not interrupted')),2000);args.signal.addEventListener('abort',()=>{clearTimeout(timer);done();},{once:true});after?.(slot,args);});else await after?.(slot,args);
  const transport={kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0};wireChange?.(transport,slot);
  const response={outputBytes,transport,usage:null};if(fail){const error=new Error('Primary synthetic transport failure');error.response=response;throw error;}return response;
 }});
 return {directory:dir,calls,inputs,options:{protocol:'m07-0.4',planDirectory,directory:dir,executionMode:'simulation',transportFactory}};
}
export async function control(f,action='none',authorized=true){const module=await api('plan');assert.equal(typeof module.loadControllerPlan,'function','Missing loadControllerPlan API');const file=join(f.directory,'control.json');fs.writeFileSync(file,jsonBytes({schema_version:'N05-M07-CONTROLLER-CONTROL-0.4',action,authorized,plan_sha256:module.loadControllerPlan(planDirectory).plan_sha256,revision:1}));return file;}
export function substitute(record,change,store){const copy=structuredClone(record);change(copy);return store.append('substituted',copy);}
export {fs,join,ArtifactStore,jsonBytes,sha256};
