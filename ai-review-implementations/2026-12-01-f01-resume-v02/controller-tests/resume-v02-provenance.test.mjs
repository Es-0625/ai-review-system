import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile,writeFile } from 'node:fs/promises';
import path from 'node:path';
import { sha256 } from '../candidate/src/artifacts.mjs';
import { loadContinuation } from '../controller/continuation.mjs';
import { root,bytes } from './fixtures.mjs';
import { chainFixture } from './resume-v02-fixtures.mjs';
for(const problem of ['wrong-totals','substituted-slot-provenance','lost-invoked-turn'])test(`pinned chain rejects ${problem}`,async()=>{
  const f=await chainFixture(problem,{mutate:async f=>{
    if(problem==='wrong-totals')f.summary.totals.completed_paths++;
    if(problem==='substituted-slot-provenance'){
      const slot=f.summary.results[0];slot.source_slot_record=f.summary.results[1].source_slot_record;await writeFile(slot.result_ref,bytes(slot));
    }
    if(problem==='lost-invoked-turn'){
      const event=f.summary.results.find(s=>s.slot_id==='MT02-R2').events[2],result=JSON.parse(await readFile(event.result_ref));
      result.state.used_turn_ids=result.state.used_turn_ids.filter(id=>id!=='T003');
      const raw=bytes(result.state);await writeFile(result.artifacts.state.record_ref,raw);result.artifacts.state={...result.artifacts.state,bytes:raw.length,sha256:sha256(raw)};await writeFile(event.result_ref,bytes(result));
    }
    await writeFile(path.join(f.sourceRoot,'execution/batch-summary.json'),bytes(f.summary));
  }});
  await assert.rejects(loadContinuation({rootDirectory:root,...f}));
});
