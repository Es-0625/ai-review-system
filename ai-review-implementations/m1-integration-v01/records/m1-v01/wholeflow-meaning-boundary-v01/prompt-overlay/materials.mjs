import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {join, resolve} from 'node:path';
import {meaningInstructions} from '../../wholeflow-stage-evaluation-v01/n05/stage-prompts.mjs';
import {SCHEMA as candidateSchema} from '../../wholeflow-stage-evaluation-v01/n05/src/contracts.mjs';
import {SCHEMA as baselineSchema} from '../../wholeflow-baseline-proposal-v02/contracts.mjs';
import {outputSchema, baselineInstructions, baselineOutputSchema} from '../../d07-meaning-policy-v05/materials.mjs';
import {instructions} from '../../baseline-contract-alignment-v01/instructions.mjs';
import {renderRolePolicy} from '../policy/materials.mjs';

export const directory = import.meta.dirname;
export const originalRoot = resolve(directory, '../..');
export const targetRoles = Object.freeze(['n05_generation', 'n05_meaning', 'baseline_generation', 'baseline_meaning']);
export const unchangedRoles = Object.freeze(['f01_generation', 'f01_meaning', 'answer_routing']);
export const marker = '[EVIDENCE-DIRECTION-0.1]';
export const evidencePath = join(originalRoot, 'wholeflow-prompt-overlay-v03/evidence-direction.txt');
export const promptNames = Object.freeze(['shared-mandatory-rules.txt', 'shared-output-checks.txt', 'candidate-review.txt']);
export const promptDirectory = join(originalRoot, 'wholeflow-stage-evaluation-v01/n05/plan/prompts');
export function freeze(value) {if (value && typeof value === 'object') {Object.values(value).forEach(freeze); Object.freeze(value);} return value;}
export function originals() {
  return {
    n05_generation: {system: promptNames.map(name => readFileSync(join(promptDirectory, name), 'utf8')).join('\n'), outputSchema: {$schema: candidateSchema.$schema, $ref: '#/definitions/ModelOutput', definitions: candidateSchema.definitions}},
    n05_meaning: {system: meaningInstructions, outputSchema},
    baseline_generation: {system: instructions, outputSchema: {$ref: '#/definitions/BaselineTurn', definitions: baselineSchema.definitions}},
    baseline_meaning: {system: baselineInstructions, outputSchema: baselineOutputSchema}
  };
}

// This role scope preserves the original full baseline contract. The shared J
// and SB policy source text remains byte-identical to the one policy renderer.
export const n05MeaningScope = '[N05-MEANING-POLICY-SCOPE-0.1]\n공통 J02의 provisionally_aligned 판정 개념은 이 역할의 모델 출력에서 verdicts[].status=aligned로 표현한다. 이 행의 기존 상태명 aligned/violation/undetermined를 유지한다. 호스트 집계·상태의 provisionally_aligned는 원 계약이 허용하는 위치에만 유지하며 모델 판정 행의 상태값으로 넣지 않는다.\n[/N05-MEANING-POLICY-SCOPE-0.1]';
export const baselineMeaningScope = '[BASELINE-MEANING-POLICY-SCOPE-0.2]\n공통 J02의 provisionally_aligned 판정 개념은 이 역할의 모델 출력에서 understanding[].status=aligned와 실제 review.verdicts[].status=aligned로 표현한다. 두 종류 행의 기존 상태명 aligned/violation/undetermined를 유지한다. 호스트 집계·상태의 provisionally_aligned는 원 계약이 허용하는 위치에만 유지하며 모델 판정 행의 상태값으로 넣지 않는다.\n이 역할의 J08 중 8개 기준 지침은 실제 review 내부의 N05 M01–M08 대조에만 적용한다. M07도 실제 review 내부에만 적용한다. 최종 반환은 M1-BASELINE-MEANING-0.1 전체 스키마이며 understanding과 review를 구분한다. review가 없으면 review=null을 유지하고, 없는 F01 자체를 위반으로 만들지 않는다.\n[/BASELINE-MEANING-POLICY-SCOPE-0.2]';
export function roleBlock(role) {
  assert.ok(targetRoles.includes(role), 'Four-role overlay does not apply to this role');
  const evidence = readFileSync(evidencePath, 'utf8');
  assert.equal(evidence.split(marker).length - 1, 1);
  const scope = role === 'baseline_meaning' ? baselineMeaningScope : role === 'n05_meaning' ? n05MeaningScope : '';
  return evidence + '\n\n' + (scope ? scope + '\n\n' : '') + renderRolePolicy(role);
}
export const fullInstructions = (system, schema) => system + '\n\nOUTPUT_SCHEMA\n' + JSON.stringify(schema, null, 2) + '\n\nReturn one JSON object matching OUTPUT_SCHEMA. Tools are disabled.\n';
