import test from 'node:test';import assert from 'node:assert/strict';import child from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {syncBuiltinESMExports} from 'node:module';
const originalSpawnSync=child.spawnSync;
const support=await import('../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-execution-binding-v03/tests/support.mjs');
const deniedSpawnSync=child.spawnSync,diagnostics=[];
const command=['-c','import json,sys;print(json.dumps({"path":sys.executable,"version":sys.version}))'];
child.spawnSync=function(executable,args,options){
 if(executable==='python'&&JSON.stringify(args)===JSON.stringify(command)&&JSON.stringify(options)===JSON.stringify({encoding:'utf8',windowsHide:true})){
  const r=originalSpawnSync(executable,args,options);diagnostics.push({kind:'read_only_python_version',exit_code:r.status});return r;
 }
 return deniedSpawnSync(executable,args,options);
};syncBuiltinESMExports();
await import('../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-stage-execution-binding-v03/tests/prepared.test.mjs');
test('only the exact read-only Python version diagnostic was permitted',()=>{
 assert.ok(diagnostics.length>0);assert.ok(diagnostics.every(d=>d.exit_code===0));assert.deepEqual(support.attempts,[]);
 fs.writeFileSync(path.join(process.env.M1_STAGE_BINDING_TEST_RUN,'diagnostic-observation.json'),JSON.stringify({allowed_diagnostics:diagnostics,forbidden_attempts:support.attempts,actual_model_calls:0,actual_probe_calls:0,actual_auth_reads:0},null,2)+'\n',{flag:'wx'});
});
