import assert from 'node:assert/strict';
import {join,resolve} from 'node:path';
import {readPath,readArtifact} from '../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectSourceEdges} from './runtime/source-edges.mjs';

const directory=import.meta.dirname,roots=[resolve(directory,'../../../../..')];
const captured=name=>readPath(join(directory,name),{roots}).descriptor;
const sourceRef=captured('source-manifest.json'),profileRef=captured('profile.json'),planRef=captured('prepared-plan.json'),inventoryRef=captured('source-files.json');
const read=ref=>JSON.parse(readArtifact(ref,{roots}));
let edgesChecked=false;

// Final static closure -> frozen prepared plan -> component inventory. Executed
// proof and readiness binding are later evidence layers, never static inputs.
// Each boundary rereads captured bytes; stale pins are never refreshed.
export function integrationSources(){
 const source=read(sourceRef),profile=read(profileRef),plan=read(planRef),inventory=read(inventoryRef);
 assert.equal(source.schema_version,'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1');
 assert.equal(source.final_wholeflow_closure,true);assert.equal(profile.final_wholeflow_closure,true);
 assert.equal(profile.actual_execution_authority,false);assert.deepEqual(plan.attribution_sources,sourceRef);
 assert.deepEqual(plan.attribution_profile,profileRef);
 for(const ref of source.files)readArtifact(ref,{roots});
 if(!edgesChecked){
  const edgeRef=source.files.find(ref=>ref.record_ref===join(directory,'runtime/source-edges.json'));assert.ok(edgeRef);
  inspectSourceEdges(read(edgeRef),source);edgesChecked=true;
 }
 // The immutable policy renderer requires its component-inventory flag false.
 // Wholeflow closure is asserted only by the separately pinned final manifest.
 assert.equal(inventory.final_wholeflow_closure,false);
 for(const item of inventory.files)readArtifact({record_ref:join(directory,item.path),sha256:item.sha256,bytes:item.bytes},{roots});
 readArtifact(plan.historical_source_plan,{roots});
 return {sourceRef:structuredClone(sourceRef),profileRef:structuredClone(profileRef),planRef:structuredClone(planRef),inventoryRef:structuredClone(inventoryRef),
  historicalPlanRef:structuredClone(plan.historical_source_plan),profile,files:structuredClone(source.files)};
}
