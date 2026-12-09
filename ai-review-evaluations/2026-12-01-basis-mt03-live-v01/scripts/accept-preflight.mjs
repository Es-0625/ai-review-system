import assert from 'node:assert/strict';
import { readFile,writeFile,readdir,stat } from 'node:fs/promises';
import path from 'node:path';
import { sha256 } from '../candidate/src/artifacts.mjs';
import { loadPlan } from '../controller/plan.mjs';
import { validateLivePrerequisites } from '../controller/live.mjs';
const root=process.cwd(),json=v=>JSON.stringify(v,null,2)+'\n';
const put=async(p,v)=>writeFile(path.join(root,p),json(v),{flag:'wx'});
const pre='records/transport-preflight-01';const s=JSON.parse(await readFile(path.join(root,pre,'summary.json')));
assert.equal(s.real_model_calls,0);assert.deepEqual(s.outcomes.map(o=>o.mode),['success','failure','tool']);
const [ok,fail,tool]=s.outcomes;assert.equal(ok.status,'completed');assert.equal(fail.status,'failed');assert.equal(tool.status,'failed');
for(const o of s.outcomes){assert.equal(o.response_request_count,1);assert.equal(o.unexpected_authorization_header_seen,false);assert.deepEqual(o.tool_names,[]);}
assert.ok(tool.detail.error.includes('tool'));assert.equal((await readdir(s.working_directory)).length,0);
const plan=await loadPlan(root);let globalText=null;const observed=[];
for(const mode of ['success','failure','tool']){
 const rows=JSON.parse(await readFile(path.join(root,pre,`${mode}-requests.json`)));const request=rows.find(r=>r.url.endsWith('/responses')).body;
 assert.equal(request.instructions,plan.instructions);assert.equal(request.model,'gpt-6.2-astra');assert.equal(request.reasoning.effort,'xhigh');assert.deepEqual(request.tools,[]);
 assert.equal(request.input.length,2);assert.equal(request.input[1].content[0].text,'{"synthetic_preflight":true}');
 const context=request.input[0].content[0].text;assert.ok(context.startsWith('# AGENTS.md instructions'));
 if(globalText===null)globalText=context;else assert.equal(context,globalText);
 observed.push({mode,prompt_sha256:sha256(request.instructions),global_context_sha256:sha256(context),tools:request.tools,model:request.model,reasoning:request.reasoning});
}
await writeFile('records/observed-global-instructions-exact.txt',globalText,{flag:'wx'});
const resume=JSON.parse(await readFile('records/evaluation-source.json'));
const previous=JSON.parse(await readFile(path.join(resume.source_root,'records/preflight-acceptance.json')));
assert.equal(sha256(globalText),previous.global_context_sha256,'Global instructions differ from previous baseline');
const oldEnvironment=JSON.parse(await readFile('records/environment-before-live.json'));
const globalFile='<USER_HOME>/.codex/AGENTS.md';
const environment={...oldEnvironment,files:[...oldEnvironment.files,{path:globalFile,sha256:sha256(await readFile(globalFile)),bytes:(await stat(globalFile)).size}],observed_global_context_sha256:sha256(globalText),supersedes:'records/environment-before-live.json',change:'Added the actually observed unchanged global instruction file to runtime integrity checks; original first record preserved.'};
await put('records/environment-before-live-v02.json',environment);
const acceptance={kind:'f01_multiturn_local_protocol_preflight_acceptance',date:'2026-12-01',timezone:'Asia/Seoul',status:'passed',expected_success_observed:true,synthetic_500_response_request_count:fail.response_request_count,synthetic_unexpected_tool_blocked:tool.status==='failed'&&tool.detail.error.includes('tool'),synthetic_tool_response_request_count:tool.response_request_count,
 actual_evaluation_model_calls:0,unknown_credentials_observed:false,outbound_tool_names:[],fixed_prompt_exact_match:true,prompt_sha256:sha256(plan.instructions),working_directory:s.working_directory,working_directory_empty:true,
 environment_sha256:sha256(await readFile('records/environment-before-live-v02.json')),transport_sha256:sha256(await readFile('candidate/transport/appserver.mjs')),transport_config_sha256:sha256(await readFile('candidate/transport/codex.mjs')),
 source_records:pre,observed_user_message_count:2,global_context_sha256:sha256(globalText),same_global_context_as_previous_evaluation:true,global_context_record:'records/observed-global-instructions-exact.txt',observations:observed,real_model_availability:'not_yet_observed',real_model_preflight_policy:'No extra live smoke call; first planned trial is first actual observation.'};
await put('records/preflight-acceptance.json',acceptance);
await validateLivePrerequisites({preflightPath:'records/preflight-acceptance.json',environmentPath:'records/environment-before-live-v02.json',instructions:plan.instructions});
console.log(json({status:'passed',actual_evaluation_model_calls:0,planned:plan.counts,global_context:'same as previous evaluation; recorded and hash-bound'}));
