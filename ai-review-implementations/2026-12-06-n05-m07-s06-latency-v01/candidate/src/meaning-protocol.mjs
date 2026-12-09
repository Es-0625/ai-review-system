import {SCHEMA} from './contracts.mjs';

// Trusted runtime requirement. Model responses cannot select their own protocol.
export const MEANING_PROTOCOL=Object.freeze({
 rubric:'N05-MEANING-0.2',request:'N05-SEMANTIC-REQUEST-0.2',
 record:'N05-SEMANTIC-0.2',actor:'N05-ACTOR-0.2',
});
export function meaningOutputSchema(){
 return {$schema:SCHEMA.$schema,...SCHEMA.definitions.MeaningOutputV02,definitions:SCHEMA.definitions};
}
