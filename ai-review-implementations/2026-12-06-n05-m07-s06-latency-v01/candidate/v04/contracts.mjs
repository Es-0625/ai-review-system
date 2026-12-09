import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {strictParse} from '../src/contracts.mjs';
import {readArtifact,readPath,EvidenceError,sha256} from '../src/artifacts.mjs';
import {loadApprovedEvidence} from '../v03/contracts.mjs';
export {resolveString} from '../v03/contracts.mjs';
export const ROOT=resolve(import.meta.dirname,'../..');
export const PROTOCOL=Object.freeze({criteria:'N05-M07-JUDGMENT-0.4',meaning:'N05-M07-MEANING-0.4',request:'N05-M07-LOCAL-REQUEST-0.4',validation:'N05-M07-LOCAL-VALIDATION-0.4',validator:'N05-M07-RELATIONSHIPS-0.4',record:'N05-M07-LOCAL-RECORD-0.4',report:'N05-M07-LOCAL-REPORT-0.4'});
// Replaced only when authoring a new frozen local release; never data-supplied.
const PINS_SHA256="b470c38e3f07d225897806bfbae5b5146582da38f928e435931e6bdb5272a688";
export const requireValue=(condition,message)=>{if(!condition)throw new EvidenceError(message);};
export const descriptor=pin=>({record_ref:resolve(ROOT,pin.path),sha256:pin.sha256,bytes:pin.bytes});
export const readJSON=ref=>strictParse(readArtifact(ref,{roots:[ROOT]}));
export const pathDescriptor=path=>readPath(path,{roots:[ROOT],baseDirectory:ROOT}).descriptor;
function pins(){
 const bytes=readFileSync(new URL('./pins.json',import.meta.url));
 requireValue(sha256(bytes)===PINS_SHA256,'V04-PINS: canonical asset pins changed');
 const p=strictParse(bytes);requireValue(p.schema_version==='N05-M07-V04-PINS-0.4','V04-PINS: version mismatch');return p;
}
export function loadAssets(){
 const refs=Object.fromEntries(Object.entries(pins().assets).map(([name,p])=>[name,descriptor(p)]));
 for(const ref of Object.values(refs))readArtifact(ref,{roots:[ROOT]});
 const s=readJSON(refs.output_schema);
 requireValue(s.title===PROTOCOL.meaning&&s.properties.schema_version.const===PROTOCOL.meaning&&s.properties.criteria_version.const===PROTOCOL.criteria,'V04-ASSETS: output schema markers differ');
 for(const name of ['meaning_prompt','rubric','policy']){
  const text=new TextDecoder('utf-8',{fatal:true}).decode(readArtifact(refs[name],{roots:[ROOT]}));
  requireValue(text.startsWith(PROTOCOL.criteria+' | ')&&text.split('\n')[0].includes(PROTOCOL.meaning),'V04-ASSETS: prompt markers differ');
 }
 requireValue(readJSON(refs.catalog_schema).title==='N05-M07-OTHER-CANDIDATES-0.1'&&readJSON(refs.expected_schema).title==='N05-M07-OTHER-EXPECTED-0.1','V04-ASSETS: catalog/expected markers differ');
 const bridge=readJSON(refs.approval_bridge),old=loadApprovedEvidence();
 requireValue(bridge.schema_version==='N05-M07-APPROVAL-BRIDGE-0.1'&&bridge.from_criteria==='N05-M07-JUDGMENT-0.3'&&bridge.to_criteria===PROTOCOL.criteria&&bridge.new_user_approval===false&&bridge.whole_m07_user_final==='not_run'&&bridge.other_checks_user_final==='not_run','V04-APPROVAL: bridge scope differs');
 for(const [name,ref] of Object.entries(old.refs))requireValue(bridge.legacy_approval[name]?.sha256===ref.sha256&&bridge.legacy_approval[name]?.bytes===ref.bytes,'V04-APPROVAL: legacy approval binding differs');
 return refs;
}
export function loadSubject(sourceId){
 const assets=loadAssets(),index=readJSON(assets.subjects_index);
 requireValue(index.schema_version==='N05-M07-OTHER-SUBJECTS-0.1','V04-SUBJECTS: index version mismatch');
 const matches=index.subjects.filter(x=>x.source_id===sourceId);requireValue(matches.length===1,'V04-SUBJECTS: unknown/duplicate source');
 const row=matches[0],result={source_id:sourceId};
 for(const [key,name] of [['inputRef','input'],['outputRef','output'],['catalogRef','catalog'],['expectedRef','expected']]){
  result[key]=descriptor(row[name]);readArtifact(result[key],{roots:[ROOT]});
 }
 return result;
}
