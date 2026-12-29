import fs from 'node:fs';
import path from 'node:path';
import {ROOT} from './core.mjs';
import {meaningPolicyDocument,checkMeaningPolicyDocument} from './meaning-judgment-policy.mjs';
if(process.argv.includes('--check'))checkMeaningPolicyDocument();
else fs.writeFileSync(path.join(ROOT,'MEANING-JUDGMENT.md'),meaningPolicyDocument(),{flag:'wx'});
