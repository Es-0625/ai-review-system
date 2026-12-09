// Read-only overlays and authorization variants of actual pinned sources; no model calls.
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
// Keep the actual source authorization and prompt together, read-only.
const historicalRoot=path.resolve(root,'../2026-12-01-f01-resume-v02');
const baseRaw=await originalRead(path.join(historicalRoot,'records/resume-probe-input-v02.json'));
assert.equal(sha256(baseRaw),'1c5c83fb2bf9f3a9dabb9bce2075ca0a9c9148df135d94d81f5f0623e7d4b67b','Read-only actual probe input changed');
async function record(authorization,label){const resumeRecordPath=await directory(label+'.json');await originalWrite(resumeRecordPath,bytes(authorization),{flag:'wx'});return {rootDirectory:historicalRoot,resumeRecordPath,expectedResumeRecordSha256:sha256(bytes(authorization))};}
for(const turnId of ['T002','t002'])test(`recovery turn ${turnId} cannot alias a later scheduled transport directory`,async()=>{
  const authorization={...JSON.parse(baseRaw),new_turn_id:turnId};
  await assert.rejects(loadContinuation(await record(authorization,'future-turn-collision-'+turnId)),/later|planned|turn.*collid/i);
});
test('nonempty completed commentary on a failed transport is partial output and cannot resume',async()=>{
  const authorization=JSON.parse(baseRaw),manifestPath=path.join(authorization.source_root,authorization.source_manifest_ref),manifestRaw=await originalRead(manifestPath);
  assert.equal(sha256(manifestRaw),authorization.source_manifest_sha256);
  const manifest=JSON.parse(manifestRaw),target=path.join(authorization.source_root,'execution/slots/MT07-R1/transport-T001/stdout.raw.jsonl');
  const lines=(await originalRead(target,'utf8')).trimEnd().split(/\r?\n/).map(JSON.parse),end=lines.find(e=>e.method==='turn/completed');
  lines.splice(lines.indexOf(end),0,{method:'item/completed',params:{threadId:end.params.threadId,turnId:end.params.turn.id,item:{id:'synthetic-partial-commentary',type:'agentMessage',phase:'commentary',text:'Synthetic partial model output before transport failure.'}}});
  const patched=Buffer.from(lines.map(e=>JSON.stringify(e)).join('\n')+'\n'),entry=manifest.files.find(e=>canonical(path.join(authorization.source_root,e.path))===canonical(target));entry.sha256=sha256(patched);entry.bytes=patched.length;
  const patchedManifest=bytes(manifest);authorization.source_manifest_sha256=sha256(patchedManifest);authorization.source_bundle.find(s=>canonical(s.source_root)===canonical(authorization.source_root)).source_manifest_sha256=sha256(patchedManifest);
  const args=await record(authorization,'partial-commentary-authorization'),folder=await directory('partial-commentary-overlay');await fs.mkdir(folder);
  await originalWrite(path.join(folder,'stdout.overlay.jsonl'),patched,{flag:'wx'});await originalWrite(path.join(folder,'manifest.overlay.json'),patchedManifest,{flag:'wx'});
  const overlay=new Map([[canonical(target),patched],[canonical(manifestPath),patchedManifest]]);let outcome;
  fs.readFile=async(file,options)=>{const raw=overlay.get(canonical(file));if(raw===undefined)return originalRead(file,options);const encoding=typeof options==='string'?options:options?.encoding;return encoding?raw.toString(encoding):Buffer.from(raw);};syncBuiltinESMExports();
  try{await loadContinuation(args);outcome={status:'accepted'};}catch(error){outcome={status:'rejected',message:error.message};}finally{fs.readFile=originalRead;syncBuiltinESMExports();}
  await originalWrite(path.join(folder,'result.json'),bytes({...outcome,original_files_mutated:false,target_model_calls:0}),{flag:'wx'});
  assert.equal(outcome.status,'rejected','Partial commentary output was mistaken for a no-output failure');assert.match(outcome.message,/partial|output/i);
});
