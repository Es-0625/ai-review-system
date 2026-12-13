import fs from 'node:fs';import {join} from 'node:path';import {createHash} from 'node:crypto';
export const BOOTSTRAP_FILES=Object.freeze(['candidate/acceptance-v02/observe.mjs','candidate/acceptance-v02/reporter.mjs','candidate/acceptance-v02/job-guard.py']);
export function checkRuntimeDependencies(root,pins){
 const errors=[];
 for(const name of BOOTSTRAP_FILES){
  const pin=pins.find(r=>r.path===name);
  try{if(!pin)throw new Error('Runtime bootstrap is not pinned');const p=join(root,name);if(fs.lstatSync(p).isSymbolicLink()||!fs.statSync(p).isFile())throw new Error('Regular bootstrap file required');const b=fs.readFileSync(p);if(b.length!==pin.bytes||createHash('sha256').update(b).digest('hex')!==pin.sha256)throw new Error('Bootstrap bytes differ');}
  catch(e){errors.push({path:name,code:'REPRO_BOOTSTRAP_UNAVAILABLE',message:e.message});}
 }
 return {status:errors.length?'failed':'passed',errors,tests_started:0};
}
