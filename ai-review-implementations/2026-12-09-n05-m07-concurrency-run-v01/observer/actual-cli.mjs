import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {preflightActualComparison} from './actual-preflight.mjs';
import {runActualComparison} from './actual-run.mjs';
export function parseActualCommand(argv){
 const [command='preflight',...rest]=argv;
 if(!['preflight','run'].includes(command)||rest.length)throw new Error('Unsupported actual command or argument. Only fixed preflight and run are accepted; no paths, flags or caller authorization.');
 return {command};
}
export async function main(argv=process.argv.slice(2)){
 const {command}=parseActualCommand(argv),result=command==='preflight'?await preflightActualComparison():await runActualComparison();
 console.log(JSON.stringify({command,status:result.status,directory:result.directory,complete:result.complete,actual_comparison_cells:result.actual_comparison_cells,synthetic_only:result.synthetic_only??false,semantic_actual_execution:'not_run_unverified',issues:result.issues??null,state:result.state??null,persistence_errors:result.persistence_errors??[]},null,2));
 return result.complete?0:2;
}
if(process.argv[1]&&pathToFileURL(path.resolve(process.argv[1])).href===import.meta.url){try{process.exitCode=await main();}catch(error){console.error(JSON.stringify({status:'blocked',error:{name:error.name,message:error.message,code:error.code??null},actual_comparison_cells:'inspect_retained_session_evidence'}));process.exitCode=2;}}
