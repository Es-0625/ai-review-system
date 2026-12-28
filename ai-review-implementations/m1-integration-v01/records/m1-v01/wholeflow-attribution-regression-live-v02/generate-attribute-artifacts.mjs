import {writeOrCheckAttributeArtifacts,ATTRIBUTE_POLICY_VERSION} from './attribute-policy.mjs';
const checkOnly=process.argv.includes('--check');
console.log(JSON.stringify({status:checkOnly?'checked':'generated',policy:ATTRIBUTE_POLICY_VERSION,files:writeOrCheckAttributeArtifacts({checkOnly}),actual_model_calls:0}));
