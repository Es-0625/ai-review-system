import fs from 'node:fs';
import {join} from 'node:path';
import {hash} from '../auxiliary-v01/common.mjs';
import {verifyEnvironmentTrace} from './environment-contract.mjs';

export function readCaseEvidence(directory,plan,c,collected,report){
 const errors=[],raw=[],traces={},identity={run_id:collected?.bindings?.run_id,shard_id:c.id,plan_sha256:collected?.bindings?.p2_plan_sha256};
 const read=(name,json=true)=>{try{const file=join(directory,name);if(fs.lstatSync(file).isSymbolicLink())throw new Error('alias');const b=fs.readFileSync(file);raw.push({path:name,bytes:b.length,sha256:hash(b)});return json?JSON.parse(b):b.toString('utf8');}catch{errors.push({code:'P2_EVIDENCE_UNAVAILABLE',path:name});return null;}};
 for(const stage of ['controller','helper_received','root','host']){
  const name='environment-'+stage+'.json',trace=read(name);traces[stage]=trace;
  if(!verifyEnvironmentTrace(trace,stage,plan.environment_contract,identity))errors.push({code:'P2_ENVIRONMENT_BINDING',stage});
 }
 const host=raw.find(r=>r.path==='environment-host.json');
 if(report?.environment_trace?.path!=='environment-host.json'||report.environment_trace.sha256!==host?.sha256)errors.push({code:'P2_ENVIRONMENT_REPORT_LINK'});
 let jobEvents=[];
 try{const text=read('job-events.jsonl',false);if(text===null)throw new Error();jobEvents=text.trimEnd().split('\n').map(JSON.parse);}catch{errors.push({code:'P2_ROLE_EVENTS_UNAVAILABLE'});}
 return {environment:{status:errors.some(e=>e.code.startsWith('P2_ENVIRONMENT')||e.code==='P2_EVIDENCE_UNAVAILABLE')?'failed':'passed',traces},jobEvents,errors,raw};
}
