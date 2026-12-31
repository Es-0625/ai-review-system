import assert from 'node:assert/strict';
import {prepareSafeEvaluation} from '../runtime/prepare-safe-evaluation.mjs';
import {isEntrypoint,printFailure} from '../runtime/control-records.mjs';
if(isEntrypoint(import.meta.url)){
 try{assert.equal(process.argv.length,3,'Usage: prepare-evaluation.mjs <new-record-directory>');await prepareSafeEvaluation({recordDirectory:process.argv[2]});}
 catch(error){await printFailure(error);}
}
