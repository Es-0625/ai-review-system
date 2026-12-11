// Invoke the frozen CLI once per explicit stage. Captured outputs are never rewritten.
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
const HERE=resolve(import.meta.dirname,'..'),read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const binding=read(join(HERE,'records/run-binding.json')),{ROOT,directory}=binding;
const [stage,batch,...extra]=process.argv.slice(2);
if(extra.length||!['probe','inspect','batch'].includes(stage)||!['EP01','EP02','EP03'].includes(batch))throw new Error('One explicit probe/inspect/batch stage and EP01/02/03 required');
const command={probe:'--probe-environment',inspect:'--inspect',batch:'--run-batch'}[stage];
const output=join(HERE,'records',batch+'-'+stage),sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const save=(name,value)=>fs.writeFileSync(output+name,JSON.stringify(value,null,2)+'\n',{flag:'wx'});
if(fs.existsSync(output+'-started.json'))throw new Error('Already attempted; no automatic retry');
const previous=batch==='EP01'?null:'EP0'+(Number(batch.slice(-1))-1);
if(previous){const prior=read(join(HERE,'records',previous+'-batch-summary.json'));if(prior.child_exit_code!==0||prior.status!=='finished'||prior.validity!=='passed'||prior.valid_rows!==6)throw new Error('Prior batch is not fully valid');}
let config=join(directory,batch+'-probe-config.json');
if(stage!=='probe'){
 const observed=read(join(HERE,'records',batch+'-probe-summary.json'));
 if(observed.child_exit_code!==0||observed.status!=='passed'||observed.actual_model_calls!==0||observed.spawn_count!==1||!observed.environmentEvidenceRef)throw new Error('Probe not valid; no evaluation');
 config=join(directory,batch+'-run-config.json');
 const original=read(join(directory,batch+'-probe-config.json')),content=Buffer.from(JSON.stringify({...original,environmentEvidenceRef:observed.environmentEvidenceRef},null,2)+'\n');
 if(fs.existsSync(config)){if(!fs.readFileSync(config).equals(content))throw new Error('Existing run config differs');}else fs.writeFileSync(config,content,{flag:'wx'});
 if(stage==='batch'){const checked=read(join(HERE,'records',batch+'-inspect-summary.json'));if(checked.child_exit_code!==0||checked.status!=='passed')throw new Error('Current readiness inspection did not pass');}
}
const args=[join(ROOT,'candidate/scripts/m07-s06-live.mjs'),command,config];
save('-started.json',{stage,batch,started_at:new Date().toISOString(),command:[process.execPath,...args],automatic_retry:false,config_sha256:sha(fs.readFileSync(config))});
const stdout=fs.openSync(output+'-stdout.json','wx'),stderr=fs.openSync(output+'-stderr.txt','wx');
let child;
try{child=spawn(process.execPath,args,{cwd:ROOT,windowsHide:true,stdio:['ignore',stdout,stderr]});}
finally{fs.closeSync(stdout);fs.closeSync(stderr);}
const observed=await new Promise(resolve=>{let error=null;child.on('error',e=>{error={code:e.code??null,message:e.message};});child.on('close',(code,signal)=>resolve({code,signal,error}));});
let result=null,parseError=null;try{result=read(output+'-stdout.json');}catch(error){parseError=error.message;}
const descriptor=file=>{const bytes=fs.readFileSync(file);return {record_ref:file,sha256:sha(bytes),bytes:bytes.length};};
const summary={stage,batch,finished_at:new Date().toISOString(),child_exit_code:observed.code,child_signal:observed.signal,child_error:observed.error,parse_error:parseError,status:result?.status??'unavailable',validity:result?.validity??null,actual_model_calls:result?.actual_model_calls??null,spawn_count:result?.spawn_count??null,valid_rows:result?.rows?.filter(r=>r.status==='completed'&&r.validity==='passed').length??0,rows:result?.rows?.map(r=>({slot_id:r.slot_id,source_id:r.source_id,status:r.status,validity:r.validity,actual_model_calls:r.actual_model_calls,error:r.error??null}))??[],environmentEvidenceRef:result?.environmentEvidenceRef??null,artifact:result?.artifact??null,errors:result?.errors??[],stdout:descriptor(output+'-stdout.json'),stderr:descriptor(output+'-stderr.txt'),automatic_retry:false};
save('-summary.json',summary);
console.log(JSON.stringify(summary));
process.exitCode=observed.code===0&&observed.signal===null&&observed.error===null&&!parseError&&['passed','finished'].includes(summary.status)?0:1;
