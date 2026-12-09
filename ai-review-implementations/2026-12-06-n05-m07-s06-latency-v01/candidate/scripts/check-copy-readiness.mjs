import {resolve} from 'node:path';
import {inspectPreparation} from '../preparation/readiness.mjs';
const root=process.argv[2]?resolve(process.argv[2]):resolve(import.meta.dirname,'../..');
const result=inspectPreparation(root);
console.log(JSON.stringify(result,null,2));
process.exitCode=result.status==='passed'?0:1;
