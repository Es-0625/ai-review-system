// Local authored simulation only. No live/probe entry point is provided here.
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {strictParse} from '../src/contracts.mjs';
import {readArtifact,sha256} from '../src/artifacts.mjs';
import {createN05Transport} from '../transport/n05.mjs';
import {ROOT,loadControllerPlan} from '../controller-v05/plan.mjs';
import {preflightController} from '../controller-v05/preflight.mjs';
import {runControllerV05} from '../controller-v05/runner.mjs';
const [command,file,...extra]=process.argv.slice(2),cancel=new AbortController(),abort=()=>cancel.abort('user_interrupt');
process.on('SIGINT',abort);process.on('SIGTERM',abort);
try{
 if(extra.length||!file||!['--inspect','--simulate'].includes(command))throw new Error('Usage: node candidate/scripts/m07-routing-v05-controller.mjs --inspect|--simulate <local-config.json>. Only authored local simulation is allowed.');
 const config=strictParse(readFileSync(resolve(file)));
 if(!config||typeof config!=='object'||Array.isArray(config)||Object.keys(config).some(k=>!['directory','controlFile'].includes(k))||typeof config.directory!=='string')throw new Error('Local config requires directory and optional controlFile only; live/probe/policy overrides are forbidden.');
 const options={...config,protocol:'m07-0.5',executionMode:'simulation',signal:cancel.signal};
 let result;
 if(command==='--inspect')result=preflightController(options).record;
 else{
  const plan=loadControllerPlan();
  options.transportFactory=({slot,directory})=>createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:resolve(config.directory),runner:async({onEvent})=>{
   const p=plan.manifest.local_samples.find(s=>s.source_id===slot.source_id).answer,outputBytes=readArtifact({record_ref:resolve(ROOT,p.path),sha256:p.sha256,bytes:p.bytes},{roots:[ROOT]});
   await onEvent?.({type:'turn_started',dispatch_count:1});
   return {outputBytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0},usage:null};
  }});
  result=await runControllerV05(options);
 }
 console.log(JSON.stringify(result,null,2));process.exitCode=['passed','finished'].includes(result.status)?0:3;
}catch(error){console.error(error.message);process.exitCode=2;}
finally{process.removeListener('SIGINT',abort);process.removeListener('SIGTERM',abort);}
