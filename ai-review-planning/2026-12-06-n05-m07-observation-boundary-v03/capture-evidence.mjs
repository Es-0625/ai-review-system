// Read-only collection of existing evidence; writes only in this new planning folder.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const HERE=import.meta.dirname;
export const ROOT=path.resolve(HERE,'../../ai-review-implementations/2026-12-06-n05-m07-live-connection-v01');
export const RUN=path.join(ROOT,'records/live-connection-v01/run-20261206-01');
const parse=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const descriptor=p=>{const b=fs.readFileSync(p);return {record_ref:p,bytes:b.length,sha256:hash(b)};};
const save=(n,v)=>fs.writeFileSync(path.join(HERE,n),JSON.stringify(v,null,2)+'\n',{flag:'wx'});
const files=new Map();
for(const [base,name] of [[ROOT,'live-connection-v01-bundle-manifest.json'],[RUN,'run-artifact-manifest.json']]){
 const manifest=parse(path.join(base,name));
 for(const file of manifest.files){const p=path.join(base,file.path),d=descriptor(p);if(d.bytes!==file.bytes||d.sha256!==file.sha256)throw Error('Preservation mismatch: '+p);files.set(p,d);}
 files.set(path.join(base,name),descriptor(path.join(base,name)));
}
for(const p of [path.join(RUN,'final-verification.json'),path.join(ROOT,'delivery-check-live-connection-v01.json'),path.resolve(HERE,'../2026-12-06-n05-m07-other-routing-plan-v02/m07-other-routing-plan-v02.md')])files.set(p,descriptor(p));
save('sources-before.json',{scope:'Existing selected implementation and all selected failed-run artifacts; no replacement or regrading',files:[...files.values()],model_calls:0});
const subjects=[];
for(const name of fs.readdirSync(path.join(ROOT,'plan-v05/catalogs')).sort()){
 const catalogPath=path.join(ROOT,'plan-v05/catalogs',name),expectedPath=path.join(ROOT,'plan-v05/private/expected',name);
 const catalog=parse(catalogPath),expected=parse(expectedPath),audit=parse(expected.derivation_ref.record_ref);
 subjects.push({source_id:name.slice(0,-5),catalog:descriptor(catalogPath),expected:descriptor(expectedPath),derivation:expected.derivation_ref,candidates:catalog.candidates.map(c=>({...c,expected:expected.decisions.find(d=>d.candidate_id===c.candidate_id),derivation:audit.decisions.find(d=>d.candidate_id===c.candidate_id)})),items:expected.items});
}
const batch=parse(path.join(RUN,'cli/EP01-batch-stdout.json')),failed=batch.rows[1];
const raw=parse(failed.evidence.raw_response.record_ref),output=parse(path.join(ROOT,'reference/d11/D11-R1-C/output.json'));
save('source-evidence.json',{schema_version:'M07-BOUNDARY-PLANNING-EVIDENCE-0.1',authority:'AI_development_review',user_final:'not_run',status:'planning_only',prior_actual_counts:{planned:18,executed:2,valid:1,failed:1,not_run:16},subjects,focus:{source_id:'D11-R1-C',candidate_ids:['OC-0025','OC-0026'],source_limitations:output.review.limitations,first_action:output.review.next_actions[0],actual_response:failed.evidence.raw_response,validation:failed.evidence.validation,actual_other_review:raw.other_review,actual_uncertainties:raw.uncertainties,diagnostics:failed.diagnostics},candidate_total:subjects.reduce((n,s)=>n+s.candidates.length,0),other_mentions:subjects.reduce((n,s)=>n+s.items.reduce((n,i)=>n+i.candidate_ids.length,0),0),other_groups:subjects.reduce((n,s)=>n+s.items.length,0),model_calls:0});
console.log(JSON.stringify({protected_files:files.size,candidates:subjects.reduce((n,s)=>n+s.candidates.length,0),failed_source:failed.source_id,raw_top_keys:Object.keys(raw),outputs:['sources-before.json','source-evidence.json'],model_calls:0}));
