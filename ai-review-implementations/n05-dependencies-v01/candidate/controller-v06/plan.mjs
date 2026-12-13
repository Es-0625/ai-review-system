import {phaseSync,phaseAsync,phaseEvent,phaseContext,phaseMakeWorker} from '../observability/phase-observer.mjs';
import {lstatSync,realpathSync} from 'node:fs';
import {join,resolve,relative,isAbsolute,dirname} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readPath,readArtifact} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {ROOT,requireValue,loadControllerPlan} from '../controller-v05/plan.mjs';
export {ROOT,requireValue};
export const CURRENT_REQUEST_PATH=join(ROOT,'records/live-connection-v01/current-user-request.md');
const LOCK_HASH='d116a22499c53dd4599a4b33bbfcebfaf7e78b8d85b1a19ef3dcb1e8f6c8eb95';
export const readJSON=(ref,roots=[ROOT])=>strictParse(readArtifact(ref,{roots}));
function loadLive18PlanPhaseBody(){
 const directory=join(ROOT,'controller-plan-v06'),lock=readPath(join(directory,'bundle-manifest.json'),{roots:[ROOT]});
 requireValue(lock.descriptor.sha256===LOCK_HASH,'Pinned live18 plan lock changed');const pins=strictParse(lock.bytes);
 requireValue(pins.schema_version==='N05-M07-LIVE18-LOCK-0.6'&&pins.files.length===1&&pins.files[0].path==='plan.json','Invalid live18 lock');
 const pin=pins.files[0],planRef={record_ref:join(directory,pin.path),sha256:pin.sha256,bytes:pin.bytes},manifest=readJSON(planRef),base=loadControllerPlan();
 requireValue(manifest.base_plan_sha256===base.plan_sha256&&manifest.planned===18&&manifest.batch_size===6&&manifest.batches_count===3&&manifest.internal_repeat===1&&manifest.automatic_retries===0&&manifest.automatic_next_batch===false&&manifest.generation_model_calls===0&&manifest.execution_capability==='explicit_authority_required'&&manifest.embedded_authority===null,'Invalid fixed live18 scope');
 requireValue(equal(manifest.model_settings,base.manifest.model_settings),'Live18 model settings differ');
 const batches=[1,2,3].map(i=>({batch_id:'EP0'+i,evaluation_repeat:i,schedule:base.schedule.map(s=>({...s,slot_id:'EP0'+i+'-'+s.slot_id,base_slot_id:s.slot_id}))}));
 requireValue(equal(manifest.batches,batches),'Fixed eighteen-slot order/repeat differs');
 return {directory,manifest,planRef,plan_sha256:lock.descriptor.sha256,base,batches};
}
/** Only the new bundle's dedicated evidence subtree is writable by this layer. */
export function runDirectory(value){
 requireValue(typeof value==='string'&&value.trim(),'Explicit output directory required');const directory=resolve(value),allowed=join(ROOT,'records/live-connection-v01'),rel=relative(allowed,directory);
 requireValue(rel!==''&&!rel.startsWith('..')&&!isAbsolute(rel),'Output directory must be inside the new live-connection evidence subtree');
 for(let ancestor=directory;;ancestor=dirname(ancestor)){let stat=null;try{stat=lstatSync(ancestor);}catch(error){if(error.code!=='ENOENT')throw error;}if(stat){requireValue(!stat.isSymbolicLink()&&resolve(realpathSync(ancestor))===ancestor,'Output path alias/symlink/junction is forbidden');}if(ancestor===ROOT)break;requireValue(dirname(ancestor)!==ancestor,'Output path escaped root');}
 return directory;
}

function inspectPlanBytesPhaseBody(plan){
 requireValue(readPath(join(plan.directory,'bundle-manifest.json'),{roots:[ROOT]}).descriptor.sha256===plan.plan_sha256,'Outer plan lock changed');
 requireValue(readPath(join(plan.base.directory,'bundle-manifest.json'),{roots:[ROOT]}).descriptor.sha256===plan.base.plan_sha256,'Base plan lock changed');
 for(const ref of [plan.planRef,plan.base.planRef,...Object.values(plan.base.assets),...plan.base.sources.flatMap(s=>[s.inputRef,s.outputRef,s.catalogRef,s.expectedRef])])readArtifact(ref,{roots:[ROOT]});
}

export function loadLive18Plan(...args){return phaseSync('plan.load',()=>loadLive18PlanPhaseBody(...args),{});}

export function inspectPlanBytes(...args){return phaseSync('plan.verify',()=>inspectPlanBytesPhaseBody(...args),{});}
