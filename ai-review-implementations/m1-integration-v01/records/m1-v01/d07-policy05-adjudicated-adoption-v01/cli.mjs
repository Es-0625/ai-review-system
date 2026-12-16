import assert from 'node:assert/strict';
import {inspectEvidence,createAdoption,verifyAdoption} from './adoption.mjs';
const args=process.argv.slice(2);
try {
  let result;
  if(args.length===1&&args[0]==='inspect')result=await inspectEvidence();
  else if(args.length===3&&args[0]==='create'&&args[1]==='--output')result=await createAdoption({outputPath:args[2]});
  else if(args.length===3&&args[0]==='verify'&&args[1]==='--adoption')result=await verifyAdoption({adoptionPath:args[2]});
  else assert.fail('Usage: node cli.mjs inspect | create --output <absolute-new.json> | verify --adoption <absolute.json>');
  console.log(JSON.stringify(result));
} catch(error) {
  console.error(JSON.stringify({status:'rejected',code:error.code??'EVIDENCE_INVALID',message:error.message}));
  process.exitCode=1;
}
