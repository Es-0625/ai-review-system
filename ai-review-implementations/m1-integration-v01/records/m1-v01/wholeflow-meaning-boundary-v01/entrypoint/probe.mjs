import assert from 'node:assert/strict';
import {runProbe} from '../probe.mjs';
import {captureEvaluationControl,isEntrypoint,writeResult,printFailure} from '../runtime/control-records.mjs';
if(isEntrypoint(import.meta.url)){
 try{
  assert.equal(process.argv.length,3,'Usage: probe.mjs <new-record-directory>');
  const snapshot=captureEvaluationControl(process.argv[2]);
  await writeResult(await runProbe({runDirectory:snapshot.runDirectory,preparationRef:snapshot.preparationRef}));
 }catch(error){await printFailure(error);}
}
