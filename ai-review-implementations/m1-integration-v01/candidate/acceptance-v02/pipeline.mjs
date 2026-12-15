import {loadPolicy,inspectPolicy,executionContext} from '../acceptance-v03/policy.mjs';
import {buildCommonReport,formalReportGate} from '../acceptance-v03/report.mjs';
import fs from 'node:fs';import {join,resolve} from 'node:path';import {spawnSync} from 'node:child_process';import {randomUUID} from 'node:crypto';
import {candidateSnapshot} from '../evaluation/preflight.mjs';import {inspectAcceptancePreparation,ordinaryFile} from '../acceptance-v01/readiness.mjs';
import {ownedRun,put,hash} from './owned-run.mjs';import {collectShard} from './collect.mjs';
const samePolicy=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const load=p=>JSON.parse(fs.readFileSync(p,'utf8')),ROOT=resolve(import.meta.dirname,'../..');
const descriptor=(root,rel)=>{const b=fs.readFileSync(ordinaryFile(root,rel));return {path:rel,sha256:hash(b),bytes:b.length};};
function inventory(root){const files=[];function visit(dir){for(const e of fs.readdirSync(dir,{withFileTypes:true})){const p=join(dir,e.name);if(e.isSymbolicLink())throw new Error('Test inventory alias');if(e.isDirectory())visit(p);else if(e.isFile()&&e.name.endsWith('.test.mjs'))files.push(descriptor(root,p.slice(root.length+1).replaceAll('\\','/')));}}visit(join(root,'candidate/test'));return files.sort((a,b)=>a.path.localeCompare(b.path));}
function runtime(){
 const r=spawnSync('python',['-c','import json,sys;print(json.dumps({"path":sys.executable,"version":sys.version}))'],{encoding:'utf8',windowsHide:true});if(r.status!==0)throw new Error('Python runtime unavailable');const python=JSON.parse(r.stdout);
 return {node_version:process.version,node_executable:process.execPath,node_sha256:hash(fs.readFileSync(process.execPath)),python_executable:python.path,python_version:python.version,python_sha256:hash(fs.readFileSync(python.path)),inherited_node_options:process.env.NODE_OPTIONS??null};
}
export function freezePlan({root=ROOT,directory,runId=randomUUID()}){
 root=resolve(root);fs.mkdirSync(directory);const preparation=inspectAcceptancePreparation(root);put(join(directory,'preparation.json'),preparation);
 if(preparation.status!=='passed'){put(join(directory,'blocked.json'),{status:preparation.status,tests_started:0,actual_model_calls:0});throw new Error('Preparation blocks freezing');}
 if(process.env.NODE_OPTIONS)throw new Error('Explicit review required for inherited NODE_OPTIONS; no silent replacement');
 const before=candidateSnapshot(join(root,'candidate')),files=inventory(root),prior=load(join(root,'records/collector-v01/baseline-required-tests.json')).files;
 if(!prior.every(p=>files.some(f=>f.path===p.path)))throw new Error('Prior required test missing');
 const definition=load(join(root,'acceptance-plan-v01/fixed-ten-selection-v01.json'));
 if(definition.cases.length!==10)throw new Error('Exactly ten fixed cases required');
 const policy=loadPolicy(root);
 const plan={execution_scope:'formal_acceptance',execution_policy:policy,schema_version:'N05-REAL-LOCAL-ACCEPTANCE-0.3',kind:'real_local_acceptance',run_id:runId,root,candidate_sha256:before.sha256,files,fixed:definition.cases.map(c=>({...c,source_planned_native_timeout_ms:c.planned_native_timeout_ms,planned_native_timeout_ms:policy.value.formal_guard.applies_to.includes(c.case_id)?policy.value.formal_guard.native_case_limit:c.planned_native_timeout_ms,guard_policy_override:policy.value.formal_guard.applies_to.includes(c.case_id)?policy.sha256:null,current_file:descriptor(root,c.file)})),runtime:runtime(),profiles:{fixed_file_concurrency:policy.value.formal_execution.fixed_file_concurrency,full_file_concurrency:policy.value.formal_execution.full_file_concurrency,repetitions:1,automatic_retry:false,automatic_profile_change:false},dependencies:descriptor(root,'candidate/acceptance-v01/dependency-pins.json'),contract:descriptor(root,policy.value.formal_execution.contract_ref),baseline_required_count:125,actual_model_calls:0,live_08_ready:false};
 if(candidateSnapshot(join(root,'candidate')).sha256!==before.sha256)throw new Error('Candidate changed during freeze');
 put(join(directory,'plan.json'),plan);put(join(directory,'candidate-lock.json'),before);
 const bindings={execution_scope:plan.execution_scope,execution_policy_sha256:policy.sha256,run_id:runId,candidate_sha256:before.sha256,plan_sha256:hash(fs.readFileSync(join(directory,'plan.json'))),test_inventory_sha256:hash(JSON.stringify(files)),dependency_inventory_sha256:plan.dependencies.sha256,runtime_version:plan.runtime.node_version,executable_sha256:plan.runtime.node_sha256,python_executable_sha256:plan.runtime.python_sha256};put(join(directory,'bindings.json'),bindings);
 const resumeCheck=inspectPolicy(policy.value);put(join(directory,'resume-policy-check.json'),resumeCheck);
 return {plan,bindings,directory:resolve(directory),resumeCheck};
}
export function inspectFrozen({plan,bindings,directory}){
 const errors=[];const check=(ok,name)=>{if(!ok)errors.push(name);};
 try{
  check(plan.execution_scope==='formal_acceptance'&&bindings.execution_scope==='formal_acceptance','formal scope missing');
  check(samePolicy(loadPolicy(plan.root),plan.execution_policy)&&bindings.execution_policy_sha256===plan.execution_policy?.sha256,'execution policy changed');
  check(plan.kind==='real_local_acceptance'&&plan.schema_version==='N05-REAL-LOCAL-ACCEPTANCE-0.3','wrong plan kind');check(hash(fs.readFileSync(join(directory,'plan.json')))===bindings.plan_sha256,'plan changed');
  check(plan.run_id===bindings.run_id&&plan.candidate_sha256===bindings.candidate_sha256,'plan binding differs');check(candidateSnapshot(join(plan.root,'candidate')).sha256===bindings.candidate_sha256,'candidate changed');
  check(hash(JSON.stringify(inventory(plan.root)))===bindings.test_inventory_sha256,'test inventory changed');
  check(hash(fs.readFileSync(ordinaryFile(plan.root,plan.dependencies.path)))===bindings.dependency_inventory_sha256,'dependency pins changed');check(plan.contract.path===plan.execution_policy.value.formal_execution.contract_ref&&hash(fs.readFileSync(ordinaryFile(plan.root,plan.contract.path)))===plan.contract.sha256,'contract changed');
  const current=runtime();check(JSON.stringify(current)===JSON.stringify(plan.runtime),'runtime changed');
  check(inspectAcceptancePreparation(plan.root).status==='passed','preparation no longer ready');
  check(plan.profiles.fixed_file_concurrency===1&&plan.profiles.full_file_concurrency===plan.execution_policy.value.formal_execution.full_file_concurrency&&plan.profiles.repetitions===1&&!plan.profiles.automatic_retry&&!plan.profiles.automatic_profile_change,'profile differs');
 }catch(e){errors.push(e.message);}
 const policyCheck=inspectPolicy(plan.execution_policy?.value);
 return {status:errors.length||policyCheck.status==='failed'?'failed':policyCheck.status,errors:[...errors,...policyCheck.errors],missing:policyCheck.missing,tests_started:0,actual_model_calls:0};
}
export async function sequenceFixed(cases,runCase,{canContinue=()=>true}={}){
 const results=[];let stopped=false;
 for(const c of cases){
  if(stopped||!await canContinue()){stopped=true;results.push({id:c.case_id,status:'not_run',quiescent:false});continue;}
  let r;try{r=await runCase(c);}catch(e){r={status:'unavailable',quiescent:false,error:e.message};}
  results.push({id:c.case_id,...r});if(!r.quiescent)stopped=true;
 }
 return {status:results.length>0&&results.every(r=>r.status==='passed'&&r.quiescent)?'passed':results.some(r=>r.status==='failed')?'failed':'unavailable',cases:results,automatic_retry:false,automatic_profile_change:false};
}
export function fullGate(fixed,bindings){const ids=Array.from({length:10},(_,i)=>'T'+String(i+1).padStart(2,'0'));return fixed?.status==='passed'&&fixed.cases?.length===10&&new Set(fixed.cases.map(r=>r.id)).size===10&&fixed.cases.every(r=>ids.includes(r.id)&&r.status==='passed'&&r.quiescent)&&JSON.stringify(fixed.bindings)===JSON.stringify(bindings)&&fixed.file_concurrency===1&&fixed.repetitions===1&&fixed.automatic_retry===false&&fixed.automatic_profile_change===false;}
export async function executePlan({directory,output,signal}){
 const frozen={directory:resolve(directory),plan:load(join(directory,'plan.json')),bindings:load(join(directory,'bindings.json'))};const {plan,bindings}=frozen;
 fs.mkdirSync(output);const before=inspectFrozen(frozen);put(join(output,'preflight.json'),before);
 if(before.status!=='passed'||signal?.aborted){const blocked={status:before.status==='passed'?'not_run':before.status,fixed_starts:0,full_starts:0,actual_model_calls:0,full_proof_issued:false,R3_B:'undetermined',approval_expanded:false,user_final_semantic_review:'not_run'};put(join(output,'summary.json'),blocked);return blocked;}
 put(join(directory,'execution-claim.json'),{run_id:bindings.run_id,output:resolve(output),automatic_retry:false});
 const execute=async(c,index)=>{
  const dir=join(output,'fixed-'+c.case_id),files=[join(plan.root,c.file)],pattern='^'+c.name.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'$';
  await ownedRun({root:plan.root,directory:dir,files,bindings,shardId:'fixed-'+c.case_id,concurrency:1,pattern,executionContext:executionContext(plan.execution_policy),signal});
  const report=collectShard(dir,{expectedBindings:bindings,expectedFiles:files,expectedPattern:pattern,expectedConcurrency:1,requireT01:c.case_id==='T01'});put(join(dir,'collected.json'),report);
  const common=buildCommonReport(dir,report,{scope:plan.execution_scope,policy:plan.execution_policy,expectedBindings:bindings});put(join(dir,'common-report.json'),common);
  return {status:report.status==='passed'&&!common.formal_eligible?'unavailable':report.status,common_report:common,common_report_sha256:hash(fs.readFileSync(join(dir,'common-report.json'))),quiescent:report.job?.quiescent===true&&(c.case_id!=='T01'||report.t01?.phases?.cleanup?.status==='passed'),directory:dir,collected_sha256:hash(fs.readFileSync(join(dir,'collected.json')))};
 };
 const fixed=await sequenceFixed(plan.fixed,execute,{canContinue:()=>!signal?.aborted&&candidateSnapshot(join(plan.root,'candidate')).sha256===bindings.candidate_sha256});fixed.bindings=bindings;fixed.file_concurrency=1;fixed.repetitions=1;put(join(output,'fixed-summary.json'),fixed);
 const afterFixed=inspectFrozen(frozen);put(join(output,'after-fixed-check.json'),afterFixed);
 if(!fullGate(fixed,bindings)||!formalReportGate(fixed.cases.map(r=>r.common_report),bindings,plan.execution_policy,{expectedCount:10})||afterFixed.status!=='passed'||signal?.aborted){const stopped={status:signal?.aborted?'not_run':fixed.status==='passed'?(afterFixed.status==='passed'?'unavailable':afterFixed.status):fixed.status,fixed,full_starts:0,full_proof_issued:false,actual_model_calls:0,live_08_ready:false};put(join(output,'summary.json'),stopped);return stopped;}
 const fullDir=join(output,'full'),files=plan.files.map(r=>join(plan.root,r.path));
 await ownedRun({root:plan.root,directory:fullDir,files,bindings,shardId:'full',concurrency:plan.profiles.full_file_concurrency,executionContext:executionContext(plan.execution_policy),signal});
 const full=collectShard(fullDir,{expectedBindings:bindings,expectedFiles:files,expectedPattern:null,expectedConcurrency:plan.profiles.full_file_concurrency,requireT01:true});put(join(fullDir,'collected.json'),full);
 const fullCommon=buildCommonReport(fullDir,full,{scope:plan.execution_scope,policy:plan.execution_policy,expectedBindings:bindings});put(join(fullDir,'common-report.json'),fullCommon);
 const after=inspectFrozen(frozen);put(join(output,'after-full-check.json'),after);
 const passed=full.status==='passed'&&formalReportGate([fullCommon],bindings,plan.execution_policy,{expectedCount:1})&&after.status==='passed'&&!signal?.aborted,result={status:passed?'passed':'failed',bindings,fixed,full_starts:1,full_status:full.status,full_counts:full.counts,full_common_report:fullCommon,required_files:files.length,full_proof_issued:passed,actual_model_calls:0,live_08_ready:false,user_final_semantic_review:'not_run',R3_B:'undetermined',approval_ids_only:['DEC01','DEC02','DEC03'],approval_expanded:false};
 if(passed)put(join(output,'full-local-proof.json'),{...result,schema_version:'N05-FULL-LOCAL-PROOF-0.3',source:'fresh_owned_kernel_and_native_records',full_collected:{path:'full/collected.json',sha256:hash(fs.readFileSync(join(fullDir,'collected.json')))},full_common_report_ref:{path:'full/common-report.json',sha256:hash(fs.readFileSync(join(fullDir,'common-report.json')))},raw_files:full.raw});
 put(join(output,'summary.json'),result);return result;
}
