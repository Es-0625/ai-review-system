import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
test('live entrypoint exists',()=>assert.equal(fs.existsSync(new URL('../index.mjs',import.meta.url)),true,'Required guarded live entrypoint missing'));
