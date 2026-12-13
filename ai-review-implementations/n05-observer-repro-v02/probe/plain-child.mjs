import assert from 'node:assert/strict';
import {recordBody} from './body-record.mjs';
assert.equal(recordBody('plain').value,4);
