import {pathToFileURL} from 'node:url';import path from 'node:path';import assert from 'node:assert/strict';
import {P,parse,prepareRun} from '../preparation.mjs';
export function prepare(){return prepareRun({localProofRef:parse(path.join(P,'local-proof/summary.json')).proof});}
if(process.argv[1]&&pathToFileURL(path.resolve(process.argv[1])).href===import.meta.url){assert.equal(process.argv.length,2);const r=prepare();console.log(JSON.stringify({status:r.status,environment_checked:false,actual_model_calls:0,M1_complete:false}));}
