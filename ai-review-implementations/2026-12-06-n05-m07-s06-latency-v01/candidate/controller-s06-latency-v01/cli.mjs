// Fixed local authored samples through the real latency Worker/transport path.
// No operational runtime, environment probe, authority creation, or retry.
import {readArtifact,sha256} from '../src/artifacts.mjs';
import {join} from 'node:path';
import {createN05Transport} from '../transport-latency-v01/n05.mjs';
import {ROOT,requireValue,loadLive18Plan,runDirectory} from './plan.mjs';
import {runLive18Batch} from './runner.mjs';
import {inspectLive18} from './conditions.mjs';
export function parseArguments(args){
 const [command,file,...extra]=args;
 requireValue(extra.length===0&&typeof file==='string'&&file.trim()&&['--inspect','--run-batch'].includes(command),'Usage: --inspect|--run-batch <local-config.json>; one explicit local batch only');
 return {command,file};
}
export function validateConfig(config){
 const keys=['directory','batchId','requestRef','controlFile'];
 requireValue(config&&typeof config==='object'&&!Array.isArray(config)&&Object.keys(config).length===keys.length&&Object.keys(config).every(k=>keys.includes(k))&&['EP01','EP02','EP03'].includes(config.batchId)&&typeof config.controlFile==='string'&&config.controlFile.trim(),'Closed local configuration requires directory batchId requestRef controlFile; overrides forbidden');
 runDirectory(config.directory);const r=config.requestRef;
 requireValue(r&&Object.keys(r).sort().join(',')==='bytes,record_ref,sha256'&&typeof r.record_ref==='string'&&/^[a-f0-9]{64}$/.test(r.sha256??'')&&Number.isSafeInteger(r.bytes)&&r.bytes>=0,'Malformed closed request artifact');
 return {...config,executionMode:'simulation'};
}
export async function runLocalCommand(command,config){
 requireValue(['--inspect','--run-batch'].includes(command),'Only explicit local inspection or one batch is enabled');
 const options=validateConfig(config);
 options.transportFactory=({slot,directory})=>createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:options.directory,runner:async args=>{
  await args.beforeDispatch();args.finalCheck();
  await args.onEvent?.({type:'turn_started',dispatch_count:1});
  const plan=loadLive18Plan(),sample=plan.base.manifest.local_samples.find(s=>s.source_id===slot.source_id).answer;
  const outputBytes=readArtifact({record_ref:join(ROOT,sample.path),sha256:sample.sha256,bytes:sample.bytes},{roots:[ROOT]});
  return {outputBytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0},usage:null};
 }});
 if(command==='--run-batch')return runLive18Batch(options);
 const inspected=await inspectLive18(options);await inspected.monitor?.dispose();return inspected.record;
}
