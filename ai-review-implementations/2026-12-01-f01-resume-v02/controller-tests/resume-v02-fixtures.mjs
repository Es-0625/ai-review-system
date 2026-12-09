// Synthetic lineage only; these fixtures never call a model service.
import { mkdir, readFile, writeFile, readdir } from 'node:fs/promises';
import path from 'node:path';
import { sha256 } from '../candidate/src/artifacts.mjs';
import { runMultiturn } from '../controller/session.mjs';
import { loadContinuation } from '../controller/continuation.mjs';
import { sourceFixture } from './continuation-fixtures.mjs';
import { root, directory, bytes, plan, options, syntheticOutput } from './fixtures.mjs';

export async function copyFrozenInputs(sourceRoot) {
  await mkdir(sourceRoot);
  for(const file of ['data/multiturn-plan.json','basis/semantic-review-rules-v05.raw.txt','candidate/basis/f01-contract-v03/prompts.md','candidate/basis/f01-rules-v07.json',...new Set(plan.schedule.map(s=>s.initial_input_ref))]) {
    const dest=path.join(sourceRoot,file);await mkdir(path.dirname(dest),{recursive:true});await writeFile(dest,await readFile(path.join(root,file)),{flag:'wx'});
  }
}
export async function pin(rootDirectory, manifestRef='final-artifact-manifest.json') {
  const manifest={files:[]};
  async function walk(folder) {for(const entry of await readdir(folder,{withFileTypes:true})) {
    const file=path.join(folder,entry.name);if(entry.isDirectory())await walk(file);
    else if(file!==path.join(rootDirectory,manifestRef)){const raw=await readFile(file);manifest.files.push({path:path.relative(rootDirectory,file).replaceAll('\\','/'),sha256:sha256(raw),bytes:raw.length});}
  }}
  await walk(rootDirectory);await writeFile(path.join(rootDirectory,manifestRef),bytes(manifest));
  return {source_root:rootDirectory,source_manifest_ref:manifestRef,source_manifest_sha256:sha256(bytes(manifest)),source_batch_ref:'execution/batch-summary.json'};
}
export async function authorize(latest, sources, overrides={}) {
  const authorization={schema_version:'F01-RESUME-0.2',kind:'f01_transport_resume_authorization',...latest,source_bundle:sources,slot_id:'MT07-R1',event_number:1,attempt_id:'A03',new_turn_id:'T001-A03',...overrides};
  const resumeRecordPath=await directory('v02-authorization-'+path.basename(latest.source_root)+'.json');await writeFile(resumeRecordPath,bytes(authorization),{flag:'wx'});
  return {authorization,resumeRecordPath,expectedResumeRecordSha256:sha256(bytes(authorization))};
}
export async function syntheticResponse(input,slot) {
  const out=JSON.parse(await syntheticOutput(input,slot));out.turn_id=input.turn_id;return bytes(out);
}
export async function chainFixture(label,{mutate,formatSlot='MT03-R1',formatRevision=1}={}) {
  const parent=await sourceFixture(label+'-parent');
  const sourceRoot=await directory(label+'-child');await copyFrozenInputs(sourceRoot);
  const resumeRecordPath=path.join(sourceRoot,'parent-authorization.json');await writeFile(resumeRecordPath,bytes(parent.authorization),{flag:'wx'});
  const continuation=await loadContinuation({rootDirectory:root,resumeRecordPath,expectedResumeRecordSha256:parent.expectedResumeRecordSha256});
  const summary=await runMultiturn(await options(label+'-execution',{selection:null,runDirectory:path.join(sourceRoot,'execution'),continuation,model:async({input,slot})=>{
    if(slot.slot_id==='MT07-R1')throw new Error('Synthetic first-request no-output capacity failure');
    const out=JSON.parse(await syntheticResponse(input,slot));
    if(slot.slot_id===formatSlot&&input.base_revision===formatRevision)out.summary.goal[0].basis='_explicit';
    return {outputBytes:bytes(out),transport:{kind:'local_synthetic_sequence',actual_model_calls:0}};
  }}));
  // Preserve the exact legacy aggregate bug while the actual report/display say not_run.
  const rejected=summary.results.find(s=>s.slot_id===formatSlot).events[formatRevision];
  rejected.ai_semantic='undetermined';
  const outcome=summary.results.find(s=>s.slot_id===formatSlot);
  await writeFile(outcome.result_ref,bytes(outcome));await writeFile(path.join(sourceRoot,'execution/batch-summary.json'),bytes(summary));
  const fixture={parent,sourceRoot,summary,rejected};if(mutate)await mutate(fixture);
  const latest=await pin(sourceRoot),old={source_root:parent.sourceRoot,source_manifest_ref:'final-artifact-manifest.json',source_manifest_sha256:parent.authorization.source_manifest_sha256,source_batch_ref:'execution/batch-summary.json'};
  return {...fixture,latest,sources:[old,latest],...await authorize(latest,[old,latest])};
}
