import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {here, r, desc, decoded, save, read} from './dependencies.mjs';

const mode = process.argv[2], name = process.argv[3];
assert.ok(['red', 'green', 'verify'].includes(mode)); assert.match(name, /^(red|green|verify)-\d{3}$/);
assert.ok(name.startsWith(mode + '-'));
const directory = join(here, 'proof', name); fs.mkdirSync(directory, {recursive: false});
const suite = mode === 'red' ? {tests: ['expectation-regression.test.mjs'], expected_tests: 3, expected_failures: 3}
  : mode === 'green' ? {tests: ['expectation-regression.test.mjs'], expected_tests: 3, expected_failures: 0}
  : read(join(here, 'suite-freeze.json'));
const preservation = read(join(here, 'preservation-before.json'));
for (const ref of preservation.files) decodedBytes(ref);
function decodedBytes(ref) { const actual = desc(ref.record_ref); assert.deepEqual(actual, ref); }
const local = mode === 'verify' ? [...suite.local_sources,desc(join(here,'suite-freeze.json'))] :
  ['expectation-regression.test.mjs', 'dependencies.mjs', 'run-proof.mjs',
    ...(mode==='green'?['cases/D10.json','cases/D13.json','cases/P03.json','alignment-metadata.json']:[])].map(n => desc(join(here,n)));
for (const ref of local) decodedBytes(ref);
const before = [...preservation.files, ...local];
const plan = {mode, expected_tests: suite.expected_tests, expected_failures: suite.expected_failures,
  tests: suite.tests.map(n => desc(join(here,n))), repetitions: 1, automatic_retry: false,
  dependencies: desc(join(here,'preservation-before.json')), frozen_files: before,
  source_selection: mode === 'red' ? 'original supported wholeflow-materials-v01' : 'derived checker copy',
  fixture_limits: 'D10 historical raw; D13/P03 local counterfactual scope-only reuse, never actual observations or approval'};
save(join(directory,'plan.json'),plan); save(join(directory,'before.json'),{files:before});
const env = {...process.env}; delete env.SCOPE_REGRESSION_SOURCE;
if(mode==='red') env.SCOPE_REGRESSION_SOURCE=join(r,'wholeflow-materials-v01');
const child = spawnSync(process.execPath,['--test','--test-reporter=tap','--test-concurrency=1',...suite.tests.map(n=>join(here,n))],
  {cwd:here,env,encoding:'utf8',maxBuffer:16*1024*1024,windowsHide:true});
fs.writeFileSync(join(directory,'stdout.tap'),child.stdout??'',{flag:'wx'});
fs.writeFileSync(join(directory,'stderr.txt'),child.stderr??'',{flag:'wx'});
const after=before.map(ref=>desc(ref.record_ref)); save(join(directory,'after.json'),{files:after});
const counts=Object.fromEntries(['tests','pass','fail','cancelled','skipped','todo'].map(key=>{
  const found=[...(child.stdout??'').matchAll(new RegExp('^# '+key+' (\\d+)\\s*$','gm'))];
  return [key,found.length===1?Number(found[0][1]):null];
}));
const unchanged=JSON.stringify(before)===JSON.stringify(after);
const passed=child.error===undefined&&child.signal===null&&child.status===(mode==='red'?1:0)&&
  counts.tests===suite.expected_tests&&counts.fail===suite.expected_failures&&counts.pass===suite.expected_tests-suite.expected_failures&&
  counts.cancelled===0&&counts.skipped===0&&counts.todo===0&&unchanged&&(child.stderr??'')==='';
const summary={status:passed?(mode==='red'?'expected_red':'passed'):'failed',exit_code:child.status,signal:child.signal,
  error:child.error?.message??null,counts,source_unchanged:unchanged,verified_file_count:before.length,
  artifacts:Object.fromEntries(['plan.json','before.json','after.json','stdout.tap','stderr.txt'].map(n=>[n,desc(join(directory,n))])),
  actual_model_calls:0,actual_probe_calls:0,real_prepare:false,execution_authority:false,
  R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
save(join(directory,'summary.json'),summary); console.log(JSON.stringify(summary));
process.exitCode=passed?0:1;
