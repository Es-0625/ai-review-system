import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {verifyPreparation} from './protection.mjs';
import {writeJSON,safeResolve} from './io.mjs';
import {calibrateClock} from './clock-check.mjs';
import {inspectProviderSources} from './actual-provider-evidence.mjs';
import {ACTUAL_ROOT,ACTUAL_CLAIM,checkActualEnvironment,operationalError} from './actual-authority.mjs';

export async function inspectActualPreparation(directory){
 const environment=checkActualEnvironment();
 let preparation,provider,clock=null,after=null;
 try{preparation=verifyPreparation(ACTUAL_ROOT,{mode:'explicit_comparison'});}catch(error){preparation={complete:false,execution_authorized:false,issues:[{code:'ACTUAL_PREPARATION_EXCEPTION',error:operationalError(error)}]};}
 provider=preparation.complete?inspectProviderSources(preparation):{complete:false,issues:[{code:'PROVIDER_SOURCE_PREPARATION_UNAVAILABLE'}],provider_calls_observed:null};
 if(environment.complete&&preparation.complete&&provider.complete){
  try{clock=await calibrateClock(directory,crypto.randomUUID());}catch(error){clock={complete:false,issues:[{code:'CLOCK_CALIBRATION_EXCEPTION',error:operationalError(error)}]};}
  try{after=verifyPreparation(ACTUAL_ROOT,{mode:'explicit_comparison',baseline:preparation.snapshot});}catch(error){after={complete:false,issues:[{code:'POST_CALIBRATION_PROTECTION_EXCEPTION',error:operationalError(error)}]};}
 }
 const checks={environment,preparation,provider,clock:clock??{complete:false,issues:[{code:'CLOCK_NOT_RUN_PREPARATION_BLOCKED'}]},after:after??{complete:false,issues:[{code:'POST_CALIBRATION_NOT_RUN'}]}};
 const issues=Object.entries(checks).filter(([,check])=>!check.complete).map(([gate,check])=>({code:'ACTUAL_PREFLIGHT_GATE_FAILED',gate,issues:check.issues}));
 return {schema_version:'M07-ACTUAL-PREFLIGHT-0.1',status:issues.length?'blocked':'passed',complete:issues.length===0,execution_authorized:issues.length===0,actual_comparison_cells:0,session_reserved:false,...checks,issues};
}

// Read-only with respect to inputs, scope and the one-shot session claim. Only
// uniquely named preflight evidence and the fixed local clock child are created.
export async function preflightActualComparison(){
 if(arguments.length)throw new Error('Fixed preflight accepts no arguments');
 const directory=safeResolve(ACTUAL_ROOT,'records/actual-preflight-'+crypto.randomUUID());fs.mkdirSync(directory);
 const result=await inspectActualPreparation(directory);
 if(fs.existsSync(safeResolve(ACTUAL_ROOT,ACTUAL_CLAIM))){result.complete=false;result.status='blocked';result.execution_authorized=false;result.issues.push({code:'ACTUAL_SESSION_ALREADY_RESERVED'});}
 writeJSON(path.join(directory,'result.json'),{...result,directory});return {...result,directory};
}
