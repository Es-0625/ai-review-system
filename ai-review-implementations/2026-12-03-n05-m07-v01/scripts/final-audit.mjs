import fs from 'node:fs';
import {readFile} from 'node:fs/promises';
import path from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {candidateSnapshot} from '../candidate/evaluation/preflight.mjs';
import {MEANING_PROTOCOL,meaningOutputSchema} from '../candidate/src/meaning-protocol.mjs';
import {sha256} from '../candidate/src/artifacts.mjs';

const root=path.resolve(import.meta.dirname,'..');
const manifestPath=path.join(root,'bundle-manifest.json');
const auditPath=path.join(root,'records/final-audit.json');
if(fs.existsSync(manifestPath)||fs.existsSync(auditPath))throw new Error('Already sealed: use a new folder for further work.');
const errors=[],checks=[];
const read=p=>JSON.parse(fs.readFileSync(path.resolve(root,p)));
const descriptor=p=>{const record_ref=path.resolve(root,p),b=fs.readFileSync(record_ref);return {record_ref,bytes:b.length,sha256:sha256(b)};};
const check=(name,ok,detail)=>{checks.push({name,status:ok?'passed':'failed',detail});if(!ok)errors.push(name);};
const assertRef=r=>{const current=descriptor(r.record_ref);return current.bytes===r.bytes&&current.sha256===r.sha256;};
const list=(directory,skip=new Set())=>{
 const files=[];
 function walk(d){for(const e of fs.readdirSync(d,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){
  const p=path.join(d,e.name),rel=path.relative(directory,p).replaceAll('\\','/');
  if(skip.has(rel))continue;
  if(e.isSymbolicLink())throw new Error('Unexpected symbolic link: '+p);
  if(e.isDirectory())walk(p);else if(e.isFile())files.push(rel);
 }}walk(directory);return files;
};

try{
 const metrics=read('analysis/metrics.json'),prep=read('records/preparation.json');
 const snapshot=candidateSnapshot(),savedSnapshot=read('analysis/candidate-manifest.json');
 const final=read(metrics.final_test_record.record_ref),proof=read('records/local-checks/000004-local-check.json');
 check('current_code_full_suite',final.full_suite===true&&final.test_count===585&&final.passed===585&&final.failed===0&&final.exit_code===0&&final.actual_model_calls===0&&final.candidate_sha256===snapshot.sha256&&final.candidate_sha256_after===snapshot.sha256&&metrics.candidate_sha256===snapshot.sha256&&equal(snapshot,savedSnapshot),{count:final.test_count,sha256:snapshot.sha256});
 check('final_test_record_bindings',assertRef(metrics.final_test_record)&&assertRef(proof.raw_test_record)&&equal(proof.raw_test_record,metrics.final_test_record)&&proof.candidate_sha256===snapshot.sha256&&proof.test_count===585&&proof.failed===0&&proof.exit_code===0&&proof.actual_model_calls===0,metrics.final_test_record);
 const runs=fs.readdirSync(path.join(root,'records/test-runs')).filter(p=>p.endsWith('.json')).map(p=>({file:'records/test-runs/'+p,record:read('records/test-runs/'+p)}));
 const failed=runs.filter(x=>x.record.exit_code!==0);
 check('attempts_and_failures_preserved',runs.length===16&&failed.length===6&&runs.every(x=>x.record.actual_model_calls===0&&typeof x.record.stdout==='string'&&x.record.passed+x.record.failed===x.record.test_count)&&metrics.test_attempts===runs.length&&metrics.preserved_failed_test_attempts===failed.length,{attempts:runs.length,failed_attempts:failed.length,failed_records:failed.map(x=>descriptor(x.file))});
 const schema=read(metrics.independent_schema.record.record_ref);
 check('independent_schema_record',assertRef(metrics.independent_schema.record)&&schema.count===12&&schema.passed===12&&schema.cases.length===12&&schema.cases.every(x=>x.passed===true&&x.expected===x.observed)&&schema.actual_model_calls===0,metrics.independent_schema);
 check('active_protocol_schema_alignment',equal(read('plan/evaluation-manifest.json').meaning_protocol,MEANING_PROTOCOL)&&equal(read('plan/prompts/meaning-output-schema.json'),meaningOutputSchema()),MEANING_PROTOCOL);
 const oldSchema=read(path.join(prep.source,'candidate/schema/contract.json')),newSchema=read('candidate/schema/contract.json');
 check('generation_contract_preserved',equal(oldSchema.definitions.ModelOutput,newSchema.definitions.ModelOutput)&&equal(oldSchema.definitions.Versions,newSchema.definitions.Versions),{definitions:['ModelOutput','Versions']});
 const oracleNames=fs.readdirSync(path.join(root,'plan/oracles')).filter(x=>x.endsWith('.expected.json'));
 let oraclesPreserved=oracleNames.length===12;
 for(const name of oracleNames){const original=read(path.join(prep.source,'plan/oracles',name)),current=read('plan/oracles/'+name);const {m07_requirement,...unchanged}=current;if(!m07_requirement||!equal(original,unchanged))oraclesPreserved=false;}
 check('original_oracle_fields_preserved',oraclesPreserved,{count:oracleNames.length,added_field:'m07_requirement'});
 const lock=read('plan/bundle-manifest.json'),planFiles=list(path.join(root,'plan'),new Set(['bundle-manifest.json']));
 let planIntact=lock.files.length===65&&equal(lock.files.map(f=>f.path).sort(),planFiles.slice().sort());
 for(const f of lock.files){if(!assertRef({record_ref:path.join(root,'plan',f.path),...f}))planIntact=false;}
 check('plan_lock_integrity',planIntact&&descriptor('plan/bundle-manifest.json').sha256===metrics.plan_sha256,{files:lock.files.length,sha256:metrics.plan_sha256});
 const before=read('records/preservation-before.json'),after=read('records/preservation-after.json');
 let originals=before.status==='passed'&&after.status==='passed'&&before.files_checked===43536&&after.files_checked===43536&&equal(before.sources,after.sources);
 for(const source of after.sources){if(descriptor(path.join(source.root,'bundle-manifest.json')).sha256!==source.manifest_sha256)originals=false;const p=source.root===prep.source?'records/final-audit.json':'records/final-check.json';if(descriptor(path.join(source.root,p)).sha256!==source.final_sha256)originals=false;}
 check('original_preservation_evidence',originals,{files:after.files_checked,before:descriptor('records/preservation-before.json'),after:descriptor('records/preservation-after.json')});
 const d11=read('reference/d11-index.json');
 check('d11_exact_original_copies',d11.files.length===18&&d11.files.every(f=>assertRef({record_ref:path.join(root,f.path),bytes:f.bytes,sha256:f.sha256})&&assertRef(f.source)&&f.sha256===f.source.sha256&&f.bytes===f.source.bytes),{files:d11.files.length,outputs:d11.files.filter(f=>f.path.endsWith('/output.json')).length});
 const reviewNames=['records/spec-review.md','records/spec-review-followup.md','records/code-review.md','records/code-review-followup.md'];
 const reviewRefs=reviewNames.map(descriptor);
 check('review_and_followup_retained',reviewRefs.every(r=>r.bytes>0)&&descriptor('records/code-review.md').sha256==='e34d76e80a8942ccf02daa00022c66c92abb36420788ce8792c073908bbc4ec8',reviewRefs);
 check('local_scope_and_user_state',prep.live_evaluation_authorized===false&&prep.user_semantic_confirmation==='not_run'&&metrics.user_final==='not_run'&&metrics.model_accuracy==='not_evaluated'&&metrics.actual_evaluation_model_calls===0&&assertRef(prep.user_request),{actual_evaluation_model_calls:0,user_final:'not_run',model_accuracy:'not_evaluated'});
 const docs=['README.md','design-and-plan.md','verification.md','results-and-remaining.md','resume.md'],pending=new Set([manifestPath,auditPath]);
 const broken=[];let links=0;
 for(const doc of docs){const text=fs.readFileSync(path.join(root,doc),'utf8');if(/\bTODO\b|\bTBD\b|\bNaN\b/.test(text))broken.push(doc+': placeholder');for(const m of text.matchAll(/\[[^\]]+\]\(([^)]+)\)/g)){const target=m[1].replace(/^<|>$/g,'').split('#')[0];if(!target||/^[a-z]+:\/\//i.test(target))continue;links++;const absolute=path.resolve(root,path.dirname(doc),target);if(!pending.has(absolute)&&!fs.existsSync(absolute))broken.push(doc+': '+target);}}
 check('current_document_links',broken.length===0,{documents:docs.length,links,broken});
 if(errors.length)throw new Error('Audit checks failed: '+errors.join(', '));

 const paths=list(root,new Set(['bundle-manifest.json','records/final-audit.json']));
 const files=new Array(paths.length);let next=0;
 await Promise.all(Array.from({length:12},async()=>{for(;;){const i=next++;if(i>=paths.length)return;const b=await readFile(path.join(root,paths[i]));files[i]={path:paths[i],bytes:b.length,sha256:sha256(b)};}}));
 check('bundle_file_capture',files.every(Boolean),{files:files.length,excluded:['bundle-manifest.json','records/final-audit.json']});
 const bundle={schema_version:'N05-M07-IMPLEMENTATION-BUNDLE-0.1',created_at:new Date().toISOString(),client_date:'2026-12-03',timezone:'Asia/Seoul',candidate_sha256:snapshot.sha256,plan_sha256:metrics.plan_sha256,files};
 const bundleBytes=Buffer.from(JSON.stringify(bundle,null,2)+'\n');
 fs.writeFileSync(manifestPath,bundleBytes,{flag:'wx'});
 const audit={schema_version:'N05-M07-FINAL-AUDIT-0.1',checked_at:new Date().toISOString(),client_date:'2026-12-03',timezone:'Asia/Seoul',status:'passed',scope:'Artifact integrity and local verification; not model semantic accuracy or user approval',bundle_sha256:sha256(bundleBytes),files_checked:files.length,candidate_sha256:snapshot.sha256,plan_sha256:metrics.plan_sha256,checks,errors:[]};
 fs.writeFileSync(auditPath,JSON.stringify(audit,null,2)+'\n',{flag:'wx'});
 console.log(JSON.stringify({status:audit.status,checks:checks.length,bundle_files:files.length,bundle_sha256:audit.bundle_sha256,tests:final.test_count,failed_test_attempts_preserved:failed.length,original_files_preserved:after.files_checked,actual_evaluation_model_calls:0,user_final:'not_run'}));
}catch(e){
 const failure={status:'failed',checked_at:new Date().toISOString(),checks,errors:[...errors,e.message]};
 fs.writeFileSync(path.join(root,'records','final-audit-failed-'+Date.now()+'.json'),JSON.stringify(failure,null,2)+'\n',{flag:'wx'});
 console.error(JSON.stringify(failure));process.exitCode=1;
}
