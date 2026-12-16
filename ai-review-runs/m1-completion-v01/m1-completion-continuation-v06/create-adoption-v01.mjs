// Root-owned creation after separate specification and quality reviews.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {createAdoption,verifyAdoption} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/d07-policy05-adjudicated-adoption-v01/adoption.mjs';

const here=import.meta.dirname,workspace=path.resolve(here,'../../..');
const gate=path.join(workspace,'ai-review-implementations/m1-integration-v01/records/m1-v01/d07-policy05-adjudicated-adoption-v01');
const run=path.join(path.dirname(gate),'d07-meaning-driver-v06/runs/actual18-001');
const hash=raw=>createHash('sha256').update(raw).digest('hex');
const descriptor=file=>{const raw=fs.readFileSync(file);return {record_ref:path.relative(workspace,file).replaceAll('\\','/'),sha256:hash(raw),bytes:raw.length};};
function inventory(directory){
  const files=[];
  function walk(p){for(const entry of fs.readdirSync(p,{withFileTypes:true})){const file=path.join(p,entry.name);if(entry.isDirectory())walk(file);else if(entry.isFile())files.push(descriptor(file));}}
  walk(directory);return files.sort((a,b)=>a.record_ref.localeCompare(b.record_ref));
}
const outputPath=path.join(here,'meaning18-adjudicated-adoption-v01.json');
const verificationPath=path.join(here,'meaning18-adjudicated-adoption-verification-v01.json');
assert.equal(fs.existsSync(outputPath),false);assert.equal(fs.existsSync(verificationPath),false);
const review=descriptor(path.join(here,'adoption-independent-review-v01.md'));
const before=inventory(run);assert.equal(before.length,408);
const created=await createAdoption({outputPath});
const checked=await verifyAdoption({adoptionPath:outputPath});
assert.deepEqual(created, {adoptionRef:checked.adoptionRef,record:checked.record});
assert.equal(checked.record.status,'adopted_for_development_comparison_after_scoped_adjudication');
assert.equal(checked.record.original_trial_passed,false);
assert.deepEqual(checked.record.evidence.counts,{
  planned_slots:18,valid_slots:18,stable_groups:6,approved_positions:9,historical_checks:27,
  historical_matched:24,historical_mismatched:3,scoped_user_adjudicated:3,unresolved:0,
  other_historical_positions:8,repetitions:3,automatic_retry:0,
});
const after=inventory(run);assert.deepEqual(after,before);
const verification={
  schema_version:'M1-ROOT-ADJUDICATED-ADOPTION-VERIFICATION-0.1',status:'passed',
  adoption:checked.adoptionRef,independent_reviews:review,
  gate_proof:descriptor(path.join(gate,'proof-manifest.json')),
  gate_handoff:descriptor(path.join(gate,'handoff.json')),
  counts:checked.record.evidence.counts,original_trial_passed:false,
  original_run_files_preserved:408,run_inventory_sha256:hash(Buffer.from(JSON.stringify(before))),
  actual_model_calls:0,tests_reexecuted:0,new_semantic_trial:false,
  wholeflow_prepared:false,wholeflow_started:false,
  R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false,
};
fs.writeFileSync(verificationPath,JSON.stringify(verification,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({status:'created_and_freshly_verified',adoption:checked.adoptionRef,
  counts:verification.counts,original_trial_passed:false,run_files_preserved:408,
  actual_model_calls:0,wholeflow_started:false,M1_complete:false}));
