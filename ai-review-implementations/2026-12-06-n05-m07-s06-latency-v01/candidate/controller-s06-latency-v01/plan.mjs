import {lstatSync,realpathSync} from 'node:fs';
import {join,resolve,relative,isAbsolute,dirname} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readPath,readArtifact} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {ROOT,requireValue,loadControllerPlan} from './base-plan.mjs';
export {ROOT,requireValue};
export {controllerPayload,payloadBytes,subjectsOf,PROTOCOL} from './base-plan.mjs';
// The receipt contract keeps its shared flow0.6 envelope. These additional
// code-owned markers identify and validate the semantic0.6 integration.
export const RESULT_VERSION_FIELDS=Object.freeze({schema_version:'N05-M07-LIVE18-RUN-0.6',controller_version:'N05-M07-S06-LATENCY-0.1',flow_version:'0.6',semantic_criteria_version:'N05-M07-JUDGMENT-0.6',meaning_version:'N05-M07-MEANING-0.6',other_policy_version:'N05-M07-OTHER-POLICY-0.3'});
export const CURRENT_REQUEST_PATH=join(ROOT,'records/live-connection-v01/current-user-request.md');
const LOCK_HASH="cbd38a87e5997c63387184969cab7574b1ee8759d72267c7ab3de8e659e2f095";
export const readJSON=(ref,roots=[ROOT])=>strictParse(readArtifact(ref,{roots}));
export function loadLive18Plan(){
 const directory=join(ROOT,'controller-plan-s06-latency-v01'),lock=readPath(join(directory,'bundle-manifest.json'),{roots:[ROOT]});
 requireValue(lock.descriptor.sha256===LOCK_HASH,'Pinned live18 plan lock changed');const pins=strictParse(lock.bytes);
 requireValue(pins.schema_version==='N05-M07-S06-LATENCY-LOCK-0.1'&&pins.files.length===1&&pins.files[0].path==='plan.json','Invalid live18 lock');
 const pin=pins.files[0],planRef={record_ref:join(directory,pin.path),sha256:pin.sha256,bytes:pin.bytes},manifest=readJSON(planRef),base=loadControllerPlan();
 requireValue(manifest.schema_version==='N05-M07-S06-LATENCY-PLAN-0.1'&&manifest.protocol==='m07-s06-latency-0.1'&&manifest.flow_version==='0.6'&&manifest.semantic_criteria_version===base.manifest.criteria_version&&manifest.meaning_version===base.manifest.meaning_version&&manifest.other_policy_version===base.manifest.other_policy_version&&manifest.live_execution_enabled===false&&manifest.environment_probe_enabled===false,'Semantic0.6 latency plan version/local scope differs');
 requireValue(manifest.base_plan_sha256===base.plan_sha256&&manifest.planned===18&&manifest.batch_size===6&&manifest.batches_count===3&&manifest.internal_repeat===1&&manifest.automatic_retries===0&&manifest.automatic_next_batch===false&&manifest.generation_model_calls===0&&manifest.execution_capability==='explicit_authority_required'&&manifest.embedded_authority===null,'Invalid fixed live18 scope');
 requireValue(equal(manifest.model_settings,base.manifest.model_settings),'Live18 model settings differ');
 const batches=[1,2,3].map(i=>({batch_id:'EP0'+i,evaluation_repeat:i,schedule:base.schedule.map(s=>({...s,slot_id:'EP0'+i+'-'+s.slot_id,base_slot_id:s.slot_id}))}));
 requireValue(equal(manifest.batches,batches),'Fixed eighteen-slot order/repeat differs');
 return {directory,manifest,planRef,plan_sha256:lock.descriptor.sha256,base,batches};
}
/** Only the new bundle's dedicated evidence subtree is writable by this layer. */
export function runDirectory(value){
 requireValue(typeof value==='string'&&value.trim(),'Explicit output directory required');const directory=resolve(value),allowed=join(ROOT,'records/live-connection-v01/s06-latency-tests'),rel=relative(allowed,directory);
 requireValue(rel!==''&&!rel.startsWith('..')&&!isAbsolute(rel),'Output directory must be inside the dedicated s06 latency evidence subtree');
 for(let ancestor=directory;;ancestor=dirname(ancestor)){let stat=null;try{stat=lstatSync(ancestor);}catch(error){if(error.code!=='ENOENT')throw error;}if(stat){requireValue(!stat.isSymbolicLink()&&resolve(realpathSync(ancestor))===ancestor,'Output path alias/symlink/junction is forbidden');}if(ancestor===ROOT)break;requireValue(dirname(ancestor)!==ancestor,'Output path escaped root');}
 return directory;
}

export function inspectPlanBytes(plan){
 // Reload from fixed code pins on EVERY job. This rechecks public assets,
 // original sources, private expected+relocated audit, and exact B approvals.
 // A warm Worker's bootstrap object never substitutes for these current reads.
 const current=loadLive18Plan();
 requireValue(equal(plan,current),'Pinned semantic0.6 plan/dependencies changed');
}
