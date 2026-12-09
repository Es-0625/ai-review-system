import {readFileSync,readdirSync,writeFileSync,existsSync} from 'node:fs';
import {resolve,join,relative} from 'node:path';
import {createHash} from 'node:crypto';
import {readArtifact} from '../../../ai-review-implementations/2026-12-02-n05-p3b-v01/candidate/src/artifacts.mjs';
const root=resolve(import.meta.dirname,'..'),base=resolve(root,'../../ai-review-implementations/2026-12-02-n05-p3b-v01'),sha=b=>createHash('sha256').update(b).digest('hex'),read=p=>JSON.parse(readFileSync(join(root,p))),errors=[];
const assert=(v,s)=>{if(!v)errors.push(s);},roots=[root,base];
const decision=read('decision.json'),summary=JSON.parse(readArtifact(decision.summary,{roots})),env=JSON.parse(readArtifact(decision.environment,{roots})),preflight=JSON.parse(readArtifact(decision.preflight,{roots}));
assert(summary.inspection_status==='completed'&&summary.live_readiness==='on_hold'&&summary.live_evaluation_authorized===false,'scope/status mismatch');
assert(preflight.status==='unavailable'&&preflight.actual_model_calls===0&&env.verification_status==='unavailable'&&env.tools_disabled===null,'partial evidence elevated to passed');
for(const ref of env.observations)readArtifact(ref,{roots});
const controls=read('records/controls-1796206634026/summary.json');
assert(controls.records.length===7&&controls.records.every(x=>x.evaluation_model_calls===0),'control case count/calls mismatch');
assert(controls.findings.before_call_all_blocked&&controls.findings.late_file_changes_all_block_adoption&&!controls.findings.late_file_changes_abort_waiting_transport&&controls.findings.explicit_abort_signal_received,'control findings mismatch');
const protocols=['protocol-1796206364059','protocol-1796206535815','protocol-1796206714990'];let temporaryContexts=0;
for(const dir of protocols){const o=read('records/'+dir+'/observation.json'),requests=read('records/'+dir+'/requests.json');assert(o.turn_start_requests===0&&o.evaluation_model_calls===0&&!requests.some(x=>x.method==='turn/start'),'unexpected model request '+dir);assert(o.ephemeral_release?.status==='unsubscribed','ephemeral context not released '+dir);temporaryContexts+=o.ephemeral_contexts;}
const pinned=read('records/protocol-1796206535815/observation.json'),alternative=read('records/protocol-1796206714990/observation.json');
assert(!pinned.model_catalog.matching.length&&alternative.model_catalog.matching.length===1,'model catalog comparison differs');
assert(pinned.instruction_sources.count===1&&alternative.instruction_sources.count===1,'instruction evidence differs');
const original=read('records/source-check-1796207187259.json');assert(original.status==='passed'&&original.verified_files===78305&&original.candidate_sha256===env.candidate_sha256,'original preservation failed');
let links=0;const docs=readdirSync(root).filter(x=>x.endsWith('.md'));
for(const file of docs){const text=readFileSync(join(root,file),'utf8');assert(!text.includes('\uFFFD'),'bad encoding '+file);for(const m of text.matchAll(/\[[^\]]*\]\(([^)]+)\)/g)){const dest=m[1].replace(/^<|>$/g,'').split('#')[0];if(!dest||/^[a-z]+:\/\//i.test(dest))continue;assert(existsSync(resolve(root,dest)),'broken link '+file+' -> '+dest);links++;}}
const files=[],excluded=['bundle-manifest.json','records/final-check.json'];
function walk(d){for(const item of readdirSync(d,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){const p=join(d,item.name),rel=relative(root,p).replaceAll('\\','/');if(item.isDirectory())walk(p);else if(item.isFile()&&!excluded.includes(rel)){const b=readFileSync(p);files.push({path:rel,bytes:b.length,sha256:sha(b)});}}}walk(root);
const manifest=Buffer.from(JSON.stringify({schema_version:'N05-P3C-PREFLIGHT-BUNDLE-0.1',date:'2026-12-02',excluded,files},null,2)+'\n');writeFileSync(join(root,'bundle-manifest.json'),manifest,{flag:'wx'});
for(const f of files){const b=readFileSync(join(root,f.path));assert(b.length===f.bytes&&sha(b)===f.sha256,'bundle mismatch '+f.path);}
const final={artifact_integrity:errors.length?'failed':'passed',inspection_completed:true,live_readiness:'on_hold',evaluation_model_calls:0,protocol_probe_runs:protocols.length,temporary_contexts_released:temporaryContexts,user_owned_chats_created:0,local_control_observations:7,late_control_signal_gap_preserved:true,original_files_verified:original.verified_files,document_files:docs.length,document_links:links,bundle_files:files.length,bundle_sha256:sha(manifest),errors};
writeFileSync(join(root,'records/final-check.json'),JSON.stringify(final,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(final));if(errors.length)process.exitCode=1;
