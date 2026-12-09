import {readFileSync} from 'node:fs';
import {strictParse} from '../src/contracts.mjs';
import {runMeaningComparison} from '../evaluation/comparison-runner.mjs';
if(process.argv.length!==3){console.error('Usage: node candidate/scripts/compare-meaning.mjs <explicit-config.json>');process.exitCode=2;}
else{
 try{
  const options=strictParse(readFileSync(process.argv[2]));
  const result=await runMeaningComparison(options);
  console.log(JSON.stringify({status:result.status,actual_model_calls:result.actual_model_calls,simulated_model_calls:result.simulated_model_calls,artifact:result.artifact,user_final:result.user_final}));
  process.exitCode=result.status==='on_hold'?3:result.status==='finished'?0:4;
 }catch(error){console.error(error.message);process.exitCode=2;}
}
