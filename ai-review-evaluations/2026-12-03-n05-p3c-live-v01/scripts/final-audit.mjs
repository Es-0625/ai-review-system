import {readFileSync,writeFileSync,readdirSync,existsSync} from 'node:fs';
import {readFile} from 'node:fs/promises';
import {resolve,join,relative,dirname} from 'node:path';
import {homedir} from 'node:os';
import {candidateSnapshot,loadPlan} from '../candidate/evaluation/preflight.mjs';
import {readArtifact,readPath,sha256,jsonBytes} from '../candidate/src/artifacts.mjs';
const root=resolve(import.meta.dirname,'..'),errors=[],requireThat=(ok,label)=>{if(!ok)errors.push(label);},load=p=>JSON.parse(readFileSync(join(root,p)));
const prep=load('records/preparation.json'),ready=load('records/live-readiness.json'),exit=load('records/live-exit.json'),code=candidateSnapshot().sha256;
requireThat(code===prep.candidate_sha256&&code===ready.candidate_sha256,'fixed candidate code');
requireThat(ready.status==='passed'&&ready.checks.every(x=>x.status==='passed'),'authorized live preflight');
for(const ref of [ready.authorization,ready.environment,ready.local_check,ready.preflight])readArtifact(ref,{roots:[root]});
const local=JSON.parse(readArtifact(ready.local_check,{roots:[root]})),rawTest=JSON.parse(readArtifact(local.raw_test_record,{roots:[root]}));
requireThat(rawTest.full_suite===true&&rawTest.test_count===388&&rawTest.passed===388&&rawTest.failed===0&&rawTest.candidate_sha256===code&&rawTest.candidate_sha256_after===code,'388 current-code local tests');
const plan=loadPlan(join(root,'plan')),lock=load('plan/bundle-manifest.json');for(const f of lock.files)readArtifact({record_ref:resolve(root,'plan',f.path),bytes:f.bytes,sha256:f.sha256},{roots:[join(root,'plan')]});
requireThat(readPath(join(root,'plan/bundle-manifest.json'),{roots:[root]}).descriptor.sha256===prep.plan_sha256,'fixed plan manifest');
const resultFiles=readdirSync(join(root,'records')).filter(x=>/evaluation-result\.json$/.test(x));requireThat(resultFiles.length===1,'one evaluation result');
const evaluation=load('records/'+resultFiles[0]),summaryFiles=readdirSync(join(root,'reports')).filter(x=>/summary\.json$/.test(x));requireThat(summaryFiles.length===1,'one canonical summary');const summary=load('reports/'+summaryFiles[0]);
const plannedIds=[...plan.schedule.map(x=>x.slot_id),...plan.controls.map(x=>x.id)];
requireThat(plannedIds.length===84&&evaluation.rows.length===84&&summary.slots.length===84&&new Set(evaluation.rows.map(x=>x.slot_id)).size===84&&evaluation.rows.every(x=>plannedIds.includes(x.slot_id)),'fixed 72+12 denominator and unique outcomes');
requireThat(evaluation.execution_mode==='live'&&summary.execution_mode==='live'&&evaluation.simulated_model_calls===0,'live evaluation, no synthetic model counts');
requireThat(!existsSync(join(root,'execution/.evaluation.lock')),'evaluation process released lock');
requireThat(exit.error===null&&[0,2].includes(exit.exit_code),'observed evaluator exit');
const common=new Map(),runtimeIssues=[];let generation=0,meaning=0,unknownDispatches=0,received=0,adapterCount=0,started=0,finished=0,runtimeObservations=0;
for(const row of evaluation.rows){const d=join(root,'execution/slots',row.slot_id),start=join(d,'started.json'),finish=join(d,'finished.json');
 if(existsSync(start)){started++;const startRef=readPath(start,{roots:[root]}).descriptor;if(existsSync(finish)){finished++;const f=JSON.parse(readFileSync(finish));requireThat(f.start_sha256===startRef.sha256,row.slot_id+' start binding');const terminal=JSON.parse(readArtifact(f.result,{roots:[root]}));requireThat(terminal.slot_id===row.slot_id&&terminal.status===row.status,row.slot_id+' terminal binding');}}
 if(row.status==='not_run'){requireThat(!existsSync(start),row.slot_id+' unattempted record');continue;}
 if(row.run_artifact){const run=JSON.parse(readArtifact(row.run_artifact,{roots:[root]}));for(const ref of [run.provenance?.model_input,run.provenance?.raw_model_output,run.published_report,run.semantic_review?.ai?.request_record,run.semantic_review?.ai?.response_record].filter(Boolean))readArtifact(ref,{roots:[root]});if(run.provenance?.raw_model_output)received++;}
 if(row.lane==='semantic'&&row.common_input_sha256){if(!common.has(row.case_id))common.set(row.case_id,new Set());common.get(row.case_id).add(row.common_input_sha256);}
 for(const [name,lane] of [['transport','generation'],['meaning-transport','meaning']]){const p=join(d,name,'transport.json');if(!existsSync(p))continue;adapterCount++;const t=JSON.parse(readFileSync(p));requireThat(t.execution_mode==='live'&&t.automatic_retries===0&&t.simulated_model_calls===0,row.slot_id+' '+name+' fixed transport');if(t.actual_model_calls===null)unknownDispatches++;else{requireThat([0,1].includes(t.actual_model_calls),row.slot_id+' '+name+' one dispatch maximum');if(lane==='generation')generation+=t.actual_model_calls;else meaning+=t.actual_model_calls;}
  if(t.source_transport_record)readArtifact(t.source_transport_record,{roots:[root]});
  if(t.runtime_observation?.isolation){runtimeObservations++;const isolated=t.runtime_observation.isolation;if(isolated.cleanup_status!=='passed'||isolated.source_auth_unchanged!==true||isolated.permissions?.status!=='passed'||existsSync(isolated.home))runtimeIssues.push({slot:row.slot_id,role:lane,cleanup_status:isolated.cleanup_status,source_auth_unchanged:isolated.source_auth_unchanged,permissions:isolated.permissions?.status,temporary_home_remaining:existsSync(isolated.home)});}
  const input=readFileSync(join(d,name,'model-input.raw.json'));requireThat(sha256(input)===t.input_sha256,row.slot_id+' '+name+' exact input');
  if(lane==='generation')requireThat(!Object.hasOwn(JSON.parse(input),'development_expectation'),row.slot_id+' no evaluator oracle in generation input');
  if(t.output_present){const b=readFileSync(join(d,name,'output.raw.json'));requireThat(sha256(b)===t.output_sha256,row.slot_id+' '+name+' immutable output');}
 }
}
requireThat(started===finished,'all started slots terminal; no automatic repeat of unknown slots');
requireThat([...common.values()].every(x=>x.size===1),'same semantic input across arms and repeats');
const dispatches=unknownDispatches?null:generation+meaning;
requireThat(evaluation.actual_model_calls===dispatches&&summary.actual_model_calls===dispatches,'model dispatch accounting');
requireThat(summary.user_final==='not_run'&&summary.slots.every(x=>x.user_final==='not_run'),'no fabricated user final confirmation');
const metrics=load('analysis/metrics.json');requireThat(metrics.actual_model_calls===summary.actual_model_calls&&metrics.control_matches===summary.control_matches&&metrics.not_run===summary.not_run,'analysis summary binding');readArtifact(metrics.summary,{roots:[root]});
for(const phase of ['before','after']){const p=load('records/preservation-'+phase+'.json');requireThat(p.status==='passed'&&p.files_checked===136114&&p.source_final_unchanged===true&&p.errors.length===0,'original preservation '+phase);}
const docs=readdirSync(root).filter(x=>x.endsWith('.md'));let links=0;
for(const doc of docs){const content=readFileSync(join(root,doc),'utf8');for(const m of content.matchAll(/\[[^\]]*\]\(([^)]+)\)/g)){const target=m[1].replace(/^<|>$/g,'').split('#')[0];if(!target||/^https?:/.test(target))continue;links++;const destination=resolve(dirname(join(root,doc)),target),rel=relative(root,destination).replaceAll('\\','/');requireThat(existsSync(destination)||['records/final-audit.json','bundle-manifest.json'].includes(rel),'document link '+doc+' '+target);}}
const auth=JSON.parse(readFileSync(join(homedir(),'.codex/auth.json'))),sensitive=new Set(Object.values(auth.tokens??{}).filter(x=>typeof x==='string'&&x.length>=16));for(const token of [auth.tokens?.access_token,auth.tokens?.id_token])try{const c=JSON.parse(Buffer.from(token.split('.')[1],'base64url'));if(typeof c.email==='string')sensitive.add(c.email);}catch{}
const paths=[];function walk(d){for(const e of readdirSync(d,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){const p=join(d,e.name),rel=relative(root,p).replaceAll('\\','/');if(['bundle-manifest.json','records/final-audit.json'].includes(rel))continue;if(e.isDirectory())walk(p);else if(e.isFile())paths.push({path:rel,absolute:p});}}walk(root);
const files=new Array(paths.length),leaks=[];let next=0;await Promise.all(Array.from({length:16},async()=>{for(;;){const i=next++;if(i>=paths.length)return;const p=paths[i],b=await readFile(p.absolute);files[i]={path:p.path,bytes:b.length,sha256:sha256(b)};for(const s of sensitive)if(b.includes(Buffer.from(s))){leaks.push(p.path);break;}}}));requireThat(leaks.length===0,'current actual credentials absent from saved bundle');
const result={schema_version:'N05-LIVE-AUDIT-0.1',checked_at:new Date().toISOString(),artifact_integrity:errors.length?'failed':'passed',candidate_sha256:code,planned_semantic_slots:72,planned_controls:12,started_slots:started,finished_slots:finished,not_run:summary.not_run,actual_generation_dispatches:generation,actual_meaning_dispatches:meaning,unknown_dispatch_counts:unknownDispatches,actual_model_dispatches:dispatches,received_review_outputs:received,transport_records:adapterCount,runtime_isolation_observations:runtimeObservations,runtime_isolation_issues:runtimeIssues,case_input_hash_groups:common.size,controls_matched:summary.control_matches,original_files_preserved:136114,local_tests:388,user_final:'not_run',credential_scan_matches:leaks.length,document_files:docs.length,document_links:links,bundle_files:files.length,errors,note:'Artifact integrity is separate from evaluation quality, server acceptance, and user semantic confirmation.'};
if(errors.length){const file=join(root,'records','audit-failed-'+Date.now()+'.json');writeFileSync(file,jsonBytes(result),{flag:'wx'});console.log(JSON.stringify({...result,record:file}));process.exitCode=1;}
else{const manifest=jsonBytes({schema_version:'N05-LIVE-BUNDLE-0.1',created_at:new Date().toISOString(),candidate_sha256:code,files});writeFileSync(join(root,'bundle-manifest.json'),manifest,{flag:'wx'});result.bundle_sha256=sha256(manifest);writeFileSync(join(root,'records/final-audit.json'),jsonBytes(result),{flag:'wx'});console.log(JSON.stringify(result));}
