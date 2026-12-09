import { readFile, writeFile, readdir, stat } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { sha256 } from '../candidate/transport/codex.mjs';
import { inspectC03Plan, requiredFrozenPaths, requireAuthorizedEvaluation, authorizationEvidenceErrors, verifyFreeze } from '../evaluation/replay.mjs';
const root = fileURLToPath(new URL('..', import.meta.url));
const read = async rel => JSON.parse(await readFile(path.join(root, rel), 'utf8'));
const put = (rel, value) => writeFile(path.join(root, rel), JSON.stringify(value, null, 2)+'\n', {flag:'wx'});
const plan = await read('data/replay-plan.json');
const authorization = requireAuthorizedEvaluation(plan);
const instructions = (await readFile(path.join(root, 'candidate/basis/f01-contract-v03/prompts.md'), 'utf8')).match(/```text\r?\n([\s\S]*?)\r?\n```/)?.[1];
const authErrors = authorizationEvidenceErrors({authorization,instructions,evidence:await read(authorization.evidence_ref)});
if(authErrors.length) throw new Error(authErrors.join('; '));
const summary = await read('records/protocol-preflight-01/summary.json');
const outcomes = summary.outcomes;
if (summary.real_model_calls!==0 || outcomes.length!==3 || outcomes[0].status!=='completed' || outcomes[1].status!=='failed' || outcomes[2].status!=='failed' || outcomes.some(o=>o.response_request_count!==1 || o.unexpected_authorization_header_seen || o.tool_names.length)) throw new Error('Protocol preflight did not meet all conditions');
if (!(outcomes[2].detail.tool_events?.length>0)) throw new Error('Synthetic tool rejection was not observed');
if ((await readdir(summary.working_directory)).length) throw new Error('Preflight working directory is not empty');
const observations=[];
for (const mode of ['success','failure','tool']) {
  const requests = await read(`records/protocol-preflight-01/${mode}-requests.json`);
  const body = requests.find(r=>r.url.endsWith('/responses'))?.body;
  if (body?.instructions!==instructions || body.model!=='gpt-6.2-astra' || body.reasoning?.effort!=='xhigh' || body.tools?.length!==0 || body.store!==false || body.input?.length!==2 || body.input.some(m=>m.role!=='user') || body.input[1]?.content?.[0]?.text!=='{"synthetic_preflight":true}') throw new Error(`Unexpected request in ${mode}`);
  const {id:dynamicMessageId,...stableContext}=body.input[0];
  observations.push({mode,global_context_sha256:sha256(JSON.stringify(stableContext)),raw_context_sha256:sha256(JSON.stringify(body.input[0])),excluded_dynamic_message_id:dynamicMessageId,input_message_count:body.input.length,tool_names:[],instructions_sha256:sha256(body.instructions)});
}
if(new Set(observations.map(o=>o.global_context_sha256)).size!==1) throw new Error('Preflight context differs');
const preparation=await inspectC03Plan({root,plan});
if(preparation.status!=='passed'||preparation.rows.length!==36)throw new Error('Input preparation did not pass');
await put('records/preparation-before-live.json',preparation);
await put('records/preflight-acceptance.json',{kind:'f01_c03_v05_local_protocol_acceptance',date:'2026-11-29',timezone:'Asia/Seoul',status:'passed',actual_model_calls:0,prompt_sha256:sha256(instructions),success:true,synthetic_500_one_response:true,unexpected_tool_blocked:true,tools:[],working_directory_empty:true,observed_user_messages:2,global_context_sha256:observations[0].global_context_sha256,observations,source:'records/protocol-preflight-01/summary.json',limitation:'Local synthetic endpoint inspection. Live effective model and tool events are checked in each actual transport record.'});
const relativeFiles = new Set(requiredFrozenPaths(plan));
async function visit(rel){
  for(const e of await readdir(path.join(root,rel),{withFileTypes:true})){
    const name=path.posix.join(rel,e.name);
    if(e.isDirectory())await visit(name);else if(e.isFile())relativeFiles.add(name);
  }
}
for(const folder of ['candidate','evaluation','data'])await visit(folder);
for(const rel of ['records/preparation-before-live.json','records/copied-origin.json','records/originals-before.json','scripts/prepare-live.mjs','scripts/run-recorded.py','scripts/seal-execution.mjs','analysis/review-assignment.json','docs/evaluation-scope.md'])relativeFiles.add(rel);
const files=[];
for(const rel of [...relativeFiles].sort())files.push({path:rel,sha256:sha256(await readFile(path.join(root,rel))),bytes:(await stat(path.join(root,rel))).size});
const freeze={kind:'f01_c03_v05_execution_freeze',date:'2026-11-29',timezone:'Asia/Seoul',candidate:'N02-F01-0.5',files,planned_outputs:36,actual_model_outputs_at_seal:0,attempts_per_slot:1,maximum_concurrency:3,automatic_retries:0,technical_retries:0,user_final_semantic:'not_run'};
await put('records/execution-freeze.json',freeze);
const freezePath=path.join(root,'records/execution-freeze.json');
const freezeHash=sha256(await readFile(freezePath));
await verifyFreeze(root,freezePath,freezeHash);
process.stdout.write(JSON.stringify({status:'passed',fixed_files:files.length,freeze_sha256:freezeHash,planned_outputs:36,actual_model_calls:0})+'\n');
