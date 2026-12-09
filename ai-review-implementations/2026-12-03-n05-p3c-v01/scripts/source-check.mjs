import {readFileSync,writeFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {createHash} from 'node:crypto';
const root=resolve(import.meta.dirname,'..'),workspace=resolve(root,'../..'),sha=b=>createHash('sha256').update(b).digest('hex');
const sources=['ai-review-implementations/2026-12-02-n05-p3b-v01','ai-review-evaluations/2026-12-02-n05-p3c-preflight-v01'];
const rows=[];
for(const source of sources){
 const base=join(workspace,source),bytes=readFileSync(join(base,'bundle-manifest.json')),manifest=JSON.parse(bytes),final=JSON.parse(readFileSync(join(base,'records/final-check.json'))),errors=[];
 if(sha(bytes)!==final.bundle_sha256)errors.push('bundle_manifest');
 for(const ref of manifest.files){try{const b=readFileSync(resolve(base,ref.path));if(b.length!==ref.bytes||sha(b)!==ref.sha256)errors.push(ref.path);}catch(e){errors.push({path:ref.path,error:e.code});}}
 rows.push({source,verified_files:manifest.files.length,bundle_sha256:sha(bytes),status:errors.length?'failed':'passed',errors});
}
const result={kind:'immutable_source_check',observed_at:new Date().toISOString(),status:rows.every(r=>r.status==='passed')?'passed':'failed',sources:rows,evaluation_model_calls:0};
const file=join(root,'records','source-check-'+Date.now()+'.json');writeFileSync(file,JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify({file,...result}));if(result.status!=='passed')process.exitCode=1;
