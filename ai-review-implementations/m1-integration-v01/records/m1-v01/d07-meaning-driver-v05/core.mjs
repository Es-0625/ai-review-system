import {readFileSync, writeFileSync, mkdirSync, lstatSync, realpathSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {resolve, dirname, join, relative, isAbsolute, basename} from 'node:path';
import {fileURLToPath} from 'node:url';
import {strictParse} from '../general-m07-candidate-proposal-v02/candidate/src/contracts.mjs';
import {redactDiagnosticText} from '../general-m07-candidate-proposal-v02/candidate/transport/codex.mjs';
import {runtimeDependencyPaths} from './dependency-bindings.mjs';

export {strictParse};
export const HOME = fileURLToPath(new URL('./', import.meta.url));
export const WORKSPACE = resolve(HOME, '../../../../..');
export const RECORDS = dirname(HOME.replace(/[\\/]$/, ''));
export const VERSION = 'D07-MEANING-DRIVER-0.5';
export const AUTHORIZATION_QUOTE = '1차목표까지 진행하자';
export const LIMITS = Object.freeze({user_final: 'not_run', approval_expanded: false, R3_B: 'undetermined', M1_complete: false,
  new_judge_output_is_user_confirmed: false, whole_m07_approved: false, automatic_full_156_start: false});
export const IMPLEMENTATION_FILES = Object.freeze(['core.mjs', 'prepare.mjs', 'receipts.mjs', 'execution.mjs', 'driver.mjs',
  'simulation.mjs', 'checks.mjs', 'dependency-bindings.mjs', 'build-manifests.mjs', 'run-local-checks.mjs', 'proof-tools.mjs', 'fixed-suite-plan.json', 'tests/driver.test.mjs', 'tests/scope-bindings.test.mjs', 'source-pins.json', 'preservation-before.json', 'README.md', 'boundary-review.md']);
export const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
export const jsonBytes = value => Buffer.from(JSON.stringify(value, null, 2) + '\n');
export const now = () => new Date().toISOString();
export const readJSON = file => strictParse(readFileSync(file));
export function fail(message, code = 'BINDING_INVALID') { const error = new Error(message); error.code = code; throw error; }
export function need(condition, message, code) { if (!condition) fail(message, code); }
export function exactKeys(args, allowed) { need(args && typeof args === 'object' && !Array.isArray(args), 'Arguments must be an object'); for (const k of Object.keys(args)) need(allowed.includes(k), `Unexpected argument ${k}`); }
export function errorInfo(error) { return {code: error?.code ?? 'DRIVER_ERROR', message: redactDiagnosticText(error?.message ?? String(error))}; }
export const inside = (file, root) => { const r = relative(resolve(root), resolve(file)); return r === '' || (!r.startsWith('..') && !isAbsolute(r)); };
export function descriptor(file) {
  const target = realpathSync(file); need(lstatSync(target).isFile(), 'Artifact must be a regular file');
  const bytes = readFileSync(target); return {record_ref: resolve(target), sha256: sha256(bytes), bytes: bytes.length};
}
export function readRef(ref, root = WORKSPACE) {
  need(ref && typeof ref.record_ref === 'string' && /^[a-f0-9]{64}$/.test(ref.sha256 ?? '') && Number.isSafeInteger(ref.bytes) && ref.bytes >= 0, 'Invalid artifact receipt');
  const target = realpathSync(ref.record_ref);
  need(inside(target, realpathSync(root)), 'Artifact receipt outside declared root');
  const bytes = readFileSync(target);
  need(bytes.length === ref.bytes && sha256(bytes) === ref.sha256, `Artifact hash binding changed: ${ref.record_ref}`);
  return bytes;
}
export function writeNew(file, value, raw = false) {
  need(inside(file, HOME), 'Write outside isolated driver folder');
  const bytes = raw ? Buffer.from(value) : jsonBytes(value);
  writeFileSync(file, bytes, {flag: 'wx'}); return {record_ref: resolve(file), sha256: sha256(bytes), bytes: bytes.length};
}
export function claim(parent, name) {
  need(inside(parent, HOME), 'Destination outside isolated driver folder');
  need(typeof name === 'string' && /^[A-Za-z0-9][A-Za-z0-9._-]*$/.test(name), 'A single safe new destination name is required');
  const target = join(parent, name);
  try { lstatSync(target); fail('Record destination already exists; no retry, resume, or overwrite is allowed', 'DESTINATION_EXISTS'); }
  catch (e) { if (e.code !== 'ENOENT') throw e; }
  mkdirSync(parent, {recursive: true});
  need(!lstatSync(parent).isSymbolicLink() && inside(realpathSync(parent), realpathSync(HOME)), 'Destination parent is not an owned real directory');
  mkdirSync(target); return target;
}
export function runPath(value) {
  need(typeof value === 'string', 'Explicit run directory required');
  const dir = resolve(HOME, value); need(dirname(dir) === resolve(HOME, 'runs') && /^[A-Za-z0-9][A-Za-z0-9._-]*$/.test(basename(dir)), 'Run must be a direct child of this driver runs directory');
  need(realpathSync(dir) === dir && !lstatSync(dir).isSymbolicLink(), 'Run directory alias is forbidden'); return dir;
}
export function inspectRefs(refs) { for (const ref of refs) readRef(ref); return {status: 'passed', files_checked: refs.length}; }
export function inspectSourcePins(pins) {
  need(Array.isArray(pins?.files), 'Missing pinned source inventory');
  const actual = pins.files.map(r => r.record_ref).sort((a, b) => a.localeCompare(b));
  const required = runtimeDependencyPaths();
  need(new Set(actual).size === actual.length && JSON.stringify(actual) === JSON.stringify(required), 'Missing or extra runtime source dependency; exact closure must be bound');
  inspectRefs(pins.files); return pins;
}
export function sourcePins() { return inspectSourcePins(readJSON(join(HOME, 'source-pins.json'))); }
export function implementationSnapshot() { return IMPLEMENTATION_FILES.map(f => descriptor(join(HOME, f))); }
export function uniqueRefs(refs) { const map = new Map(); for (const r of refs) { const old = map.get(r.record_ref); need(!old || old.sha256 === r.sha256, 'Conflicting source bindings'); map.set(r.record_ref, r); } return [...map.values()].sort((a, b) => a.record_ref.localeCompare(b.record_ref)); }
