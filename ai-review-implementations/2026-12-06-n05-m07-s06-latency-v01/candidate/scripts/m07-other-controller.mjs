import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {strictParse} from '../src/contracts.mjs';
import {readArtifact,sha256} from '../src/artifacts.mjs';
import {runControllerV04} from '../controller-v04/runner.mjs';
import {createN05Transport} from '../transport/n05.mjs';
import {ROOT,loadControllerPlan} from '../controller-v04/plan.mjs';
import {preflightController} from '../controller-v04/preflight.mjs';
import {probeControllerEnvironment} from '../controller-v04/environment.mjs';
const [command,file,...extra]=process.argv.slice(2),cancellation=new AbortController(),abort=()=>cancellation.abort('user_interrupt');
process.on('SIGINT',abort);process.on('SIGTERM',abort);
try{
 if(extra.length||!file||!['--inspect','--probe','--run'].includes(command))throw new Error('Usage: node candidate/scripts/m07-other-controller.mjs --inspect|--probe|--run <config.json>');
 const options=strictParse(readFileSync(resolve(file)));let result;
 if(command==='--probe')result=await probeControllerEnvironment({...options,signal:cancellation.signal});
 else{
  if(options.protocol!=='m07-0.4'||Object.keys(options).some(k=>!['protocol','directory','planDirectory','executionMode','controlFile','authorizationRef','environmentEvidenceRef','localCheckRef'].includes(k)))throw new Error('Run/inspect requires m07-0.4 and explicit run-only options');
  if(command==='--inspect')result=preflightController({...options,signal:cancellation.signal}).record;
  else{
   if(options.executionMode==='simulation'){
    const plan=loadControllerPlan(options.planDirectory);
    options.transportFactory=({slot,directory})=>createN05Transport({executionMode:'simulation',artifactDirectory:directory,workingDirectory:resolve(options.directory),runner:async({onEvent})=>{
     const p=plan.manifest.local_samples.find(s=>s.source_id===slot.source_id).answer,outputBytes=readArtifact({record_ref:resolve(ROOT,p.path),sha256:p.sha256,bytes:p.bytes},{roots:[ROOT]});
     await onEvent?.({type:'turn_started',dispatch_count:1});return {outputBytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,terminal_event_observed:true,start_uncertain:false,output_present:true,output_sha256:sha256(outputBytes),automatic_retries:0},usage:null};
    }});
   }
   result=await runControllerV04({...options,signal:cancellation.signal});
  }
 }
 console.log(JSON.stringify(result,null,2));process.exitCode=['passed','finished'].includes(result.status)?0:3;
}catch(error){console.error(error.message);process.exitCode=2;}
finally{process.removeListener('SIGINT',abort);process.removeListener('SIGTERM',abort);}
