import {readPath} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {ROOT} from '../controller-s06-latency-v01/plan.mjs';
import {parseArguments,runLocalCommand} from '../controller-s06-latency-v01/cli.mjs';
try{
 const {command,file}=parseArguments(process.argv.slice(2));
 const result=await runLocalCommand(command,strictParse(readPath(file,{roots:[ROOT],baseDirectory:ROOT}).bytes));
 console.log(JSON.stringify(result,null,2));process.exitCode=['passed','finished'].includes(result.status)?0:1;
}catch(error){console.error(error.message);process.exitCode=1;}
