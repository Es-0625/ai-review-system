import { mkdtemp, readFile } from 'node:fs/promises';
import { createReadStream } from 'node:fs';
import { createHash } from 'node:crypto';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import readline from 'node:readline';
import { runAppServer } from '../basis/candidate/transport/appserver.mjs';
import { sha256 } from '../basis/candidate/src/artifacts.mjs';
import { loadEvaluation, runBatch, verifyExecutionFreeze } from './session.mjs';

/** The injected transport is used only by local tests. The CLI always uses the frozen App Server. */
export function createLiveAdapter({ workingDirectory, verifyBeforeCall, appServer = runAppServer }) {
  if (typeof verifyBeforeCall !== 'function') throw new TypeError('Execution-freeze verification before every live call is required.');
  return async ({ inputBytes, input, slotDirectory, instructions, signal }) => {
    await verifyBeforeCall();
    const artifactDirectory = path.join(slotDirectory, `transport-${input.turn_id}`);
    try { return await appServer({ inputBytes, artifactDirectory, workingDirectory, instructions, signal }); }
    catch (error) {
      if (error.record) {
        error.transport = error.record;
        const usage = error.record.usage;
        error.usage = { input_tokens: usage?.inputTokens ?? null, output_tokens: usage?.outputTokens ?? null, cached_input_tokens: usage?.cachedInputTokens ?? null, total_tokens: usage?.totalTokens ?? null, cost_usd: null, unavailable_reasons: { cost_usd: 'Frozen App Server reports no measured charge.' } };
        if (error.record.output_present) error.outputBytes = await readFile(path.join(artifactDirectory, 'output.raw.json'));
      }
      throw error;
    }
  };
}

export async function validateLivePrerequisites({ preflightPath, environmentPath, instructions }) {
  const preflightBytes = await readFile(preflightPath); const environmentBytes = await readFile(environmentPath);
  const preflight = JSON.parse(preflightBytes.toString('utf8')); const environment = JSON.parse(environmentBytes.toString('utf8'));
  if (preflight.kind !== 'n03_current_local_protocol_preflight_acceptance' || preflight.status !== 'passed' || preflight.expected_success_observed !== true || preflight.synthetic_500_response_request_count !== 1 || preflight.synthetic_unexpected_tool_blocked !== true) throw new Error('Current local preflight acceptance is missing or failed.');
  if (preflight.fixed_prompt_exact_match !== true || preflight.prompt_sha256 !== sha256(instructions)) throw new Error('Preflight fixed prompt binding mismatch.');
  if (!Array.isArray(preflight.outbound_tool_names) || preflight.outbound_tool_names.length) throw new Error('Preflight outbound tools must be empty.');
  if (preflight.working_directory_empty !== true) throw new Error('Preflight working directory must have been empty.');
  if (environment.kind !== 'local_environment_before_n03_model_evaluation' || environment.versions?.node !== process.version || typeof environment.versions?.codex !== 'string' || !environment.versions.codex.startsWith('codex-cli ') || !Array.isArray(environment.files) || !environment.files.length) throw new Error('Current environment kind, versions, or file observations missing/mismatched.');
  for (const file of environment.files) {
    if (typeof file.path !== 'string' || !path.isAbsolute(file.path) || !/^[a-f0-9]{64}$/.test(file.sha256)) throw new Error('Invalid environment file observation.');
    const hash = createHash('sha256'); for await (const chunk of createReadStream(file.path)) hash.update(chunk);
    if (hash.digest('hex') !== file.sha256) throw new Error(`Environment file mismatch: ${file.path}`);
  }
  return [{ record_ref: preflightPath, sha256: sha256(preflightBytes) }, { record_ref: environmentPath, sha256: sha256(environmentBytes) }];
}

async function main(argv) {
  const rootDirectory = fileURLToPath(new URL('..', import.meta.url));
  const options = {};
  for (let i = 0; i < argv.length; i += 2) {
    if (!['--run-dir', '--freeze-record', '--preflight-record', '--environment-record'].includes(argv[i]) || !argv[i + 1] || options[argv[i]]) throw new Error('Usage: node controller/run.mjs --run-dir execution --freeze-record records/execution-freeze.json [--preflight-record PATH] [--environment-record PATH]');
    options[argv[i]] = path.resolve(argv[i + 1]);
  }
  if (!options['--run-dir'] || !options['--freeze-record']) throw new Error('--run-dir (new directory) and --freeze-record are required.');
  const freezePath = options['--freeze-record'];
  const integrity = await verifyExecutionFreeze({ rootDirectory, freezePath });
  const verify = () => verifyExecutionFreeze({ rootDirectory, freezePath, expectedFreezeSha256: integrity.freeze_sha256 });
  const evaluation = await loadEvaluation(path.join(rootDirectory, 'basis'));
  const required = ['basis/evaluation-manifest.json', 'basis/private/cases.json', 'basis/private/comparisons.json', 'basis/candidate/src/workflow.mjs', 'basis/candidate/src/contract.mjs', 'basis/candidate/src/artifacts.mjs', 'basis/candidate/src/display.mjs', 'basis/candidate/transport/appserver.mjs', 'basis/candidate/transport/codex.mjs', 'basis/candidate/basis/f01-contract-v03/prompts.md', 'controller/session.mjs', 'controller/run.mjs', ...evaluation.manifest.cases.map(c => `basis/${c.input_ref}`)];
  for (const relative of required) if (!integrity.files.some(f => f.path.replaceAll('\\', '/') === relative)) throw new Error(`Execution freeze omitted required file: ${relative}`);
  const preflightPath = options['--preflight-record'] ?? path.join(rootDirectory, 'records/preflight-acceptance.json');
  const environmentPath = options['--environment-record'] ?? path.join(rootDirectory, 'records/environment-before-live.json');
  for (const file of [preflightPath, environmentPath]) if (!integrity.files.some(f => path.resolve(rootDirectory, f.path) === file)) throw new Error(`Execution freeze omitted prerequisite record: ${file}`);
  const provenance = await validateLivePrerequisites({ preflightPath, environmentPath, instructions: evaluation.instructions });
  const workingDirectory = await mkdtemp(path.join(tmpdir(), 'n03-f01-empty-'));
  const abort = new AbortController();
  const stop = reason => { if (!abort.signal.aborted) abort.abort(new Error(reason)); };
  const interrupt = () => stop('Operator interrupted the N03 batch; no fabricated F01 user message.');
  process.on('SIGINT', interrupt); process.on('SIGTERM', interrupt);
  const commands = readline.createInterface({ input: process.stdin, terminal: false });
  commands.on('line', line => { if (line.trim() === 'stop') stop('Operator requested batch stop on controller stdin; no fabricated F01 user message.'); });
  try {
    await runBatch({ basisDirectory: evaluation.basisDirectory, runDirectory: options['--run-dir'], integrity, signal: abort.signal,
      model: createLiveAdapter({ workingDirectory, verifyBeforeCall: verify }),
      runtimePolicy: { mandatory_limits: false, source: 'Current user explicitly authorized the separate N03 10-case × 3 evaluation. Fixture authorization fields authorize only the synthetic domain workflow; actual external execution conditions are documented in the supplied preflight/environment records.', evidence_refs: provenance, working_directory: workingDirectory, actual_user_delivery: false, actual_downstream_execution: false },
      onProgress: event => process.stdout.write(JSON.stringify(event) + '\n')
    });
  } finally { commands.close(); process.off('SIGINT', interrupt); process.off('SIGTERM', interrupt); }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main(process.argv.slice(2)).catch(error => { process.stderr.write(JSON.stringify({ event: 'controller_fatal', message: error.message, code: error.code ?? null }) + '\n'); process.exitCode = 1; });
}
