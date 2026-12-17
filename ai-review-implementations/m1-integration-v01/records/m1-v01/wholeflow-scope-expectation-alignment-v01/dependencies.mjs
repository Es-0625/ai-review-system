// Bounded source/preservation inventory. Never walks directories or a transitive descriptor graph.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {join, resolve, dirname, extname} from 'node:path';
import {readPath, readArtifact} from '../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
export const here = import.meta.dirname, r = resolve(here, '..'), workspace = resolve(r, '../../../..');
export const roots = [workspace], p = join(workspace, 'ai-review-runs/m1-completion-v01');
export const c10 = join(p, 'm1-completion-continuation-v10');
export const desc = file => readPath(file, {roots}).descriptor;
export const decoded = ref => JSON.parse(readArtifact(ref, {roots}));
export const read = file => JSON.parse(fs.readFileSync(file));
export const save = (file, value) => fs.writeFileSync(file, JSON.stringify(value, null, 2) + '\n', {flag: 'wx'});

export function boundedDependencies() {
  const files = new Map(), code = new Set();
  function add(file) { const ref = typeof file === 'string' ? desc(file) : file; readArtifact(ref, {roots}); files.set(ref.record_ref, ref); return ref; }
  function imports(file) {
    file = resolve(file); if (code.has(file)) return; code.add(file); add(file);
    assert.ok(code.size < 256, 'Bounded import closure exceeded');
    const text = fs.readFileSync(file, 'utf8');
    for (const match of text.matchAll(/(?:\bfrom\s*|\bimport\s*)['"](\.[^'"]+)['"]/g)) {
      const target = resolve(dirname(file), match[1]);
      if (['.mjs', '.js'].includes(extname(target))) imports(target); else add(target);
    }
    for (const match of text.matchAll(/new URL\(['"](\.[^'"]+)['"]\s*,\s*import\.meta\.url\)/g)) add(resolve(dirname(file), match[1]));
  }
  const base = add(join(r, 'wholeflow-input-contract-v04/records/000002-input-contract-candidate.json'));
  const summary = add(join(r, 'wholeflow-input-contract-v04/summary.json'));
  const plan = decoded(base), oldSummary = decoded(summary);
  for (const c of plan.cases) { add(c.data); if(c.equivalence_confirmation) { add(c.equivalence_confirmation); add(decoded(c.equivalence_confirmation).user_message); } }
  for (const entry of oldSummary.derivation.original_confirmation_refs) { add(entry.confirmation); add(decoded(entry.confirmation).user_message); }
  add(oldSummary.derivation.source_summary); add(oldSummary.derivation.source_plan); add(oldSummary.derivation.validation);
  const prior = decoded(add(join(r, 'wholeflow-d02-expectation-alignment-v02/alignment-metadata.json')));
  for (const item of Object.values(prior.cases)) { add(item.original); add(item.next); }
  for (const key of ['old_plan', 'next_plan', 'old_input_summary', 'input_summary', 'P02_continuity', 'rules', 'plan_amendment', 'historical_scoped_confirmation', 'historical_raw_output', 'historical_driver_summary', 'historical_report']) add(prior[key]);
  for (const key of ['result', 'focused_proof', 'original_red_proof']) add(prior.previous_version[key]);
  for (const ref of Object.values(prior.previous_version.cases)) add(ref);
  // The old gate dereferences all four original confirmation messages, and its v04 validation inspector.
  for (const item of prior.original_confirmations) { add(item.confirmation); add(decoded(item.confirmation).user_message); }
  add(decoded(oldSummary.derivation.validation).inspector);
  for (const name of ['scope-expectation-plan-v01.md', 'wiring-proof-context-supplement-v01.md',
    'd10-scope-confirmation-v01.json', 'd11-evidence-confirmation-v01.json', 'observation-policy-confirmation-v01.json']) add(join(c10, name));
  add(join(r, 'wholeflow-baseline-contract-actual-v03/execution/D10-R1-candidate/transports/role-0001-f01_generation/output.raw.json'));
  const driver = decoded(add(join(r, 'wholeflow-baseline-contract-actual-v03/driver-summary.json')));
  add(driver.report.json); add(driver.report.markdown);
  for (const module of ['wholeflow-d02-expectation-alignment-v02/alignment-boundary.mjs',
    'wholeflow-controller-proposal-v10/preflight.mjs', 'wholeflow-report-proposal-v04/expectations.mjs',
    'wholeflow-f01-session-proposal-v04/session.mjs', 'wholeflow-f01-meaning-proposal-v03/validator.mjs']) imports(join(r, module));
  return {schema_version: 'M1-SCOPE-BOUNDED-DEPENDENCIES-0.1',
    method: '26 named v04 cases, four original confirmations plus current P02 continuity and user messages; exact old gate reads; static relative imports and literal new-URL assets of five named read-only entrypoints; named rules/raw/driver/report/authority documents. No recursive directory or arbitrary descriptor walk.',
    base_plan: base, files: [...files.values()].sort((a,b) => a.record_ref.localeCompare(b.record_ref)),
    file_count: files.size, static_module_count: code.size, original_confirmation_count: 4,
    exclusions: ['No 64,336-file preservation scan', 'No whole workspace or historical execution revalidation', 'No actual prepare, model, auth, transport, probe or execute'],
    actual_model_calls: 0, actual_probe_calls: 0, real_prepare: false};
}
