// Entirely local synthetic source execution. Never use these judgments in a live evaluation.
import { mkdir, readFile, writeFile, readdir } from 'node:fs/promises';
import path from 'node:path';
import { runMultiturn } from '../controller/session.mjs';
import { root, directory, options, bytes, plan, syntheticOutput } from './fixtures.mjs';
import { sha256 } from '../candidate/src/artifacts.mjs';

export async function sourceFixture(label, mutate) {
  const sourceRoot=await directory('source-'+label);await mkdir(sourceRoot);
  const files=['data/multiturn-plan.json','basis/semantic-review-rules-v05.raw.txt','candidate/basis/f01-contract-v03/prompts.md','candidate/basis/f01-rules-v07.json',...new Set(plan.schedule.map(s=>s.initial_input_ref))];
  for(const file of files){const dest=path.join(sourceRoot,file);await mkdir(path.dirname(dest),{recursive:true});await writeFile(dest,await readFile(path.join(root,file)),{flag:'wx'});}
  const execution=path.join(sourceRoot,'execution');
  const summary=await runMultiturn(await options('unused-'+label,{runDirectory:execution,selection:null,model:async({input,slot})=>{
    if(slot.slot_id==='MT02-R2'&&input.base_revision===2)throw Object.assign(new Error('local synthetic no-output transport failure'),{transport:{kind:'synthetic_no_output',actual_model_calls:0,output_present:false}});
    return {outputBytes:await syntheticOutput(input,slot),transport:{kind:'local_synthetic_sequence',actual_model_calls:0}};
  }}));
  const fixture={sourceRoot,execution,summary};if(mutate)await mutate(fixture);
  const manifest={files:[]};async function walk(folder){for(const entry of await readdir(folder,{withFileTypes:true})){const full=path.join(folder,entry.name);if(entry.isDirectory())await walk(full);else{const raw=await readFile(full);manifest.files.push({path:path.relative(sourceRoot,full).replaceAll('\\','/'),sha256:sha256(raw),bytes:raw.length});}}}await walk(sourceRoot);
  const manifestPath=path.join(sourceRoot,'final-artifact-manifest.json');await writeFile(manifestPath,bytes(manifest),{flag:'wx'});
  const authorization={schema_version:'F01-RESUME-0.1',kind:'f01_transport_resume_authorization',source_root:sourceRoot,source_manifest_ref:'final-artifact-manifest.json',source_manifest_sha256:sha256(bytes(manifest)),source_batch_ref:'execution/batch-summary.json',slot_id:'MT02-R2',event_number:3,attempt_id:'A02',new_turn_id:'T003-A02'};
  const resumeRecordPath=await directory('authorization-'+label+'.json');await writeFile(resumeRecordPath,bytes(authorization),{flag:'wx'});
  return {...fixture,manifest,manifestPath,authorization,resumeRecordPath,expectedResumeRecordSha256:sha256(bytes(authorization))};
}
export async function rewrite(file, change){const value=JSON.parse(await readFile(file));change(value);await writeFile(file,bytes(value));}
