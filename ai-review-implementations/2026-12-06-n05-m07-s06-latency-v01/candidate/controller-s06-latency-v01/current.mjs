// Keep the flow0.6 code/control/request/permission/environment validators.
// Add fresh semantic0.6 code-pinned plan and private preparation on every job.
import {currentBindings as legacyBindings,checkCurrent as legacyCheck} from '../controller-v06/conditions.mjs';
import {runDirectory,inspectPlanBytes,requireValue} from './plan.mjs';
import {requireLiveScope} from '../transport-latency-v01/scope.mjs';
export {inspectControl,inspectPermission} from '../controller-v06/conditions.mjs';
export function currentBindings(options,plan,codeHash){runDirectory(options.directory);return legacyBindings(options,plan,codeHash);}
export function checkCurrent(options,plan,codeHash,inspection={}){
 if(options.executionMode==='live'||inspection.probe)requireLiveScope();
 requireValue(options.executionMode==='simulation','Only explicit local simulation is enabled');
 runDirectory(options.directory);inspectPlanBytes(plan);
 return legacyCheck(options,plan,codeHash,inspection);
}
