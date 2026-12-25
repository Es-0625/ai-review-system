import assert from 'node:assert/strict';
import {inspectWiring as oldInspect,recheckWiring as oldRecheck,WIRING,wiringRef} from '../../wholeflow-stage-execution-binding-v02/wiring/bindings.mjs';
import {integrationSources} from '../source.mjs';
import {readArtifact} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
export {WIRING,wiringRef};
export function inspectWiring(args,plan=JSON.parse(readArtifact(args.planRef,{roots:args.roots}))){
 assert.equal(args.executionMode,'simulation','Attribution integration is local-only; new live preparation is required');
 const s=integrationSources(),permission=JSON.parse(readArtifact(args.permissionRef,{roots:args.roots})),manifest=JSON.parse(readArtifact(args.sourceManifestRef,{roots:args.roots}));
 for(const value of [plan,permission]){assert.deepEqual(value.attribution_profile,s.profileRef);assert.deepEqual(value.attribution_sources,s.sourceRef);}
 for(const ref of [...s.files,s.sourceRef])assert.ok(manifest.files.some(f=>f.record_ref===ref.record_ref&&f.sha256===ref.sha256&&f.bytes===ref.bytes),'Integration source missing from actual plan: '+ref.record_ref);
 const old=oldInspect(args,plan),refs=new Map();for(const ref of [...old.consumed_refs,...s.files,s.sourceRef]){if(refs.has(ref.record_ref))assert.deepEqual(refs.get(ref.record_ref),ref);refs.set(ref.record_ref,ref);}
 return {...old,attribution_profile:s.profileRef,attribution_sources:s.sourceRef,consumed_refs:[...refs.values()]};
}
export function recheckWiring(value,roots){oldRecheck(value,roots);const s=integrationSources();assert.deepEqual(value.attribution_profile,s.profileRef);assert.deepEqual(value.attribution_sources,s.sourceRef);}
