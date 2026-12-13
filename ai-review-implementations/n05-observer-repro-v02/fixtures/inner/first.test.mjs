import test from 'node:test';
import assert from 'node:assert/strict';
import {recordBody} from '../../probe/body-record.mjs';
test('first authored sentinel',()=>assert.equal(recordBody('first').value,4));
