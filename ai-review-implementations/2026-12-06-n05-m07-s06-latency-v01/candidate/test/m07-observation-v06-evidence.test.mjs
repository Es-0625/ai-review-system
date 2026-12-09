import test from 'node:test';
import assert from 'node:assert/strict';
import {ROOT,api,read,directory,put,join} from './m07-observation-v06-fixtures.mjs';
let saved;
async function slot(){if(!saved){const m=await api(['workflow']);const r=m.runLocalV06({sourceId:'D11-R1-C',answerFile:join(ROOT,'plan-v06/samples/D11-R1-C.meaning.json'),directory:directory()});assert.equal(r.status,'passed',JSON.stringify(r));saved={slot:1,batch:1,source_id:'D11-R1-C',result:r};}return structuredClone(saved);}
async function inspect(value){const m=await api(['local-controller']);assert.equal(typeof m.inspectPersistedLocalSlot,'function','Need a persisted slot validation boundary including rendered bytes');return m.inspectPersistedLocalSlot(put(value));}
test('B13 persisted local slot links exact record/report and rendered bytes',async()=>{const r=await inspect(await slot());assert.equal(r.status,'passed',JSON.stringify(r));});
test('B13 missing persisted Markdown is unavailable before next slot/batch',async()=>{const s=await slot();s.result.report_markdown.record_ref=join(directory(),'missing.md');assert.equal((await inspect(s)).status,'unavailable');});
test('B13 readable but altered persisted Markdown is failed before continuation',async()=>{const s=await slot();s.result.report_markdown=put(Buffer.from('A fabricated passed report hides all uncertainty.'));assert.equal((await inspect(s)).status,'failed');});
test('B13 result record linkage cannot be replaced by a different valid artifact',async()=>{const s=await slot();s.result.record=s.result.validation;assert.equal((await inspect(s)).status,'failed');});
test('B13 result source and handoff references must agree with persisted report',async()=>{for(const change of [s=>s.source_id='D11-R3-C',s=>s.result.raw_response=s.result.request]){const s=await slot();change(s);assert.equal((await inspect(s)).status,'failed');}});
test('B13 known persisted failure outranks later missing display evidence',async()=>{const s=await slot();s.result.status='failed';s.result.report_markdown.record_ref=join(directory(),'missing.md');assert.equal((await inspect(s)).status,'failed');});
test('B13 persisted result cannot relabel observed local counts as one call',async()=>{const s=await slot();s.result.subject_actual_model_calls=1;assert.equal((await inspect(s)).status,'failed');});
