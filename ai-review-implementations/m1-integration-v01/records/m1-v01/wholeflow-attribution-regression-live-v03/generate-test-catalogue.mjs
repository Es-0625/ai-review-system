import fs from 'node:fs';
import {bytes,descriptor} from './core.mjs';
import {deriveTestCatalogue,TEST_CATALOGUE_FILE} from './test-catalogue.mjs';
const catalogue=await deriveTestCatalogue();
fs.writeFileSync(TEST_CATALOGUE_FILE,bytes(catalogue));
process.stdout.write(JSON.stringify({catalogue:descriptor(TEST_CATALOGUE_FILE),files:catalogue.files.length,tests:catalogue.total_tests,callbacks_executed:0,forbidden_attempts:globalThis.localForbiddenAttempts})+'\n');
