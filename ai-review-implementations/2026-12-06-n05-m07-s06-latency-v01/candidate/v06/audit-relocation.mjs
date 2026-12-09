// Private relocation only: exact original closed descriptors map to identical
// local bytes. No parent fallback, additional allowed root or basename matching.
import {resolve,join} from 'node:path';
import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact,readPath,EvidenceError} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
const ROOT=resolve(import.meta.dirname,'../..');
const MAP_SHA='baf930ef14b8a0b583b8dcd8e9982f5a2e40609aff562d854650f1cc26ec20d3';
function mapping(){
 const map=readPath(join(ROOT,'candidate/v06/audit-relocation.json'),{roots:[ROOT]});
 if(map.descriptor.sha256!==MAP_SHA)throw new EvidenceError('Private audit relocation map changed');
 return {map:map.descriptor,entries:strictParse(map.bytes).entries};
}
const localRef=entry=>({record_ref:join(ROOT,entry.local_path),sha256:entry.original.sha256,bytes:entry.original.bytes});
export function readPrivateArtifact(ref){
 const {entries}=mapping(),entry=entries.find(e=>e.original.record_ref===ref?.record_ref);
 if(!entry)return readArtifact(ref,{roots:[ROOT]});
 if(!equal(ref,entry.original))throw new EvidenceError('Private audit relocation requires exact original closed descriptor');
 return readArtifact(localRef(entry),{roots:[ROOT]});
}
export function auditRelocationProvenance(){
 const current=mapping();
 return {schema_version:'N05-M07-PRIVATE-AUDIT-RELOCATION-PROVENANCE-0.6',map:current.map,private_only:true,parent_fallback:false,entries:current.entries.map(entry=>{const resolved=localRef(entry);readArtifact(resolved,{roots:[ROOT]});return {source_id:entry.source_id,original:entry.original,resolved};})};
}
