import assert from 'node:assert/strict';import {evaluatePrepared} from '../binding.mjs';
assert.equal(process.argv.length,2);const abort=new AbortController();process.once('SIGINT',()=>abort.abort(new Error('User interrupted')));
console.log(JSON.stringify(await evaluatePrepared({signal:abort.signal})));
