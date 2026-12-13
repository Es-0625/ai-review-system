import test from 'node:test';
import assert from 'node:assert/strict';
import {recordBody} from '../../probe/body-record.mjs';
test('second authored sentinel',()=>assert.equal(recordBody('second').value,4));
