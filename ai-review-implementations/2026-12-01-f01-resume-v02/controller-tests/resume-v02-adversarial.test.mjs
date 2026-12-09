import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile,writeFile } from 'node:fs/promises';
import path from 'node:path';
import { loadContinuation } from '../controller/continuation.mjs';
import { root,bytes } from './fixtures.mjs';
import { chainFixture } from './resume-v02-fixtures.mjs';
const load=f=>loadContinuation({rootDirectory:root,...f});
test('source inventory rejects a hidden unmanifested partial output',async()=>{
  const f=await chainFixture('hidden-output');await writeFile(path.join(f.sourceRoot,'execution/slots/MT07-R1/events/999999-partial-output.txt'),'hidden output',{flag:'wx'});
  await assert.rejects(load(f),/manifest|unaccount|inventory|hidden/i);
});
for(const problem of ['orphan-call','orphan-failure','orphan-output','orphan-transport','failed-call-missing','source-owner-substitution','parent-authorization-mutation','execution-after-stop','paused-first-failure','first-failure-accepted-state','failed-output-adopted'])test(`lineage rejects ${problem}`,async()=>{
  const f=await chainFixture(problem,{mutate:async f=>{
    const failed=f.summary.results.find(s=>s.slot_id==='MT07-R1').events[0],raw=JSON.parse(await readFile(failed.result_ref));
    if(problem.startsWith('orphan-')){
      const suffix={'orphan-call':'model-invocation.json','orphan-failure':'execution-failure.json','orphan-output':'raw-output.txt','orphan-transport':'transport-X/transport.json'}[problem];
      if(problem==='orphan-transport'){const {mkdir}=await import('node:fs/promises');await mkdir(path.join(path.dirname(failed.result_ref),'transport-X'));await writeFile(path.join(path.dirname(failed.result_ref),suffix),bytes({synthetic:true}));}
      else await writeFile(path.join(path.dirname(failed.result_ref),'events/999999-'+suffix),bytes({synthetic:true}));
    }else if(problem==='parent-authorization-mutation'){
      const p=path.join(f.sourceRoot,'parent-authorization.json'),a=JSON.parse(await readFile(p));a.new_turn_id='SUBSTITUTED';await writeFile(p,bytes(a));
    }else if(problem==='execution-after-stop'){
      const slot=f.summary.results.find(s=>s.slot_id==='MT07-R2');slot.events[0]={...f.summary.results[0].events[0]};await writeFile(slot.result_ref,bytes(slot));await writeFile(path.join(f.sourceRoot,'execution/batch-summary.json'),bytes(f.summary));
    }else if(problem==='failed-output-adopted'){
      const p=f.rejected.result_ref,r=JSON.parse(await readFile(p));r.modelReport.adoption.accepted=true;await writeFile(p,bytes(r));
    }else{
      if(problem==='failed-call-missing')delete raw.artifacts.call;
      if(problem==='source-owner-substitution')raw.artifacts.input=JSON.parse(await readFile(f.parent.summary.results[0].events[0].result_ref)).artifacts.input;
      if(problem==='paused-first-failure')raw.state.control='pause';
      if(problem==='first-failure-accepted-state')raw.state.accepted_output={forged:true};
      await writeFile(failed.result_ref,bytes(raw));
    }
  }});
  await assert.rejects(load(f));
});
