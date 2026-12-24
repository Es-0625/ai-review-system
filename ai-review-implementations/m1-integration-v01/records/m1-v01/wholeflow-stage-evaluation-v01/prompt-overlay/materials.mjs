import {meaningInstructions} from '../n05/stage-prompts.mjs';
import {readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {SCHEMA as candidateSchema} from '../n05/src/contracts.mjs';
import {SCHEMA as baselineSchema} from '../../wholeflow-baseline-proposal-v02/contracts.mjs';
import {commonInstructions,outputSchema,baselineInstructions,baselineOutputSchema} from '../../d07-meaning-policy-v05/materials.mjs';
import {instructions} from '../../baseline-contract-alignment-v01/instructions.mjs';

export const directory=import.meta.dirname;
export const originalRoot=resolve(directory,'../..');
export const targetRoles=Object.freeze(['n05_generation','n05_meaning','baseline_generation','baseline_meaning']);
export const unchangedRoles=Object.freeze(['f01_generation','f01_meaning','answer_routing']);
export const marker='[EVIDENCE-DIRECTION-0.1]';
export const promptNames=Object.freeze(['shared-mandatory-rules.txt','shared-output-checks.txt','candidate-review.txt']);
export const promptDirectory=join(directory,'../n05/plan/prompts');
export function freeze(value){if(value&&typeof value==='object'){Object.values(value).forEach(freeze);Object.freeze(value);}return value;}
export function originals(){return {
 n05_generation:{system:promptNames.map(n=>readFileSync(join(promptDirectory,n),'utf8')).join('\n'),outputSchema:{$schema:candidateSchema.$schema,$ref:'#/definitions/ModelOutput',definitions:candidateSchema.definitions}},
 n05_meaning:{system:meaningInstructions,outputSchema},
 baseline_generation:{system:instructions,outputSchema:{$ref:'#/definitions/BaselineTurn',definitions:baselineSchema.definitions}},
 baseline_meaning:{system:baselineInstructions,outputSchema:baselineOutputSchema}
};}
export const fullInstructions=(system,schema)=>system+'\n\nOUTPUT_SCHEMA\n'+JSON.stringify(schema,null,2)+'\n\nReturn one JSON object matching OUTPUT_SCHEMA. Tools are disabled.\n';
export const materialPaths=freeze({
 n05_generation:['general-m07-candidate-proposal-v02/candidate/src/contracts.mjs','general-m07-candidate-proposal-v02/candidate/schema/contract.json',...promptNames.map(n=>'general-m07-candidate-proposal-v02/plan/prompts/'+n),'wholeflow-conversation-proposal-v08/conversations.mjs','wholeflow-n05-policy-runtime-proposal-v03/workflow.mjs'],
 n05_meaning:['d07-meaning-policy-v05/materials.mjs','d07-meaning-policy-v05/policy.mjs','d07-meaning-policy-v05/index.mjs','general-m07-candidate-proposal-v02/plan/prompts/meaning-comparison.txt','general-m07-candidate-proposal-v02/plan/prompts/meaning-rubric.txt','general-m07-candidate-proposal-v02/plan/prompts/meaning-output-schema.json','wholeflow-n05-meaning-proposal-v04/provider.mjs'],
 baseline_generation:['baseline-contract-alignment-v01/instructions.mjs','baseline-contract-alignment-v01/baseline-contract.txt','wholeflow-baseline-proposal-v02/baseline-prompt.txt','wholeflow-baseline-proposal-v02/contracts.mjs','wholeflow-baseline-proposal-v02/contract.json','wholeflow-baseline-workflow-proposal-v11/turn.mjs'],
 baseline_meaning:['d07-meaning-policy-v05/materials.mjs','d07-meaning-policy-v05/policy.mjs','d07-meaning-policy-v05/baseline-contract.mjs','wholeflow-baseline-meaning-proposal-v03/contract.mjs','wholeflow-baseline-meaning-proposal-v03/prompt.txt','general-m07-candidate-proposal-v02/plan/prompts/meaning-comparison.txt','general-m07-candidate-proposal-v02/plan/prompts/meaning-rubric.txt','wholeflow-baseline-meaning-proposal-v07/provider.mjs']
});
