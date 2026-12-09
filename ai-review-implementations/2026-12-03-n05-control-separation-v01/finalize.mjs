import {readFileSync,readdirSync,existsSync,writeFileSync} from 'node:fs';
import {readFile} from 'node:fs/promises';
import {resolve,join,relative,dirname} from 'node:path';
import {candidateSnapshot} from './candidate/evaluation/preflight.mjs';
import {readArtifact,sha256,jsonBytes} from './candidate/src/artifacts.mjs';
const root=resolve(import.meta.dirname),load=p=>JSON.parse(readFileSync(join(root,p))),errors=[];
const check=(ok,label)=>{if(!ok)errors.push(label);},m=load('analysis/metrics.json'),prep=load('records/preparation.json');
check(candidateSnapshot().sha256===m.candidate_sha256,'Final candidate hash');
const full=JSON.parse(readArtifact(m.final_test,{roots:[root]}));check(full.full_suite&&full.passed===430&&full.failed===0&&full.actual_model_calls===0&&full.candidate_sha256===m.candidate_sha256&&full.candidate_sha256_after===m.candidate_sha256,'Final full suite binding');
for(const t of m.tests)readArtifact(t.record,{roots:[root]});
for(const s of prep.sources){check(sha256(readFileSync(join(s.directory,'bundle-manifest.json')))===s.manifest_sha256,'Source manifest '+s.directory);check(sha256(readFileSync(join(s.directory,s.final_record)))===s.final_record_sha256,'Source final record '+s.directory);}
check(load('records/preservation-final.json').status==='passed','Final source files preservation');
const docs=[...readdirSync(root).filter(p=>p.endsWith('.md')),'records/code-review.md','records/test-fixture-correction.md'];
let links=0;for(const file of docs){for(const match of readFileSync(join(root,file),'utf8').matchAll(/\[[^\]]*\]\(([^)]+)\)/g)){const p=match[1].replace(/^<|>$/g,'').split('#')[0];if(!p||/^https?:/.test(p))continue;links++;const target=resolve(dirname(join(root,file)),p);check(existsSync(target)||['bundle-manifest.json','records/final-audit.json'].includes(relative(root,target).replaceAll('\\','/')),'Document link '+file+' '+p);}}
const paths=[];function visit(d){for(const e of readdirSync(d,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){const p=join(d,e.name),rel=relative(root,p).replaceAll('\\','/');if(['bundle-manifest.json','records/final-audit.json'].includes(rel))continue;if(e.isDirectory())visit(p);else if(e.isFile())paths.push({path:rel,absolute:p});else errors.push('Unexpected artifact type '+rel);}}
visit(root);let next=0;const files=new Array(paths.length);
await Promise.all(Array.from({length:16},async()=>{for(;;){const i=next++;if(i>=paths.length)return;const p=paths[i],b=await readFile(p.absolute);files[i]={path:p.path,bytes:b.length,sha256:sha256(b)};}}));
const result={schema_version:'N05-CONTROL-SEPARATION-AUDIT-0.1',created_at:new Date().toISOString(),artifact_integrity:errors.length?'failed':'passed',candidate_sha256:m.candidate_sha256,changed_files:m.changes,full_suite:430,controls_matched:12,actual_model_calls:0,user_final:'not_run',original_files_preserved:164170,document_links:links,bundle_files:files.length,errors,note:'Local checks and artifact integrity only; earlier live failures and unattempted controls remain unchanged.'};
if(errors.length){const p='records/audit-failed-'+Date.now()+'.json';writeFileSync(join(root,p),jsonBytes(result),{flag:'wx'});console.log(JSON.stringify(result));process.exitCode=1;}
else{const bytes=jsonBytes({schema_version:'N05-LOCAL-BUNDLE-0.1',created_at:new Date().toISOString(),candidate_sha256:m.candidate_sha256,files});writeFileSync(join(root,'bundle-manifest.json'),bytes,{flag:'wx'});result.bundle_sha256=sha256(bytes);writeFileSync(join(root,'records/final-audit.json'),jsonBytes(result),{flag:'wx'});console.log(JSON.stringify(result));}
