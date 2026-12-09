import {readFileSync,readdirSync,mkdirSync,existsSync} from 'node:fs';
import {join,resolve,relative} from 'node:path';
import {ArtifactStore,readArtifact,readPath,sha256,jsonBytes} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
export function candidateSnapshot(directory=resolve(import.meta.dirname,'..')){
 const entries=[];function visit(d){for(const x of readdirSync(d,{withFileTypes:true}).sort((a,b)=>a.name.localeCompare(b.name))){const p=join(d,x.name);if(x.isDirectory())visit(p);else if(x.isFile()){const b=readFileSync(p);entries.push({path:relative(directory,p).replaceAll('\\','/'),bytes:b.length,sha256:sha256(b)});}}}visit(directory);
 return {files:entries,sha256:sha256(jsonBytes(entries))};
}
export function loadPlan(planDirectory){
 const directory=resolve(planDirectory),manifest=strictParse(readFileSync(join(directory,'evaluation-manifest.json')));
 return {directory,manifest,schedule:strictParse(readFileSync(join(directory,'generation-schedule.json'))).slots,controls:strictParse(readFileSync(join(directory,'control-scenarios.json'))).scenarios};
}
export async function preflightEvaluation({planDirectory,executionMode,directory,authorizationRef=null,environmentEvidenceRef=null,localCheckRef=null,roots=[]}){
 const runDir=resolve(directory);mkdirSync(runDir,{recursive:true});const store=new ArtifactStore(join(runDir,'preflight')),checks=[];
 const add=(id,status,reason)=>checks.push({id,status,reason});
 const allowed=[...roots,runDir,resolve(planDirectory)];
 let plan=null,planHash=null,codeHash=null;
 try{
  plan=loadPlan(planDirectory);const lock=readPath(join(plan.directory,'bundle-manifest.json'),{roots:[plan.directory]});planHash=lock.descriptor.sha256;
  for(const f of strictParse(lock.bytes).files)readArtifact({record_ref:resolve(plan.directory,f.path),bytes:f.bytes,sha256:f.sha256},{roots:[plan.directory]});
  add('PLAN_HASH','passed','고정 계획 묶음 바이트 확인');
  if(plan.schedule.length!==72||plan.controls.length!==12||plan.manifest.dataset.files.length!==12)throw new Error('Fixed plan counts differ');
  if(new Set(plan.schedule.map(x=>x.slot_id)).size!==72||plan.schedule.some(x=>!['candidate','baseline'].includes(x.arm)))throw new Error('Schedule identifiers/arms invalid');
  add('SCHEDULE','passed','72 생성 슬롯·12 제어·12 자료 확인');
  if(!['live','simulation'].includes(executionMode))throw new Error('Explicit execution mode required');
  const snapshot=candidateSnapshot();codeHash=snapshot.sha256;
  add('CODE_SNAPSHOT','passed','현재 적용본 해시 계산');
 }catch(e){add('PLAN_OR_CODE',e.code==='ENOENT'?'unavailable':'failed',e.message);}
 let authorization=null,environment=null;
 if(executionMode==='live'){
  try{
   if(!authorizationRef)throw new Error('실제 모델 평가 권한 기록 없음');
   authorization=strictParse(readArtifact(authorizationRef,{roots:allowed}));
   if(authorization.schema_version!=='N05-EVALUATION-AUTHORIZATION-0.1'||authorization.source_kind!=='user_message'||authorization.live_evaluation!==true||authorization.plan_sha256!==planHash||resolve(authorization.directory??'')!==runDir)throw new Error('권한의 대상 계획/실행 폴더/실제 실행 범위 불일치');
   readArtifact(authorization.user_message,{roots:allowed});add('LIVE_AUTHORIZATION','passed','해당 계획·실행 폴더의 사용자 권한 근거 확인');
  }catch(e){add('LIVE_AUTHORIZATION','unavailable',e.message);}
  try{
   if(!localCheckRef)throw new Error('현재 코드의 통과한 로컬 검사 증거 없음');
   const proof=strictParse(readArtifact(localCheckRef,{roots:allowed}));
   if(proof.exit_code!==0||proof.actual_model_calls!==0||proof.candidate_sha256!==codeHash||proof.test_count<224||proof.failed!==0)throw new Error('현재 코드 해시와 실제 로컬 검사 결과 불일치');
   const raw=strictParse(readArtifact(proof.raw_test_record,{roots:allowed}));
   if(['exit_code','actual_model_calls','candidate_sha256','test_count','failed'].some(k=>raw[k]!==proof[k])||raw.candidate_sha256_after!==codeHash||raw.full_suite!==true||!Number.isSafeInteger(raw.test_count)||raw.test_count<224)throw new Error('로컬 검사 원기록·현재 코드·전체 검사 여부 불일치');
   add('LOCAL_CHECK','passed','현재 코드의 전체 로컬 회귀 검사 원기록 연결');
  }catch(e){add('LOCAL_CHECK','unavailable',e.message);}
  try{
   if(!environmentEvidenceRef)throw new Error('현재 환경·인증 관측 기록 없음');
   environment=strictParse(readArtifact(environmentEvidenceRef,{roots:allowed}));
   if(environment.schema_version!=='N05-ENVIRONMENT-0.1'||environment.source_kind!=='actual_local_probe'||resolve(environment.directory??'')!==runDir||environment.plan_sha256!==planHash||environment.candidate_sha256!==codeHash||environment.auth_status!=='available'||environment.model!=='gpt-6.2-astra'||environment.effort!=='xhigh'||environment.service_tier!=='default'||environment.tools_disabled!==true)throw new Error('현재 환경 관측 대상/설정/인증 불일치');
   for(const ref of environment.observations??[])readArtifact(ref,{roots:allowed});
   if(!environment.observations?.length)throw new Error('실제 환경 관측 원기록 없음');
   add('LIVE_ENVIRONMENT','passed','현재 실행 폴더·계획·코드에 연결된 관측 확인');
  }catch(e){add('LIVE_ENVIRONMENT','unavailable',e.message);}
 }else add('LIVE_ENVIRONMENT','not_run','로컬 시뮬레이션은 현재 실제 모델·인증을 확인하지 않음');
 const status=checks.some(c=>c.status==='failed')?'failed':checks.some(c=>c.status==='unavailable')?'unavailable':'passed';
 const value={schema_version:'N05-PREFLIGHT-0.1',status,execution_mode:executionMode,plan_sha256:planHash,candidate_sha256:codeHash,checks,live_environment_verified:executionMode==='live'&&checks.some(c=>c.id==='LIVE_ENVIRONMENT'&&c.status==='passed'),actual_model_calls:0};
 const artifact=store.append('preflight-result',value);return {...value,artifact,authorization,environment};
}

