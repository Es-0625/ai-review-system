import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
assert.ok(Array.isArray(globalThis.localForbiddenAttempts),'Existing no-model preload must run first');
process.once('exit',()=>{
 const attempts=globalThis.localForbiddenAttempts;
 const clean=attempts.length===0;
 fs.writeFileSync(path.join(import.meta.dirname,'TASK07-actual-preparation-guard-v06.json'),JSON.stringify({scope:'Actual inactive build-local process only',forbidden_attempts:attempts,call_counts_verified:clean,actual_model_calls:clean?0:null,actual_probe_calls:clean?0:null,actual_auth_reads:clean?0:null,automatic_retries:0,actual_execution_authority:false})+'\n',{flag:'wx'});
});
