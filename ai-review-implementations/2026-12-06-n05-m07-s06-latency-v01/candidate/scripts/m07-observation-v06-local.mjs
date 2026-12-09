// Intentionally imports only the synchronous local workflow. It cannot probe
// an environment, dispatch a model, generate original outputs, or retry.
import {runLocalV06} from '../v06/workflow.mjs';
const usage='Usage (local authored answers only): node candidate/scripts/m07-observation-v06-local.mjs --source <pinned-source-id> --answer <local-json-file> --directory <isolated-records-directory>';
try{
 const args=process.argv.slice(2),options={},names={'--source':'sourceId','--answer':'answerFile','--directory':'directory'};
 if(args.length!==6)throw new Error(usage);
 for(let i=0;i<args.length;i+=2){const key=names[args[i]],value=args[i+1];if(!key||Object.hasOwn(options,key)||!value||value.startsWith('--'))throw new Error('Unsupported or duplicate local argument. '+usage);options[key]=value;}
 if(Object.keys(options).length!==3)throw new Error(usage);
 const result=runLocalV06(options);console.log(JSON.stringify(result,null,2));process.exitCode=result.status==='passed'?0:3;
}catch(error){console.error(error.message);process.exitCode=2;}
