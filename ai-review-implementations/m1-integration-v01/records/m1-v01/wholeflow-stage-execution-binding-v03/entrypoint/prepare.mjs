import assert from 'node:assert/strict';import {parse,prepareRun,B} from '../binding.mjs';import path from 'node:path';
assert.equal(process.argv.length,2);console.log(JSON.stringify(prepareRun({localProofRef:parse(path.join(B,'local-proof/summary.json')).proof})));
