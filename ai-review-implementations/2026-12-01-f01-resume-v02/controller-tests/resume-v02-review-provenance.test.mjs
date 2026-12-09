import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { sha256 } from '../candidate/src/artifacts.mjs';
import { loadContinuation,consumeContinuation } from '../controller/continuation.mjs';
import { root } from './fixtures.mjs';
import { chainFixture } from './resume-v02-fixtures.mjs';
test('legacy AI aggregate provenance resolves the old value in its actual slot record',async()=>{
  const f=await chainFixture('review-provenance'),data=consumeContinuation(await loadContinuation({rootDirectory:root,...f}));
  const event=data.inherited.get('MT03-R1').events[1],legacy=event.legacy_ai_semantic,raw=await readFile(legacy.source_event_record.record_ref);
  assert.equal(sha256(raw),legacy.source_event_record.sha256);assert.ok(Array.isArray(JSON.parse(raw).events),'Legacy value provenance must refer to the actual slot aggregate record');
  assert.equal(JSON.parse(raw).events.find(e=>e.event_number===legacy.event_number).ai_semantic,legacy.value);
  const result=JSON.parse(await readFile(legacy.result_record.record_ref));assert.equal(result.modelReport.review_status.ai.status,event.ai_semantic);assert.equal(legacy.value,'undetermined');assert.equal(event.ai_semantic,'not_run');
});
