import fs from 'node:fs';import path from 'node:path';
import {B,parse,prepareRun,save} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-preflight-v01/preparation.mjs';
const result=prepareRun({localProofRef:parse(path.join(B,'local-proof/proof-ref-v02.json'))});save(path.join(import.meta.dirname,'prepared-result-v01.json'),result);console.log(JSON.stringify({status:result.status,planned_conversations:result.coordinates.planned_conversations,actual_model_calls:0,environment:'not_run',evaluation:'not_authorized'}));
