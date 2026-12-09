import {readFileSync,writeFileSync,readdirSync,existsSync} from 'node:fs';
import {readFile} from 'node:fs/promises';
import {resolve,join,relative,dirname} from 'node:path';
import {homedir} from 'node:os';
import {candidateSnapshot} from '../candidate/evaluation/preflight.mjs';
import {readArtifact,sha256,jsonBytes} from '../candidate/src/artifacts.mjs';
const root=resolve(import.meta.dirname,'..'),errors=[],code=candidateSnapshot().sha256;
const decision=JSON.parse(readFileSync(join(root,'records/decision/000006-decision.json'))),proof=JSON.parse(readArtifact(decision.local_check,{roots:[root]})),raw=JSON.parse(readArtifact(proof.raw_test_record,{roots:[root]}));
const required=(condition,label)=>{if(!condition)errors.push(label);};
required(decision.pre_inference_readiness==='passed'&&decision.evaluation_authorized===false&&decision.evaluation_started===false&&decision.evaluation_model_calls===0,'decision scope/readiness');
required(raw.full_suite===true&&raw.exit_code===0&&raw.failed===0&&raw.test_count===388&&raw.passed===388&&raw.actual_model_calls===0&&raw.candidate_sha256===code&&raw.candidate_sha256_after===code&&proof.candidate_sha256===code,'final full suite and current code');
const preflight=JSON.parse(readArtifact(decision.preflight,{roots:[root]}));
required(preflight.candidate_sha256===code&&preflight.checks.filter(x=>x.id!=='LIVE_AUTHORIZATION').every(x=>x.status==='passed')&&preflight.checks.find(x=>x.id==='LIVE_AUTHORIZATION')?.status==='unavailable','technical readiness and separate authorization');
const environment=JSON.parse(readArtifact(decision.environment_evidence,{roots:[root]}));
for(const ref of Object.values(environment.observations))readArtifact(ref,{roots:[root]});
const probe=JSON.parse(readArtifact(environment.observations.probe,{roots:[root]}));required(probe.candidate_sha256===code&&probe.candidate_sha256_after===code,'final probe code binding');
const specReview=readFileSync(join(root,'records/spec-rereview.md'),'utf8'),qualityReview=readFileSync(join(root,'records/quality-rereview.md'),'utf8');
required(specReview.includes('Verdict: **SPEC PASS for the reviewed source changes.'),'separate spec re-review verdict');
required(qualityReview.includes('Verdict: **QUALITY PASS for the reviewed source')&&qualityReview.includes(code),'final current-code quality re-review verdict');
const sourceChecks=readdirSync(join(root,'records')).filter(x=>/^source-check-.*\.json$/.test(x)).map(x=>JSON.parse(readFileSync(join(root,'records',x))));
required(sourceChecks.length>=2&&sourceChecks.every(x=>x.status==='passed'&&x.sources.every(s=>s.status==='passed'&&s.errors.length===0)),'source before/after checks');
const sourceTotal=sourceChecks.at(-1).sources.reduce((n,x)=>n+x.verified_files,0);
required(sourceTotal===80737,'original preservation denominator');
const probeDirs=readdirSync(join(root,'records')).filter(x=>/^(environment-probe-|runtime-persistence-probe-)/.test(x));let released=0;
for(const d of probeDirs){const t=JSON.parse(readFileSync(join(root,'records',d,'app-server/transport.json'))),sent=readFileSync(join(root,'records',d,'app-server/stdin.raw.jsonl'),'utf8').trim().split(/\r?\n/).filter(Boolean).map(JSON.parse);required(t.turn_start_dispatch_count===0&&!sent.some(x=>x.method==='turn/start'),d+' no inference');if(t.ephemeral_release?.status==='unsubscribed')released++;}
required(released===probeDirs.length,'temporary context release');
const privateHome=JSON.parse(readArtifact(environment.observations.runtime,{roots:[root]})).isolation.home;required(!existsSync(privateHome),'final private temporary home removed');
const docs=['README.md','results-and-remaining.md','resume.md','implementation-notes.md','implementation-plan.md'];let links=0;
for(const file of docs){const text=readFileSync(join(root,file),'utf8');for(const m of text.matchAll(/\[[^\]]*\]\(([^)]+)\)/g)){let target=m[1].replace(/^<|>$/g,'');if(/^https?:|^#/.test(target))continue;target=target.split('#')[0];if(!target)continue;links++;const destination=resolve(dirname(join(root,file)),target);if(!existsSync(destination)&&!['records/final-check.json','bundle-manifest.json'].includes(relative(root,destination).replaceAll('\\','/')))errors.push('Missing documentation link: '+file+' -> '+target);}}
// Detect accidental copies of actual current credentials without printing their values.
const auth=JSON.parse(readFileSync(join(homedir(),'.codex/auth.json'))),sensitive=new Set(Object.values(auth.tokens??{}).filter(x=>typeof x==='string'&&x.length>=16));
for(const token of [auth.tokens?.access_token,auth.tokens?.id_token])try{const claims=JSON.parse(Buffer.from(token.split('.')[1],'base64url'));if(typeof claims.email==='string')sensitive.add(claims.email);}catch{}
const paths=[];function walk(d){for(const x of readdirSync(d,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){const p=join(d,x.name),rel=relative(root,p).replaceAll('\\','/');if(['bundle-manifest.json','records/final-check.json'].includes(rel))continue;if(x.isDirectory())walk(p);else if(x.isFile())paths.push({absolute:p,path:rel});}}walk(root);
const files=new Array(paths.length),leaks=[];let next=0;
await Promise.all(Array.from({length:16},async()=>{for(;;){const at=next++;if(at>=paths.length)return;const entry=paths[at],b=await readFile(entry.absolute);files[at]={path:entry.path,bytes:b.length,sha256:sha256(b)};for(const value of sensitive)if(b.includes(Buffer.from(value))){leaks.push(entry.path);break;}}}));
required(leaks.length===0,'actual credentials or account identifiers found in artifact bundle');
const manifest={schema_version:'N05-P3C-BUNDLE-0.1',created_at:new Date().toISOString(),candidate_sha256:code,files};
const result={artifact_integrity:errors.length?'failed':'passed',checked_at:new Date().toISOString(),candidate_sha256:code,local_tests:raw.test_count,local_passed:raw.passed,local_failed:raw.failed,pre_inference_readiness:decision.pre_inference_readiness,actual_model_evaluation:'not_run',evaluation_model_calls:0,protocol_probe_runs:probeDirs.length,temporary_contexts_released:released,original_files_verified:sourceTotal,document_files:docs.length,document_links:links,credential_scan_matches:leaks.length,bundle_files:files.length,errors};
if(errors.length){const file=join(root,'records','final-check-failed-'+Date.now()+'.json');writeFileSync(file,jsonBytes(result),{flag:'wx'});console.log(JSON.stringify({...result,record:file}));process.exitCode=1;}
else{const bytes=jsonBytes(manifest);writeFileSync(join(root,'bundle-manifest.json'),bytes,{flag:'wx'});result.bundle_sha256=sha256(bytes);writeFileSync(join(root,'records/final-check.json'),jsonBytes(result),{flag:'wx'});console.log(JSON.stringify(result));}
