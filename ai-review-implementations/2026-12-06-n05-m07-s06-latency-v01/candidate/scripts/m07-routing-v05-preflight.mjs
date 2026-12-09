// Pre-inference connection checks only. No controller/runner import or live
// execution/authorization command exists in this CLI.
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {strictParse} from '../src/contracts.mjs';
import {requireValue} from '../controller-v05/plan.mjs';
import {preflightController} from '../controller-v05/preflight.mjs';
import {probeControllerEnvironment} from '../controller-v05/environment.mjs';
const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
const artifact=x=>object(x)&&Object.keys(x).sort().join(',')==='bytes,record_ref,sha256'&&typeof x.record_ref==='string'&&x.record_ref.trim()&&/^[a-f0-9]{64}$/.test(x.sha256??'')&&Number.isSafeInteger(x.bytes)&&x.bytes>=0;
export function parsePreflightArguments(args){const [command,file,...extra]=args;requireValue(!extra.length&&typeof file==='string'&&file.trim()&&['--inspect','--probe'].includes(command),'Usage: node candidate/scripts/m07-routing-v05-preflight.mjs --inspect|--probe <config.json>; execution is not available');return {command,file};}
export function validatePreflightConfig(command,config){
 requireValue(['--inspect','--probe'].includes(command),'Unsupported preflight command');
 const allowed=command==='--probe'?['directory','planDirectory','localCheckRef','requestRef','probeOnly']:['directory','planDirectory','localCheckRef','environmentEvidenceRef'];
 requireValue(object(config)&&Object.keys(config).every(k=>allowed.includes(k))&&typeof config.directory==='string'&&config.directory.trim(),'Closed preflight config required; injection/authorization/control/execution switches are forbidden');
 requireValue(config.planDirectory===undefined||typeof config.planDirectory==='string'&&config.planDirectory.trim(),'Invalid planDirectory');
 for(const name of ['localCheckRef','requestRef','environmentEvidenceRef'])requireValue(config[name]===undefined||artifact(config[name]),'Invalid closed Artifact: '+name);
 if(command==='--probe')requireValue(config.probeOnly===true&&artifact(config.localCheckRef)&&artifact(config.requestRef),'Probe requires probeOnly true and exact current request/local proof');
 return config;
}
export async function executePreflight(command,config,signal){const options=validatePreflightConfig(command,config);return command==='--probe'?probeControllerEnvironment({...options,signal}):preflightController({...options,protocol:'m07-0.5',executionMode:'live',signal}).record;}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const cancel=new AbortController(),abort=()=>cancel.abort('user_interrupt');process.on('SIGINT',abort);process.on('SIGTERM',abort);
 try{const {command,file}=parsePreflightArguments(process.argv.slice(2)),result=await executePreflight(command,strictParse(readFileSync(resolve(file))),cancel.signal);console.log(JSON.stringify(result,null,2));process.exitCode=result.status==='passed'?0:3;}catch(error){console.error(error.message);process.exitCode=2;}finally{process.removeListener('SIGINT',abort);process.removeListener('SIGTERM',abort);}
}
