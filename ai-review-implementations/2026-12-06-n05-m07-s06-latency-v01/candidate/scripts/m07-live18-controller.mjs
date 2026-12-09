import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {strictParse} from '../src/contracts.mjs';
import {parseArguments,validateConfig} from '../controller-v06/cli.mjs';
import {inspectLive18} from '../controller-v06/conditions.mjs';
import {probeLive18Environment} from '../controller-v06/environment.mjs';
import {runLive18Batch} from '../controller-v06/runner.mjs';
const cancel=new AbortController(),abort=()=>cancel.abort('user_interrupt');process.on('SIGINT',abort);process.on('SIGTERM',abort);
try{
 const {command,file}=parseArguments(process.argv.slice(2)),options={...validateConfig(command,strictParse(readFileSync(resolve(file)))),signal:cancel.signal};
 const result=command==='--inspect'?inspectLive18(options).record:command==='--probe-environment'?await probeLive18Environment(options):await runLive18Batch(options);
 console.log(JSON.stringify(result,null,2));process.exitCode=['passed','finished'].includes(result.status)?0:3;
}catch(error){console.error(error.message);process.exitCode=2;}finally{process.removeListener('SIGINT',abort);process.removeListener('SIGTERM',abort);}
