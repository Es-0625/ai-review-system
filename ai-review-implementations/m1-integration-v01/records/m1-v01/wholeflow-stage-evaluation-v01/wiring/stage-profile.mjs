import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {PROFILE,verifyWiringSources} from '../../wholeflow-f01-n05-stage-wiring-v01/binding.mjs';
import {verifyLocalBundle,prepareLocalBundle} from '../../wholeflow-f01-stage-contract-v01/index.mjs';
export function inspectStageProfile(args,plan){
 verifyWiringSources();verifyLocalBundle(prepareLocalBundle({contractVersion:PROFILE.contract_version,executionMode:'local_replay'}));
 assert.deepEqual(plan.f01_profile,PROFILE,'Whole controller stage profile mismatch');
 const schema=JSON.parse(fs.readFileSync(new URL('../../wholeflow-f01-stage-contract-v01/schema/output.json',import.meta.url)));
 assert.deepEqual(plan.f01_output_schema,schema,'Whole controller F01 schema differs');
 assert.equal(path.resolve(plan.n05_plan_directory),path.resolve(import.meta.dirname,'../n05/plan'),'Whole controller N05 plan path differs');
 assert.equal(plan.R3_B,'undetermined');assert.equal(plan.user_final,'not_run');assert.equal(plan.approval_expanded,false);
 const manifest=JSON.parse(fs.readFileSync(new URL('../source-manifest.json',import.meta.url)));
 const supplied=JSON.parse(fs.readFileSync(args.sourceManifestRef.record_ref));
 for(const d of manifest.files)assert.ok(supplied.files.some(x=>JSON.stringify(x)===JSON.stringify(d)),'Missing new source binding: '+d.record_ref);
 return {status:'passed',profile:PROFILE,execution_authority:false};
}
