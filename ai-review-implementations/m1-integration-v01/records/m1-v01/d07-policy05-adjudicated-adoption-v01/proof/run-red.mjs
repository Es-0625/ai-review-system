import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
const here = import.meta.dirname;
const child = spawnSync(process.execPath, ['--test', '--test-reporter=tap', new URL('../tests/red.test.mjs', import.meta.url).pathname.replace(/^\/(.:)/, '$1')], {encoding:'utf8'});
fs.writeFileSync(here + '/red.stdout.tap', child.stdout, {flag:'wx'});
fs.writeFileSync(here + '/red.stderr.txt', child.stderr, {flag:'wx'});
fs.writeFileSync(here + '/red.exit.json', JSON.stringify({purpose:'preimplementation TDD red; not final proof',exit_code:child.status,signal:child.signal,error:child.error?.message??null,actual_model_calls:0},null,2)+'\n',{flag:'wx'});
console.log(child.stdout);
console.log(JSON.stringify({exit_code:child.status}));
