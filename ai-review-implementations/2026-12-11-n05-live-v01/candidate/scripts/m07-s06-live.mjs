import {readPath} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {ROOT} from '../controller-s06-live-v01/plan.mjs';
import {parseArguments,validateConfig} from '../controller-s06-live-v01/cli.mjs';
import {inspectLive18} from '../controller-s06-live-v01/conditions.mjs';
import {probeLive18Environment} from '../controller-s06-live-v01/environment.mjs';
import {runLive18Batch} from '../controller-s06-live-v01/runner.mjs';
try{
 const {command,file}=parseArguments(process.argv.slice(2));
 const options=validateConfig(command,strictParse(readPath(file,{roots:[ROOT],baseDirectory:ROOT}).bytes));
 let result;
 if(command==='--inspect'){const checked=await inspectLive18(options);await checked.monitor?.dispose();result=checked.record;}
 else if(command==='--probe-environment')result=await probeLive18Environment(options);
 else result=await runLive18Batch(options);
 console.log(JSON.stringify(result,null,2));process.exitCode=['passed','finished'].includes(result.status)?0:1;
}catch(error){console.error(error.message);process.exitCode=1;}
