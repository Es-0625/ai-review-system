import {readFileSync} from 'node:fs';
import {join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {dependencyClosure, POLICY_READ_DEPENDENCIES} from '../d07-meaning-policy-v05/bindings.mjs';
import {IMPLEMENTATION_FILES as POLICY_FILES} from '../d07-meaning-policy-v05/run-local-checks.mjs';

const home = fileURLToPath(new URL('./', import.meta.url));
const workspace = resolve(home, '../../../../..'), policyHome = resolve(home, '../d07-meaning-policy-v05');
export const POLICY_PROOF_DIRECTORY = resolve(policyHome, 'local-checks/proof-001');
const read = file => JSON.parse(readFileSync(file, 'utf8'));

/** Explicit read edges supplement recursive import/literal-URL discovery.
 * Previous generated runs are preservation evidence, never a runtime sweep.
 */
export function runtimeDependencyPaths() {
  const approval = resolve(workspace, 'ai-review-runs/m1-completion-v01/d07-u04-confirmation-v01');
  const scope = read(join(approval, 'scoped-expectations.json'));
  const proof = read(join(POLICY_PROOF_DIRECTORY, 'evidence-manifest.json'));
  const policySources = read(join(policyHome, 'source-pins.json'));
  const files = dependencyClosure(['driver.mjs', 'run-local-checks.mjs', 'dependency-bindings.mjs', 'proof-tools.mjs',
    'tests/driver.test.mjs', 'tests/scope-bindings.test.mjs'].map(x => join(home, x)), [
    ...POLICY_READ_DEPENDENCIES.map(x => resolve(policyHome, x)),
    ...POLICY_FILES.map(x => resolve(policyHome, x)),
    ...policySources.files.map(x => resolve(workspace, x.path)),
    ...proof.files.map(x => resolve(POLICY_PROOF_DIRECTORY, x.path)),
    join(POLICY_PROOF_DIRECTORY, 'evidence-manifest.json'),
    resolve(home, '../d07-runtime-observation-v01/selection.json'),
    resolve(home, '../d07-meaning-driver-v05/local-checks/proof-001/stdout.tap'),
    ...['confirmation.json', 'scoped-expectations.json', 'meaning-repeat-subjects.json', 'preservation.json', 'captured-user-message.md'].map(x => join(approval, x)),
    ...scope.rows.flatMap(row => Object.values(row.source_refs).map(x => resolve(workspace, x.path))),
  ]);
  return files.filter(file => !file.startsWith(home));
}
