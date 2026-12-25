import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {readArtifact,readPath} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
const B=import.meta.dirname,W=path.resolve(B,'../../../../..'),roots=[W];
export function integrationSources(){
 const sourceRef=JSON.parse(fs.readFileSync(path.join(B,'source-descriptor.json'),'utf8'));
 assert.equal(path.resolve(sourceRef.record_ref),path.join(B,'source-manifest.json'));
 const source=JSON.parse(readArtifact(sourceRef,{roots}));assert.equal(source.schema_version,'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1');
 const seen=new Set();for(const ref of source.files){assert.equal(seen.has(ref.record_ref),false);seen.add(ref.record_ref);readArtifact(ref,{roots});}
 const profileRef=readPath(path.join(B,'profile.json'),{roots}).descriptor,profile=JSON.parse(readArtifact(profileRef,{roots}));
 assert.equal(profile.schema_version,'F01-ATTRIBUTION-INTEGRATION-0.1');assert.equal(profile.policy_id,'F01-ATTRIBUTION-0.1');assert.equal(profile.local_only,true);
 for(const key of ['actual_execution_authority','intermediate_failure_continuation_changed','meaning_truth_rejudged','approval_expanded','M1_complete'])assert.equal(profile[key],false);
 assert.equal(profile.R3_B,'undetermined');assert.equal(profile.user_final,'not_run');
 assert.ok(source.files.some(ref=>JSON.stringify(ref)===JSON.stringify(profileRef)));
 const own=JSON.parse(fs.readFileSync(path.join(B,'source-files.json'),'utf8'));
 for(const relative of own){const p=path.resolve(B,relative);assert.ok(p.startsWith(B+path.sep));assert.ok(source.files.some(ref=>ref.record_ref===p));}
 return {sourceRef,profileRef,files:source.files};
}
