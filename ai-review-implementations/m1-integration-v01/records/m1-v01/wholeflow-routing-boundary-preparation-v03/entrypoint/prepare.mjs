import assert from 'node:assert/strict';
import {prepareReview} from '../preparation.mjs';
assert.equal(process.argv.length,2,'Fixed preparation entrypoint accepts no overrides');
console.log(JSON.stringify(prepareReview()));
