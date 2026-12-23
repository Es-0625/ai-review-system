import {readArtifact} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
// The existing top-level view exposes the observation error, not the causal chain.
export function explainRecordedFailure({validationRef,roots}) {
 const saved=JSON.parse(readArtifact(validationRef,{roots}));
 return {original_observation:saved.validity.observation,
  diagnostic:{status:'unavailable',primary_code:saved.validity.observation.errors[0]?.code??null},
  current_execution_authority:false,actual_new_model_calls:0};
}
