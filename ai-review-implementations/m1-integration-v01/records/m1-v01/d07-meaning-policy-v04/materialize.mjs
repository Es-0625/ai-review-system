import {readFileSync, writeFileSync, mkdirSync, existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {join, resolve} from 'node:path';
import {POLICY_VERSION, commonPolicyText, commonInstructions, outputSchema, candidateComparisonPrompt, meaningRubric, baselineInstructions, baselineOutputSchema} from './index.mjs';

const json = value => JSON.stringify(value, null, 2) + '\n';
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
export function materializedContent() {
  return {
    'classification-policy.txt': commonPolicyText + '\n',
    'meaning-comparison.txt': candidateComparisonPrompt,
    'meaning-rubric.txt': meaningRubric,
    'shared-instructions.txt': commonInstructions,
    'meaning-output-schema.json': json(outputSchema),
    'baseline-instructions.txt': baselineInstructions,
    'baseline-output-schema.json': json(baselineOutputSchema),
  };
}
export function materialize() {
  const directory = fileURLToPath(new URL('./materials/', import.meta.url));
  mkdirSync(directory, {recursive: true});
  const files = [];
  for (const [name, text] of Object.entries(materializedContent())) {
    const bytes = Buffer.from(text, 'utf8'), path = join(directory, name);
    if (existsSync(path)) {
      if (!readFileSync(path).equals(bytes)) throw new Error(`Materialized ${name} differs; create a separate version instead of overwriting.`);
    } else writeFileSync(path, bytes, {flag: 'wx'});
    files.push({path: 'materials/' + name, bytes: bytes.length, sha256: hash(bytes)});
  }
  const manifest = {schema_version: 'D07-POLICY-MATERIALS-0.1', policy_version: POLICY_VERSION, files,
    schema_constraints_changed: false, approved_answers_in_materials: false,
    actual_new_model_calls: 0, user_final: 'not_run', approval_expanded: false, R3_B: 'undetermined', M1_complete: false};
  const path = fileURLToPath(new URL('./materialized-manifest.json', import.meta.url));
  const bytes = Buffer.from(json(manifest));
  if (existsSync(path)) {
    if (!readFileSync(path).equals(bytes)) throw new Error('Materialized manifest changed; refusing overwrite.');
  } else writeFileSync(path, bytes, {flag: 'wx'});
  return manifest;
}
if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) console.log(JSON.stringify(materialize(), null, 2));
