import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {TASK_ROOT} from './synthetic-fixtures.mjs';
import {verifyPreparation} from './protection.mjs';
import {prepareRun} from './sequence.mjs';
import {runLocalSelftest} from './synthetic-harness.mjs';
export function parseCommand(argv){
 const [command='check',...rest]=argv;
 if(['run','compare','actual'].includes(command))throw new Error('Actual candidate execution is disabled in this version. A separate explicit activation scope and implementation review are required.');
 if(!['check','prepare','local-selftest'].includes(command)||rest.length)throw new Error('Unsupported command or argument. Allowed: check, prepare, local-selftest. No candidate paths or synthetic authorization flags are accepted.');
 return {command};
}
export async function main(argv=process.argv.slice(2)){
 const {command}=parseCommand(argv);
 if(command==='check'){const result=verifyPreparation(TASK_ROOT);console.log(JSON.stringify({command,complete:result.complete,execution_authorized:false,actual_comparison_cells:0,files:result.files.map(f=>f.absolute_path),expected_cases:result.expected_names.length,issues:result.issues},null,2));return result.complete?0:2;}
 if(command==='prepare'){const result=prepareRun({root:TASK_ROOT});console.log(JSON.stringify({command,directory:result.directory,actual_comparison_cells:0,actual_execution:'not_run',cells:result.state.cells},null,2));return 0;}
 const result=await runLocalSelftest();console.log(JSON.stringify({command,directory:result.directory,complete:result.complete,synthetic_cells:result.cells.length,synthetic_workers:result.synthetic_workers,actual_product_tests:0,actual_product_workers:0,actual_comparison_cells:0,provider_calls:0,state:result.state},null,2));return result.complete?0:2;
}
if(process.argv[1]&&pathToFileURL(path.resolve(process.argv[1])).href===import.meta.url){try{process.exitCode=await main();}catch(error){console.error(error.message);process.exitCode=2;}}
