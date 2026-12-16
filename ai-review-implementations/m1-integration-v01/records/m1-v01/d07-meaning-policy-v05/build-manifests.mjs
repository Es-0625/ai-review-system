// One-time inventory generation for this new version. Never runs old suites or models.
import {readFileSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {resolve, relative} from 'node:path';
import {fileURLToPath} from 'node:url';
import {dependencyClosure, POLICY_READ_DEPENDENCIES, BOUNDARY_READ_DEPENDENCIES} from './bindings.mjs';
const home = fileURLToPath(new URL('./', import.meta.url)), workspace = resolve(home, '../../../../..');
const approval = resolve(workspace, 'ai-review-runs/m1-completion-v01/d07-u04-confirmation-v01');
const readJSON = file => JSON.parse(readFileSync(file, 'utf8'));
const scope = readJSON(resolve(approval, 'scoped-expectations.json'));
const files = dependencyClosure(['index.mjs', 'checker.mjs', 'baseline-contract.mjs', 'materialize.mjs', 'run-local-checks.mjs', 'proof-tools.mjs',
  'tests/policy.test.mjs', 'tests/checker.test.mjs', 'tests/runner-v02.test.mjs', 'tests/applicability.test.mjs', 'tests/model-view.test.mjs'].map(x => resolve(home, x)), [
  ...POLICY_READ_DEPENDENCIES.map(x => resolve(home, x)),
  ...BOUNDARY_READ_DEPENDENCIES.map(x => resolve(home, x)),
  resolve(home, '../d07-meaning-policy-v04/local-checks/proof-001/stdout.tap'),
  ...['confirmation.json', 'scoped-expectations.json', 'meaning-repeat-subjects.json', 'preservation.json', 'captured-user-message.md'].map(x => resolve(approval, x)),
  ...scope.rows.flatMap(row => Object.values(row.source_refs).map(x => resolve(workspace, x.path))),
]);
const refs = files.filter(x => !x.startsWith(home)).map(file => {const b = readFileSync(file);return {path: relative(workspace, file).replaceAll('\\', '/'), sha256: createHash('sha256').update(b).digest('hex'), bytes: b.length};});
writeFileSync(resolve(home, 'source-pins.json'), JSON.stringify({schema_version: 'D07-POLICY-SOURCE-PINS-0.2',
  inventory_basis: 'recursive_static_imports_literal_URL_reads_explicit_prompt_and_exact_approval_source_reads', files: refs}, null, 2) + '\n', {flag: 'wx'});
console.log(JSON.stringify({source_files: refs.length, actual_new_model_calls: 0}));
