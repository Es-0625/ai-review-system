import assert from 'node:assert/strict';
import {runSafeEvaluation} from '../runtime/run-safe-evaluation.mjs';
import {isEntrypoint,printFailure} from '../runtime/control-records.mjs';
if(isEntrypoint(import.meta.url)){
 try{assert.equal(process.argv.length,3,'Usage: evaluate.mjs <new-record-directory>');await runSafeEvaluation({recordDirectory:process.argv[2]});}
 catch(error){await printFailure(error);}
}
