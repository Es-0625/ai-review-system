/** Preserve existing evidence without runtime, authentication or network access. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {ROOT,descriptor,verifyPin,read,bytes,INVARIANTS} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/core.mjs';
const D=import.meta.dirname,H=path.dirname(D),P=path.join(H,'m1-completion-continuation-v37');
const records=new Map();
function add(ref){verifyPin(ref);const old=records.get(ref.record_ref);if(old)assert.deepEqual(old,ref);else records.set(ref.record_ref,ref);}
function walk(dir){for(const item of fs.readdirSync(dir,{withFileTypes:true})){const file=path.join(dir,item.name);if(item.name==='__pycache__')continue;assert.equal(item.isSymbolicLink(),false,'Unexpected linked preservation path');if(item.isDirectory())walk(file);else if(item.isFile())add(descriptor(file));}}
for(const ref of [...read(path.join(P,'preservation-before.json')).records,...read(path.join(P,'source-manifest-v01.json')).files])add(ref);
walk(P);walk(ROOT);
const priorRuntime=path.join(H,'m1-completion-continuation-v35/runtime-selection-v01.json');
for(const file of [priorRuntime,path.join(H,'START-HERE-v136.md'),path.join(H,'records/publication-receipt-meaning-judgment-scope-local-v01.json')])add(descriptor(file));
const previous=read(path.join(H,'m1-completion-continuation-v36/results-v01.json'));
assert.deepEqual(previous.counts,{valid:17,failed:1,unavailable:0,not_run:39});
const oldCounts=read(path.join(H,'m1-completion-continuation-v35/preservation-before.json')).old_counts;
assert.deepEqual(oldCounts,{valid:108,invalid:1,unavailable:0,not_run:47});
const userReview=read(path.join(P,'results-v01.json')).user_review_item;assert.equal(userReview.status,'pending');
const save=(name,value)=>fs.writeFileSync(path.join(D,name),bytes(value),{flag:'wx'});
save('preservation-before.json',{status:'captured_before_probe',records:[...records.values()],old_counts:oldCounts,prior_actual_counts:previous.counts,prior_actual_observations:18,user_review_item:userReview,actual_model_calls:0,...INVARIANTS});
const selection=read(priorRuntime),observed=fs.existsSync(selection.executable)?descriptor(selection.executable):null;
const matches=observed?.sha256===selection.sha256;
save('runtime-file-observation-v01.json',{status:matches?'file_identity_matches_prior_selection':'unavailable_or_changed',selection_reference:descriptor(priorRuntime),observed_file:observed,cli_version_executed:false,authentication_read:false,environment_verified:false,transport_verified:false,actual_model_calls:0,actual_probe_calls:0,...INVARIANTS});
if(matches)fs.writeFileSync(path.join(D,'runtime-selection-v01.json'),fs.readFileSync(priorRuntime),{flag:'wx'});
assert.deepEqual(globalThis.localForbiddenAttempts,[]);
console.log(JSON.stringify({status:matches?'preserved_and_runtime_file_matches':'blocked_runtime_identity',records:records.size,authentication_read:false,actual_model_calls:0}));
if(!matches)process.exitCode=1;
