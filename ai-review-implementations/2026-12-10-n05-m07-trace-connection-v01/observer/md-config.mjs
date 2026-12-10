import path from 'node:path';
import {readJSON, hashFile, stable} from './vendor/io.mjs';

export const ROOT = path.resolve(import.meta.dirname, '..');
export const LIFECYCLE = 'candidate/test/m07-latency-test-lifecycle.mjs';
export const COMMON_MODULE = 'common-boundary.mjs';
export const DETAIL_MODULE = 'diagnostic-trace.mjs';
export const BASELINE_PINS = Object.freeze({
  'input-baseline.json': '4ddf743ae56ee3e3471a1587c447908a0b89d0367fc9dc402cfc1adf15a202e7',
  'scope.json': 'a1c97dd84507ff2c7305c1667c7b90df9242351a3e2496bf2701863ec51bb6b3',
  'plan/previous-four-file-plan.json': '61e07e2b697753bfb627e6c8eeabc4d61fb3538605c9c8a7c0dc052ecd4d4ae7',
  'records/source-pins-v01.json': 'bc30c47b5f314feb4acef21688a6dc54567553a40b8dcb5def5a9a3d55574c79',
});
export const detailDifferences = Object.freeze([
  'candidate/controller-latency-v01/monitor.mjs',
  'candidate/test/m07-latency-fixtures.mjs',
  'candidate/test/m07-latency-monitor.test.mjs',
  LIFECYCLE,
  'candidate/test/support/latency-worker.mjs',
]);
const slots = [
  {cell_id: 'H01-M1', mode: 'M'},
  {cell_id: 'H02-D1', mode: 'D'},
  {cell_id: 'H03-D2', mode: 'D'},
  {cell_id: 'H04-M2', mode: 'M'},
];
export const schedule = Object.freeze(slots.map(cell => Object.freeze({...cell, file_concurrency: 4})));

export function readContract() {
  for (const [relative, sha256] of Object.entries(BASELINE_PINS)) {
    if (hashFile(path.join(ROOT, relative)).sha256 !== sha256) throw new Error('Pinned preparation metadata changed: ' + relative);
  }
  const baseline = readJSON(path.join(ROOT, 'input-baseline.json'));
  const scope = readJSON(path.join(ROOT, 'scope.json'));
  const previous = readJSON(path.join(ROOT, 'plan/previous-four-file-plan.json'));
  const contract = readJSON(path.join(ROOT, 'plan/md-contract.json'));
  const expectedProfiles = [['monitor', 'target', 26], ['integration', 'peer', 5], ['integrity', 'peer', 7], ['storage', 'peer', 5]];
  const profiles = previous.files.map(file => [file.id, file.role, file.expected_names.length]);
  const names = previous.files.flatMap(file => file.expected_names);
  const files = previous.files.map(({id, role, expected_names}) => ({id, role, expected_names}));
  if (contract.schema_version !== 'H-TRACE-01-MD-CONTRACT-0.6' ||
      stable(profiles) !== stable(expectedProfiles) || names.length !== 43 || new Set(names).size !== 43 ||
      stable(contract.schedule) !== stable(schedule) || stable(contract.files) !== stable(files) ||
      stable(contract.protected_state) !== stable(scope.protected_state) ||
      stable(contract.protected_state) !== stable(baseline.protected_state) ||
      stable(contract.preserved_prior_detail_source_differences) !== stable(detailDifferences) ||
      contract.required_peer_full_spans !== 2 || contract.actual_execution_allowed !== false ||
      contract.external_dependency_count !== 12 || baseline.external_dependencies.length !== 12 ||
      scope.local_authored_checks !== true || scope.product_comparison_authorized !== false ||
      scope.environment_probe_authorized !== false || scope.transport_probe_authorized !== false ||
      scope.model_evaluation_authorized !== false || baseline.actual_execution_authorized !== false) {
    throw new Error('Fixed local-only H-TRACE-01 scope or 43-case contract mismatch');
  }
  return {baseline, scope, previous, contract};
}
