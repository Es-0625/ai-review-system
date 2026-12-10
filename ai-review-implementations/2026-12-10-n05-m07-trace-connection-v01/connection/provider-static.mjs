import fs from 'node:fs';
import {ROOT} from '../observer/md-config.mjs';
import {hashFile, safeResolve, stable} from '../observer/vendor/io.mjs';

const targetReview = [
  ['test/m07-latency-monitor.test.mjs', ['monitorFixture', 'm.dispose()'], 'The target uses a local monitor fixture and verifier Workers.'],
  ['test/m07-latency-fixtures.mjs', ["executionMode:'simulation'", "throw new Error('Fixture transport not provided')"], 'The default monitor fixture supplies simulation and a throwing transport.'],
];
const peerReview = [
  ['test/m07-latency-fixtures.mjs', ["executionMode:'simulation'", "throw new Error('Fixture transport not provided')"], 'Peer default transport throws without a supplied local fixture.'],
  ['test/m07-latency-integration.test.mjs', ["executionMode:'simulation'", 'runner:async args=>', 'actual_model_calls,0'], 'Integration uses authored local bytes and checks refusal of a live request.'],
  ['test/m07-latency-integrity.test.mjs', ['isolatedLiveFixture()', 'authored abort-resolved fixture, not a model response'], 'Integrity uses an authored Promise and a private copied graph.'],
  ['test/m07-latency-storage.test.mjs', ["executionMode:'simulation'", 'runner:async args=>'], 'Storage supplies local runners and checks local preparation.'],
  ['test/m07-latency-isolated-fixtures.mjs', ['runSyntheticProbe as runIsolatedAppServer', 'Synthetic executable bytes', 'synthetic-boundary-graph'], 'The live-shaped fixture substitutes the external probe with authored data.'],
  ['test/support/latency-probe-response.mjs', ['export async function runSyntheticProbe', 'authored_synthetic_latency_fixture_not_authority'], 'Probe-shaped responses and counters come from authored records.'],
  ['transport-latency-v01/n05.mjs', ["executionMode==='simulation'", 'Simulation requires an explicit local runner', "executionMode==='live')requireLiveScope()"], 'Simulation requires a supplied runner and the live branch checks the frozen scope.'],
  ['transport-latency-v01/scope.mjs', ['export function requireLiveScope(){throw', 'LIVE_SCOPE_NOT_ENABLED'], 'The selected live scope throws before external use.'],
  ['controller-latency-v01/runner.mjs', ["options.executionMode==='simulation'?options.transportFactory", "if(pre.record.status!=='passed')"], 'The runner chooses the authored factory only after preparation.'],
  ['transport/runtime.mjs', ['export async function verifyRuntimeSelection', 'export async function withIsolatedHome'], 'Imported runtime functions do not establish that network-capable branches are invoked.'],
];

export function inspectProviderSources(expected) {
  const byPath = new Map(expected.map(pin => [pin.path, pin]));
  const issues = [], source_files = [];
  for (const [input, checks] of [['00-M', targetReview], ['00-D', targetReview], ['10-peers', peerReview]]) {
    for (const [file, markers, reason] of checks) {
      const relative = `inputs/${input}/candidate/${file}`;
      try {
        const filename = safeResolve(ROOT, relative);
        const pin = {path: relative, ...hashFile(filename)};
        const source = fs.readFileSync(filename, 'utf8');
        const missing = markers.filter(marker => !source.includes(marker));
        if (missing.length || stable(pin) !== stable(byPath.get(relative))) {
          issues.push({code: 'PROVIDER_STATIC_SOURCE_CHANGED', path: relative, missing});
        }
        source_files.push({...pin, reason, reviewed_markers: markers});
      } catch (error) { issues.push({code: 'PROVIDER_STATIC_SOURCE_UNAVAILABLE', path: relative, message: error.message}); }
    }
  }
  const inferred = issues.length === 0 ? 0 : null;
  return {
    complete: issues.length === 0, issues, source_files, method: 'reviewed_pinned_source_control_flow',
    provider_calls_inferred: inferred, model_calls_inferred: inferred, external_transport_calls_inferred: inferred,
    provider_calls_observed: null, model_calls_observed: null, external_transport_calls_observed: null,
    network_observation_performed: false,
  };
}
