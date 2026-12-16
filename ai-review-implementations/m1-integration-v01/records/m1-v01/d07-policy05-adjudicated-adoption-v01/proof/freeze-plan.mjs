import fs from 'node:fs';
import path from 'node:path';
import {digest} from './protection.mjs';
const home=path.resolve(import.meta.dirname,'..');
const test=fs.readFileSync(path.join(home,'tests/adoption.test.mjs'),'utf8');
const scenarios=[...test.matchAll(/^test\('([^']+)'/gm)].map(m=>m[1]);
if(scenarios.length!==27||new Set(scenarios).size!==27)throw new Error('Fixed 27 scenarios required');
const names=['adjudication.mjs','adoption.mjs','cli.mjs','dependency-manifest.json','evidence.mjs','identities.json',
  'source-manifest.json','tests/adoption.test.mjs','README.md','contract.md','preservation-before.json','proof/run-final.mjs','proof/protection.mjs'];
const sources=names.map(name=>{const b=fs.readFileSync(path.join(home,name));return {path:name,sha256:digest(b),bytes:b.length};});
const plan={schema_version:'D07-ADJUDICATION-FIXED-SUITE-PLAN-0.1',frozen_at:new Date().toISOString(),
  expected_tests:27,repetitions:1,automatic_retry:false,model_calls:0,scenarios,sources,
  mutation_method:'structured clones of verified data; filesystem corruption only in test fixtures; no production bypass',
  fixture_publication:'excluded',no_runtime_mock_is_actual_model_evidence:true,
  acceptance:'real Node exit 0, complete named TAP 27/27, no fail/skip/todo/cancel, unchanged snapshots and protected originals'};
fs.writeFileSync(path.join(home,'fixed-suite-plan.json'),JSON.stringify(plan,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({scenario_count:scenarios.length,source_files:sources.length}));
