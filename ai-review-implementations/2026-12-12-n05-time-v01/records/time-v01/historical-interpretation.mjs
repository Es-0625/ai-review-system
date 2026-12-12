import fs from 'node:fs';import {join,resolve} from 'node:path';
import {factsFromCollected,assessTimeAxes} from '../../candidate/time-v01/assess.mjs';
import {POLICY} from '../../candidate/time-v01/policy.mjs';
import {hash,put} from '../../candidate/acceptance-v02/owned-run.mjs';
const ROOT=resolve(import.meta.dirname,'../..'),source=resolve(ROOT,'../2026-12-12-n05-collector-v01/records/fixed-full-v01/actual-fixed-full-01'),rows=[];
for(const id of ['T03','T04']){
 const dir=join(source,'fixed-'+id),file=join(dir,'collected.json'),bytes=fs.readFileSync(file),c=JSON.parse(bytes);
 const verified=c.raw.every(r=>hash(fs.readFileSync(join(dir,r.path)))===r.sha256&&fs.statSync(join(dir,r.path)).size===r.bytes);
 if(!verified||c.bindings.candidate_sha256!=='32fb8ad67b7e4baf74678d03d8c14117e27e484248969c4a33c1a99e4db21219')throw new Error('Historical evidence mismatch');
 const axes=assessTimeAxes(factsFromCollected(c,{rawHashesVerified:verified}),{policy:{...POLICY,native_guard_ms:60000,outer_guard_ms:null},observation:{status:'unavailable',reason:'Phase tracing was not enabled in this original run'}});
 rows.push({id,source_collected_sha256:hash(bytes),original_native_counts:c.counts,original_acceptance_status:c.status,original_candidate_sha256:c.bindings.candidate_sha256,new_interpretation:axes});
}
put(join(import.meta.dirname,'historical-time-axes.json'),{kind:'read_only_reinterpretation_not_reexecution',original_files_modified:false,rows,actual_model_calls:0,R3_B:'undetermined',approval_expanded:false});console.log(JSON.stringify(rows.map(r=>({id:r.id,original_acceptance:r.original_acceptance_status,functional:r.new_interpretation.functional.status,performance:r.new_interpretation.performance.status,safety:r.new_interpretation.safety.status}))));
