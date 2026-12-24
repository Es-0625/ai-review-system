import assert from 'node:assert/strict';import {bindPrepared} from '../binding.mjs';
assert.equal(process.argv.length,2);console.log(JSON.stringify(bindPrepared()));
