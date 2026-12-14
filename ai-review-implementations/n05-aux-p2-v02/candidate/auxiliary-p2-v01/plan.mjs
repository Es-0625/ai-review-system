import fs from 'node:fs';
import {createEnvironmentContract} from './environment-contract.mjs';
import {expectedRoles} from './process-roles.mjs';
import {join,resolve,relative} from 'node:path';
import {isDeepStrictEqual as same} from 'node:util';
import {hash,fileDescriptor,safePath,versions,inspectPlan as inspectAuxiliaryPlan} from '../auxiliary-v01/common.mjs';
import {loadPolicy,inspectPolicy,executionContext} from '../acceptance-v03/policy.mjs';
import {IDS,definitions,PLAN_VERSION,OUTPUT,hostPath,fixturePath,expectedPath,artifactPath,expectedEnvironment,argumentTemplate} from './definitions.mjs';

export function sourceSnapshot(root){
 const files=[];
 function visit(dir){for(const e of fs.readdirSync(join(root,dir),{withFileTypes:true})){const p=dir+'/'+e.name;if(e.isSymbolicLink())throw new Error('P2_SOURCE_ALIAS');if(e.isDirectory())visit(p);else if(e.isFile())files.push(fileDescriptor(root,p));else throw new Error('P2_SOURCE_KIND');}}
 visit('candidate');visit('reference');return files.sort((a,b)=>a.path.localeCompare(b.path,'en'));
}
export function createPlan(root,environmentRef){
 const env=JSON.parse(fs.readFileSync(safePath(root,environmentRef))),policy=loadPolicy(root);
 if(env.status!=='passed'||inspectPolicy(policy.value).status!=='passed')throw new Error('P2_PREPARATION_ENVIRONMENT_OR_POLICY');
 const node={path:process.execPath,version:process.version,sha256:hash(fs.readFileSync(process.execPath)),platform:process.platform,arch:process.arch};
 const cases=definitions.map(d=>({id:d.id,kind:d.kind,mode:d.mode,registered:d.registered,
  owner_source:fileDescriptor(root,hostPath(d.id)),fixture:fileDescriptor(root,fixturePath(d)),expectation_ref:fileDescriptor(root,expectedPath(d.id)),
  artifact_rel:artifactPath(d.id),directory_rel:OUTPUT+'/'+d.id,
  executable:d.id==='R05'?{path:join(root,'candidate/auxiliary-p2-v01/authored-absent-target.exe'),target_kind:'authored_missing_target',expected_absent:true,sha256:null}:{path:node.path,target_kind:'runtime_binary',sha256:node.sha256},
  process_images:{node:{path:node.path,sha256:node.sha256},console_host:env.console_host_image},
  environment:expectedEnvironment(d),argv_template:argumentTemplate(root,d),argv_shape:hash(JSON.stringify(argumentTemplate(root,d))),
  role:'local_fixture_auxiliary',process_role:'local_fake_server',expected_workers:0,expected_descendants:0,invocations:1,
  actual_status:'not_run'}));
 return {schema_version:PLAN_VERSION,plan_id:'N05-AUX-P2-FIXED-0.2',root,scope:'diagnostic',phase:'P2_local_process',output_rel:OUTPUT,
  environment_contract:createEnvironmentContract(process.env),support_image:env.console_host_image,
  node,python:{path:env.python_executable,version:env.python_version,sha256:env.python_sha256},environment_ref:fileDescriptor(root,environmentRef),
  policy:{path:policy.path,sha256:policy.sha256,native_case_ms:180000,outer_case_ms:195000,full_job_wall_limit_ms:null,formal_guard_unchanged:true},
  case_ids:[...IDS],repeats_per_case:1,concurrency:1,cases,required_files:sourceSnapshot(root),
  prior_p1:fileDescriptor(root,'reference/p1-evidence-v02.json'),original_case_plan:fileDescriptor(root,'reference/reproduction-cases-v01.json'),
  execution_context:executionContext(policy,'diagnostic'),actual_model_execution_allowed:false,automatic_retry:false,automatic_policy_change:false,
  authorization_scope:'prepare_only_until_separate_execution_authorization',R3_B:'undetermined',approval_ids_only:['DEC01','DEC02','DEC03'],approval_expanded:false,user_final_semantic_review:'not_run',
  execution_argv_template:[node.path,join(root,'candidate/auxiliary-p2-v01/cli.mjs'),'execute','p2-plan-v01.json','<PLAN_SHA256>','<AUTHORIZATION_PATH>','<AUTHORIZATION_SHA256>'],
  stop_new_cases_on:['unsettled_owned_job','preflight_or_binding_failure','source_or_original_preservation_failure','user_cancel'],
  ordinary_functional_mismatch:'preserve_and_continue_only_if_owned_job_settled',P2:'not_run',P3:'not_run',P4:'not_run',M1:'incomplete'};
}
export function inspectReadiness(root,plan){
 const errors=[];const need=(ok,code)=>{if(!ok)errors.push(code);};
 try{
  need(plan.schema_version===PLAN_VERSION&&plan.plan_id==='N05-AUX-P2-FIXED-0.2','P2_PLAN_VERSION');
  need(resolve(plan.root)===resolve(root)&&plan.scope==='diagnostic'&&plan.phase==='P2_local_process'&&plan.output_rel===OUTPUT,'P2_EXECUTION_SCOPE');
  need(plan.actual_model_execution_allowed===false&&plan.automatic_retry===false&&plan.automatic_policy_change===false&&plan.repeats_per_case===1&&plan.concurrency===1,'P2_AUTOMATION_SCOPE');
  need(plan.R3_B==='undetermined'&&same(plan.approval_ids_only,['DEC01','DEC02','DEC03'])&&plan.approval_expanded===false&&plan.user_final_semantic_review==='not_run','P2_APPROVAL_SCOPE');
  need(same(plan.case_ids,IDS)&&same(plan.cases?.map(c=>c.id),IDS),'P2_EXACT_CASE_SET');
  need(Array.isArray(plan.required_files)&&plan.required_files.length>0,'P2_REQUIRED_FILES_EMPTY');
  for(const row of plan.required_files??[]){
   try{need(hash(fs.readFileSync(safePath(root,row.path)))===row.sha256,'P2_REQUIRED_FILE_CHANGED');}
   catch(e){errors.push(e.code==='ENOENT'?'P2_REQUIRED_FILE_MISSING':'P2_REQUIRED_FILE_INVALID');}
  }
  if(errors.length)return result();
  need(same(sourceSnapshot(root),plan.required_files),'P2_SOURCE_SET_CHANGED');
  need(plan.node.path===process.execPath&&plan.node.version===process.version&&plan.node.platform===process.platform&&plan.node.arch===process.arch&&plan.node.platform==='win32'&&plan.node.arch==='x64'&&hash(fs.readFileSync(plan.node.path))===plan.node.sha256,'P2_NODE_RUNTIME');
  need(hash(fs.readFileSync(plan.python.path))===plan.python.sha256,'P2_PYTHON_RUNTIME');
  const envBytes=fs.readFileSync(safePath(root,plan.environment_ref.path)),env=JSON.parse(envBytes);
  need(hash(envBytes)===plan.environment_ref.sha256&&env.status==='passed'&&env.empty_job_probe===true&&env.journal_fault_probe===true&&env.fixture_processes_started===0&&env.model_calls===0&&env.pointer_bits===64&&env.platform==='win32'&&env.python_executable===plan.python.path&&env.python_sha256===plan.python.sha256,'P2_ENVIRONMENT_PROBE');
  need(same(plan.environment_contract,createEnvironmentContract(process.env)),'P2_ENVIRONMENT_CONTRACT');
  need(same(plan.support_image,env.console_host_image)&&plan.support_image?.source==='GetSystemDirectoryW'&&hash(fs.readFileSync(plan.support_image.path))===plan.support_image.sha256,'P2_SUPPORT_IMAGE_PIN');
  const p1Bytes=fs.readFileSync(safePath(root,plan.prior_p1.path)),p1=JSON.parse(p1Bytes);
  need(hash(p1Bytes)===plan.prior_p1.sha256&&p1.status==='static_stage_passed'&&p1.current_matched===36&&p1.current_extra_passed===20&&p1.runtime.executable_sha256===plan.node.sha256,'P2_PRIOR_STATIC_EVIDENCE');
  const policy=loadPolicy(root);need(inspectPolicy(policy.value).status==='passed'&&same(plan.policy,{path:policy.path,sha256:policy.sha256,native_case_ms:180000,outer_case_ms:195000,full_job_wall_limit_ms:null,formal_guard_unchanged:true})&&same(plan.execution_context,executionContext(policy,'diagnostic')),'P2_POLICY_BINDING');
  const originalBytes=fs.readFileSync(safePath(root,plan.original_case_plan.path)),original=JSON.parse(originalBytes);
  need(hash(originalBytes)===plan.original_case_plan.sha256,'P2_ORIGINAL_PLAN_CHANGED');
  for(const d of definitions){
   const c=plan.cases.find(c=>c.id===d.id);if(!c)continue;
   need(c.kind===d.kind&&c.mode===d.mode&&c.registered===d.registered&&c.directory_rel===OUTPUT+'/'+d.id&&c.artifact_rel===artifactPath(d.id),'P2_CASE_SCOPE');
   need(same(c.owner_source,fileDescriptor(root,hostPath(d.id)))&&same(c.fixture,fileDescriptor(root,fixturePath(d)))&&same(c.expectation_ref,fileDescriptor(root,expectedPath(d.id))),'P2_CASE_RESOURCES');
   need(same(c.argv_template,argumentTemplate(root,d))&&c.argv_shape===hash(JSON.stringify(c.argv_template))&&same(c.environment,expectedEnvironment(d)),'P2_CASE_ARGUMENTS_OR_ENVIRONMENT');
   const expected=JSON.parse(fs.readFileSync(safePath(root,c.expectation_ref.path))),originalCase=original.process_cases.find(x=>x.id===d.id);
   need(expected.case_id===d.id&&expected.expected_collection_status===originalCase.expected_evidence_status,'P2_EXPECTATION_SCOPE');
   need(same(c.process_images,{node:{path:plan.node.path,sha256:plan.node.sha256},console_host:plan.support_image})&&same(expected.expected_job_roles,expectedRoles(d.id)),'P2_PROCESS_ROLE_POLICY');
   if(d.id==='R05')need(c.executable.target_kind==='authored_missing_target'&&c.executable.path===join(root,'candidate/auxiliary-p2-v01/authored-absent-target.exe')&&c.executable.expected_absent===true&&c.executable.sha256===null&&!fs.existsSync(c.executable.path),'P2_AUTHORED_MISSING_TARGET');
   else need(same(c.executable,{path:plan.node.path,target_kind:'runtime_binary',sha256:plan.node.sha256}),'P2_CHILD_EXECUTABLE');
   if(c.registered)inspectAuxiliaryPlan(auxiliaryPlan(c),{root,execution_context:plan.execution_context});
   const source=fs.readFileSync(safePath(root,c.owner_source.path),'utf8');need(source.includes('{timeout:180000}')&&source.includes("runCase('"+d.id+"',t)"),'P2_NATIVE_GUARD_CONNECTION');
  }
  need(!fs.existsSync(join(root,OUTPUT)),'P2_OUTPUT_ALREADY_EXISTS');
 }catch(e){errors.push(e.code??'P2_READINESS_EXCEPTION');}
 return result();
 function result(){return {status:errors.length?'failed':'passed',technical_ready:!errors.length,execution_authorized:false,errors:[...new Set(errors)],actual_reproduction_cases_started:0,actual_model_calls:0};}
}
export function auxiliaryPlan(c){return {schema_version:versions.plan,scope:'diagnostic',actual_model_execution_allowed:false,automatic_retry:false,cases:[{...c,case_id:c.id}]};}
export function caseOptions(root,plan,planRef,c){
 return {root,directory:join(root,c.directory_rel),files:[resolve(root,c.owner_source.path)],bindings:{run_id:'N05-AUX-P2-'+c.id,execution_scope:'diagnostic',execution_policy_sha256:plan.policy.sha256,p2_plan_sha256:planRef.sha256},shardId:c.id,concurrency:1,pattern:null,localContainmentMs:195000,executionContext:plan.execution_context,auxiliaryPlan:c.registered?auxiliaryPlan(c):null,p2Case:{case_id:c.id,plan_path:planRef.path,plan_sha256:planRef.sha256},p2EnvironmentContract:plan.environment_contract,p2ProcessEvidence:true,pythonExecutable:plan.python.path};
}
export function readFixedPlan(root,path,sha256){
 const bytes=fs.readFileSync(safePath(root,path));if(hash(bytes)!==sha256)throw Object.assign(new Error('P2_PLAN_HASH'),{code:'P2_PLAN_HASH'});
 return {plan:JSON.parse(bytes),ref:{path,sha256}};
}
export function inspectAuthorization(root,ref,planRef){
 try{const b=fs.readFileSync(safePath(root,ref.path)),a=JSON.parse(b);
  if(hash(b)!==ref.sha256||a.schema_version!=='N05-AUX-P2-AUTHORIZATION-0.1'||a.approved!==true||a.evidence_origin!=='user_execution_authorization'||typeof a.source_ref!=='string'||!a.source_ref.trim()||a.plan_sha256!==planRef.sha256||!same(a.case_ids,IDS)||a.repeats_per_case!==1||a.actual_model_execution_allowed!==false||a.scope!=='P2_local_process')throw new Error();
  return {status:'passed',execution_authorized:true};
 }catch{return {status:'unavailable',execution_authorized:false,errors:['P2_EXECUTION_NOT_AUTHORIZED'],actual_reproduction_cases_started:0};}
}
