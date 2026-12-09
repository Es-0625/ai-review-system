import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
const root=path.resolve(import.meta.dirname,'..');
const source=path.resolve(root,'../../ai-review-implementations/2026-12-03-n05-m07-comparison-controller-v01');
const helper=path.resolve(root,'../2026-12-03-n05-control-separation-live-v01/scripts/environment-probe.mjs');
const sha=b=>createHash('sha256').update(b).digest('hex');
const read=p=>JSON.parse(fs.readFileSync(p));
const write=(p,value)=>{fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,typeof value==='string'||value instanceof Uint8Array?value:JSON.stringify(value,null,2)+'\n',{flag:'wx'});};
if(fs.existsSync(path.join(root,'records/preparation.json')))throw new Error('Preparation already exists; do not overwrite');
const manifestBytes=fs.readFileSync(path.join(source,'bundle-manifest.json')),manifest=JSON.parse(manifestBytes),audit=read(path.join(source,'records/final-audit.json'));
if(audit.status!=='passed'||audit.bundle_sha256!==sha(manifestBytes))throw new Error('Source seal mismatch');
const descriptors=[],copies=[];
const descriptor=p=>{const b=fs.readFileSync(p);return {record_ref:p,bytes:b.length,sha256:sha(b)};};
function copy(from,to){
 const b=fs.readFileSync(from),rel=path.relative(source,from).replaceAll('\\','/');
 if(!rel.startsWith('..')&&!['bundle-manifest.json','records/final-audit.json'].includes(rel)){
  const pin=manifest.files.find(f=>f.path===rel);if(!pin||pin.bytes!==b.length||pin.sha256!==sha(b))throw new Error('Copied source not sealed: '+rel);
 }
 write(path.join(root,to),b);const ref=descriptor(from);descriptors.push(ref);copies.push({path:to,source:ref});
}
// Copy only executable/data packages, never prior local or live run results as current evidence.
for(const f of manifest.files)if(['candidate/','legacy/','plan/','comparison-plan/','reference/'].some(p=>f.path.startsWith(p)))copy(path.join(source,f.path),f.path);
for(const p of ['README.md','run-guide.md','implementation-plan.md','results-and-remaining.md','verification.md','analysis/metrics.json','records/preparation.json','records/preservation-after.json','bundle-manifest.json','records/final-audit.json'])copy(path.join(source,p),'reference/controller/'+p);
copy(helper,'scripts/environment-probe.mjs');
const upstream=read(path.join(source,'records/preservation-after.json')).refs;
for(const ref of upstream)descriptors.push(ref);
const unique=[...new Map(descriptors.map(ref=>[ref.record_ref,ref])).values()];
for(const ref of unique){const b=fs.readFileSync(ref.record_ref);if(b.length!==ref.bytes||sha(b)!==ref.sha256)throw new Error('Source changed: '+ref.record_ref);}
const {candidateSnapshot}=await import('../candidate/evaluation/preflight.mjs');
const {loadComparisonPlan}=await import('../candidate/evaluation/comparison-plan.mjs');
const code=candidateSnapshot(),plan=loadComparisonPlan(path.join(root,'comparison-plan'));
if(code.sha256!==manifest.candidate_sha256||plan.plan_sha256!==manifest.plan_sha256)throw new Error('Copied code/plan differ');
write(path.join(root,'records/user-message.txt'),'권고대로 진행\n');
write(path.join(root,'records/approval-context.md'),'# 이번 실행의 승인 연결\n\n사용자 현재 메시지 원문: “권고대로 진행”\n\n직전 권고: “현재 환경·전송 경로 사전검사 후, 통과하면 고정 36건을 실제 모델로 비교 평가하는 것”\n\n출처: 현재 대화에서 직접 관측한 메시지. 메시지 ID를 추정하지 않는다. 이 승인은 사전검사와 고정 36건 실제 의미 평가에 한정하며, 개별 의미 판정의 최종 사용자 승인을 뜻하지 않는다.\n');
write(path.join(root,'records/authorization.json'),{schema_version:'N05-COMPARISON-AUTHORIZATION-0.1',source_kind:'user_message',live_evaluation:true,scope:'fixed_output_meaning_only',planned:36,generation_calls:0,directory:root,candidate_sha256:code.sha256,plan_sha256:plan.plan_sha256,user_message:descriptor(path.join(root,'records/user-message.txt')),context:descriptor(path.join(root,'records/approval-context.md')),user_final:'not_run',automatic_retries:0});
write(path.join(root,'control/current.json'),{schema_version:'N05-COMPARISON-CONTROL-0.1',action:'none',authorized:true,plan_sha256:plan.plan_sha256,revision:1});
write(path.join(root,'records/preparation.json'),{schema_version:'N05-FIXED-OUTPUT-LIVE-PREPARATION-0.1',created_at:new Date().toISOString(),client_date:'2026-12-03',timezone:'Asia/Seoul',source,source_seal:descriptor(path.join(source,'bundle-manifest.json')),candidate_sha256:code.sha256,plan_sha256:plan.plan_sha256,copies,source_refs:unique,live_evaluation_authorized:true,planned:36,generation_calls:0,user_final:'not_run'});
write(path.join(root,'records/preservation-before.json'),{status:'passed',phase:'before',files_checked:unique.length,refs:unique,errors:[],scope:'Directly copied controller files/helper/seals and upstream 316 referenced source files; not every historical file'});
fs.mkdirSync(path.join(root,'analysis'),{recursive:true});
console.log(JSON.stringify({root,copied:copies.length,original_refs:unique.length,candidate_sha256:code.sha256,plan_sha256:plan.plan_sha256,planned:36,actual_model_calls:0}));
