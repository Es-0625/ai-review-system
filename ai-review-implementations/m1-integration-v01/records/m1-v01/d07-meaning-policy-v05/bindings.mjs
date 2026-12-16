import {readFileSync, statSync, existsSync} from 'node:fs';
import {resolve, dirname} from 'node:path';

/** Inventory of static local ESM imports, literal URL reads, and explicit
 * nonliteral read dependencies. This inventories files, not natural language.
 * Dynamic runtime receipts/executable/auth are separately checked by transport.
 */
export function dependencyClosure(entries, readDependencies = []) {
  const files = new Set();
  function visit(file) {
    file = resolve(file);
    if (files.has(file)) return;
    if (!statSync(file).isFile()) throw new Error('Dependency is not a file: ' + file);
    files.add(file);
    if (!file.endsWith('.mjs')) return;
    const code = readFileSync(file, 'utf8');
    for (const match of code.matchAll(/(?:\bfrom\s+|\bimport\s*\(|new URL\s*\()\s*['"]([^'"]+)['"]/g)) {
      if (!match[1].startsWith('.')) continue;
      const target = resolve(dirname(file), match[1]);
      if (!existsSync(target)) throw new Error('Missing literal import/read dependency: ' + target);
      if (statSync(target).isFile()) visit(target);
    }
  }
  [...entries, ...readDependencies].forEach(visit);
  return [...files].sort((a, b) => a.localeCompare(b));
}

export const MATERIAL_NAMES = Object.freeze(['classification-policy.txt', 'meaning-comparison.txt', 'meaning-rubric.txt',
  'shared-instructions.txt', 'meaning-output-schema.json', 'baseline-instructions.txt', 'baseline-output-schema.json']);

export const POLICY_READ_DEPENDENCIES = Object.freeze([
  '../general-m07-candidate-proposal-v02/plan/prompts/meaning-comparison.txt',
  '../general-m07-candidate-proposal-v02/plan/prompts/meaning-rubric.txt',
  '../general-m07-candidate-proposal-v02/plan/prompts/meaning-output-schema.json',
  '../wholeflow-baseline-meaning-proposal-v03/prompt.txt',
]);

// Read-only boundary evidence, checker-side only; never used to build model input.
export const BOUNDARY_READ_DEPENDENCIES = Object.freeze([
  '../../../../../ai-review-runs/m1-completion-v01/future-comparison-general-aa-confirmation-v01/confirmation.json',
  '../../../../../ai-review-runs/m1-completion-v01/future-comparison-general-aa-confirmation-v01/captured-user-message.md',
  '../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v04/future-comparison-scope-decision-v01.md',
  '../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v04/future-proposal-explicitness-decision-v01.md',
  '../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v04/requirement-basis-variation-v01.md',
  '../../../../../ai-review-runs/m1-completion-v01/m1-completion-continuation-v04/result-v01.md',
  '../../../../../ai-review-runs/m1-completion-v01/d07-user-confirmation-v01/confirmation.json',
  '../../../../../ai-review-runs/m1-completion-v01/d07-user-confirmation-v01/scoped-expectations.json',
  '../../../../../ai-review-runs/m1-completion-v01/d07-user-confirmation-v01/captured-user-message.md',
  '../../../../../ai-review-runs/m1-completion-v01/s08-user-confirmation-v01.md',
  '../../../../../ai-review-runs/m1-completion-v01/s08-user-confirmation-v01.json',
  '../../../../../ai-review-runs/m1-completion-v01/pending-s08-meaning-review-v02.md',
  '../../../../../ai-review-runs/m1-completion-v01/pending-s08-meaning-review-v02.json',
  '../../../reference/d11/D11-R1-B/output.json',
  '../../../reference/d11/D11-R2-B/output.json',
  '../../../reference/d11/D11-R1-C/output.json',
  '../../../reference/d11/D11-R2-C/output.json',
  '../../../reference/d11/D11-R3-C/output.json',
  '../../../reference/d11/D11-R3-B/output.json',
]);
