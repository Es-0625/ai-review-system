import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
assert.ok(Array.isArray(globalThis.localForbiddenAttempts),'Frozen no-model preload must run first');
const output=process.env.C45_GUARD_OUTPUT;
assert.ok(output&&path.isAbsolute(output));
process.once('exit',exitCode=>{
 const attempts=globalThis.localForbiddenAttempts,clean=attempts.length===0;
 fs.writeFileSync(output,JSON.stringify({scope:'Strict production proof verification and actual inactive preparation only',exit_code:exitCode,forbidden_attempts:attempts,call_counts_verified:clean,actual_model_calls:clean?0:null,actual_probe_calls:clean?0:null,actual_auth_reads:clean?0:null,automatic_retries:0,actual_execution_authority:false})+'\n',{flag:'wx'});
});
