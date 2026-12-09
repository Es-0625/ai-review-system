// Read-only overlays of pinned original evidence. No model/service calls or original writes.
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { syncBuiltinESMExports } from 'node:module';
import { sha256 } from '../candidate/src/artifacts.mjs';
import { loadContinuation } from '../controller/continuation.mjs';
import { root,directory,bytes } from './fixtures.mjs';

const originalRead=fs.readFile.bind(fs),originalWrite=fs.writeFile.bind(fs);
const canonical=file=>path.resolve(file instanceof URL?fileURLToPath(file):String(file)).toLowerCase();
const sourceRoot=path.resolve(root,'../../ai-review-evaluations/2026-11-30-presentation-handoff-live-v01');
const sourceManifest=path.join(sourceRoot,'records/final-artifact-manifest.json');
const originalManifestSha='134d7e1fac1836e3ecfd7303104f845cda1664d84391b90401d005c4e57b5e42';
const prohibited=[
  ['completed-command',{method:'item/completed',params:{item:{id:'synthetic-overlay-tool',type:'commandExecution',command:'local evidence test only'}}}],
  ['completed-function',{method:'rawResponseItem/completed',params:{item:{type:'function_call',name:'synthetic.test'}}}],
  ['started-custom',{method:'codex/event/item_started',params:{msg:{item:{type:'custom_tool_call',name:'synthetic.test'}}}}],
  ['completed-shell',{method:'codex/event/item_completed',params:{msg:{item:{type:'local_shell_call'}}}}],
  ['completed-web',{method:'rawResponseItem/completed',params:{item:{type:'web_search_call'}}}],
  ['approval-request',{id:999,method:'item/commandExecution/requestApproval',params:{}}],
];
for(const [label,injected] of prohibited)test(`raw ${label} cannot be hidden by an empty tool_events summary`,async()=>{
  const folder=await directory('raw-tool-'+label);await fs.mkdir(folder);
  const manifestBytes=await originalRead(sourceManifest);assert.equal(sha256(manifestBytes),originalManifestSha,'Original source changed before read-only overlay');
  const manifest=JSON.parse(manifestBytes),target=path.join(sourceRoot,'execution/slots/MT01-R1/transport-T001/stdout.raw.jsonl');
  const lines=(await originalRead(target,'utf8')).trimEnd().split(/\r?\n/).map(JSON.parse),end=lines.find(event=>event.method==='turn/completed');
  lines.splice(lines.indexOf(end),0,{...injected,params:{threadId:end.params.threadId,turnId:end.params.turn.id,...injected.params}});
  const patched=Buffer.from(lines.map(event=>JSON.stringify(event)).join('\n')+'\n');
  const entry=manifest.files.find(file=>canonical(path.join(sourceRoot,file.path))===canonical(target));entry.sha256=sha256(patched);entry.bytes=patched.length;
  const patchedManifest=bytes(manifest),resumeRecordPath=path.join(folder,'authorization.json');
  const authorization={schema_version:'F01-RESUME-0.1',kind:'f01_transport_resume_authorization',source_root:sourceRoot,source_manifest_ref:'records/final-artifact-manifest.json',source_manifest_sha256:sha256(patchedManifest),source_batch_ref:'execution/batch-summary.json',slot_id:'MT02-R2',event_number:3,attempt_id:'A02',new_turn_id:'T003-A02'};
  await originalWrite(resumeRecordPath,bytes(authorization),{flag:'wx'});
  await originalWrite(path.join(folder,'stdout.overlay.jsonl'),patched,{flag:'wx'});await originalWrite(path.join(folder,'manifest.overlay.json'),patchedManifest,{flag:'wx'});
  const overlay=new Map([[canonical(target),patched],[canonical(sourceManifest),patchedManifest]]);let outcome;
  fs.readFile=async(file,options)=>{const value=overlay.get(canonical(file));if(value===undefined)return originalRead(file,options);const encoding=typeof options==='string'?options:options?.encoding;return encoding?value.toString(encoding):Buffer.from(value);};
  syncBuiltinESMExports();
  // Historical raw-evidence tests must use that execution's frozen prompt.
  // The current controller is still under test; no historical files are written.
  try{await loadContinuation({rootDirectory:sourceRoot,resumeRecordPath,expectedResumeRecordSha256:sha256(bytes(authorization))});outcome={status:'accepted'};}
  catch(error){outcome={status:'rejected',message:error.message};}
  finally{fs.readFile=originalRead;syncBuiltinESMExports();}
  await originalWrite(path.join(folder,'result.json'),bytes({...outcome,original_files_mutated:false,target_model_calls:0}),{flag:'wx'});
  assert.equal(outcome.status,'rejected','Actual prohibited raw tool event was ignored');assert.match(outcome.message,/prohibited|tool|approval/i);
});

test('changed current prompt cannot resume a historical model execution',async()=>{
  const manifest=await originalRead(sourceManifest);assert.equal(sha256(manifest),originalManifestSha);
  const authorization={schema_version:'F01-RESUME-0.1',kind:'f01_transport_resume_authorization',source_root:sourceRoot,source_manifest_ref:'records/final-artifact-manifest.json',source_manifest_sha256:originalManifestSha,source_batch_ref:'execution/batch-summary.json',slot_id:'MT02-R2',event_number:3,attempt_id:'A02',new_turn_id:'T003-A02'};
  const resumeRecordPath=await directory('changed-prompt-authorization.json');await originalWrite(resumeRecordPath,bytes(authorization),{flag:'wx'});
  await assert.rejects(loadContinuation({rootDirectory:root,resumeRecordPath,expectedResumeRecordSha256:sha256(bytes(authorization))}),/Source plan\/prompt\/rules\/first input changed: candidate\/basis\/f01-contract-v03\/prompts.md/);
});
