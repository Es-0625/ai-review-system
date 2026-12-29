import fs from 'node:fs';
import path from 'node:path';
import {buildSourceManifest} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v03/authority.mjs';
const ref=buildSourceManifest({outputFile:path.join(import.meta.dirname,'source-manifest-v01.json')});
console.log(JSON.stringify({status:'frozen',files:JSON.parse(fs.readFileSync(ref.record_ref,'utf8')).files.length,sha256:ref.sha256,actual_model_calls:0}));
