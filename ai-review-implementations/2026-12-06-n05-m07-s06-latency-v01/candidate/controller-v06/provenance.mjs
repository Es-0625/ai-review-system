import {existsSync} from 'node:fs';
import {dirname,relative,resolve} from 'node:path';
import {readArtifact} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {ROOT,requireValue} from './plan.mjs';
/** Operational evidence cannot be any of this bundle's authored test fixtures.
 * This is a provenance exclusion, not natural-language consent inference. */
export function inspectOperationalProvenance({directory,authorizationRef,requestRef,localCheckRef,environmentEvidenceRef}){
 const checked=new Set();
 function path(p,isDirectory=false){
  requireValue(typeof p==='string','Operational provenance path missing','unavailable');const absolute=resolve(p),rel=relative(ROOT,absolute).replaceAll('\\','/');
  requireValue(!/(?:^|\/)(?:tests?|fixtures?|samples)(?:\/|$)/i.test(rel),'Reserved test/fixture provenance cannot supply operational authority');
  for(let at=isDirectory?absolute:dirname(absolute);at.startsWith(ROOT);at=dirname(at)){requireValue(!existsSync(at+'/synthetic-origin.json')&&!existsSync(at+'/synthetic-origin-marker.json'),'Explicit synthetic-origin marker forbids operational execution');if(at===ROOT)break;}
 }
 function inspect(ref,depth=0){
  if(!ref)return;requireValue(depth<=8&&checked.size<64,'Operational provenance graph exceeds bounded evidence scope');path(ref.record_ref);const key=ref.record_ref+'#'+ref.sha256;if(checked.has(key))return;checked.add(key);const bytes=readArtifact(ref,{roots:[ROOT]});let value;try{value=strictParse(bytes);}catch{return;}
  requireValue(value?.test_only!==true&&!/synthetic|fixture|authored|simulation|local_transport/i.test([value?.origin,value?.source_kind].filter(x=>typeof x==='string').join(' ')),'Explicit synthetic artifact provenance cannot supply operational authority');
  // Bounded known dependencies, never arbitrary object/path traversal.
  for(const key of ['raw_test_record','user_message','local_check','permission','request','component_result','component_environment','environmentEvidenceRef'])if(value?.[key]?.record_ref)inspect(value[key],depth+1);
  for(const key of ['probe','runtime','transport','control'])if(value?.observations?.[key])inspect(value.observations[key],depth+1);
 }
 path(directory,true);for(const ref of [authorizationRef,requestRef,localCheckRef,environmentEvidenceRef])inspect(ref);
}
