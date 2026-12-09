// Read-only bridge to the frozen expectation implementation. No runner imports.
import { compareCheckpoint } from '../evaluation/expectations.mjs';

let input = '';
for await (const chunk of process.stdin) input += chunk;
const requests = JSON.parse(input);
if (!Array.isArray(requests)) throw new TypeError('An array of comparison requests is required');
const results = requests.map(({ replay_id, checkpoint, output }) => ({
  replay_id,
  report: compareCheckpoint({ checkpoint, output })
}));
process.stdout.write(JSON.stringify(results));
