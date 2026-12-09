import {resolve} from 'node:path';
import {readPrivateArtifact} from './audit-relocation.mjs';
import {strictParse} from '../src/contracts.mjs';
import {readArtifact,readPath,EvidenceError,sha256} from '../src/artifacts.mjs';
import {loadApprovedEvidence} from '../v03/contracts.mjs';
export {resolveString} from '../v03/contracts.mjs';
export const ROOT=resolve(import.meta.dirname,'../..');
export const PROTOCOL=Object.freeze({criteria:'N05-M07-JUDGMENT-0.6',meaning:'N05-M07-MEANING-0.6',request:'N05-M07-LOCAL-REQUEST-0.6',validation:'N05-M07-LOCAL-VALIDATION-0.6',validator:'N05-M07-RELATIONSHIPS-0.6',record:'N05-M07-LOCAL-RECORD-0.6',report:'N05-M07-LOCAL-REPORT-0.6',policy:'N05-M07-OTHER-POLICY-0.3',expected:'N05-M07-OTHER-EXPECTED-0.3',audit:'N05-M07-OTHER-DERIVATION-0.3'});
// Replaced only when authoring a new frozen local release; never data-supplied.
const PINS_SHA256="145a3c2f4436a75b9793c75451d8fee1cee12cedc05003de8baec2c465f2f76e";
export const requireValue=(condition,message)=>{if(!condition)throw new EvidenceError(message);};
export const descriptor=pin=>({record_ref:resolve(ROOT,pin.path),sha256:pin.sha256,bytes:pin.bytes});
export const readJSON=ref=>strictParse(readPrivateArtifact(ref));
export const pathDescriptor=path=>readPath(path,{roots:[ROOT],baseDirectory:ROOT}).descriptor;
function pins(){
 try{
 const bytes=readPath(resolve(ROOT,'candidate/v06/pins.json'),{roots:[ROOT]}).bytes;
 requireValue(sha256(bytes)===PINS_SHA256,'V06-PINS: canonical asset pins changed');
 const p=strictParse(bytes);requireValue(p.schema_version==='N05-M07-V06-PINS-0.6','V06-PINS: version mismatch');return p;
 }catch(error){error.asset_field='assets.pins';throw error;}
}
export function loadAssets(){
 try{
 const refs=Object.fromEntries(Object.entries(pins().assets).map(([name,p])=>[name,descriptor(p)]));
 for(const [name,ref] of Object.entries(refs))try{readArtifact(ref,{roots:[ROOT]});}catch(error){error.asset_field='assets.'+name;error.asset_ref=ref;throw error;}
 const s=readJSON(refs.output_schema);
 requireValue(s.title===PROTOCOL.meaning&&s.properties.schema_version.const===PROTOCOL.meaning&&s.properties.criteria_version.const===PROTOCOL.criteria,'V06-ASSETS: output schema markers differ');
 for(const name of ['meaning_prompt','rubric','policy']){
  const text=new TextDecoder('utf-8',{fatal:true}).decode(readArtifact(refs[name],{roots:[ROOT]}));
  requireValue(text.startsWith(PROTOCOL.criteria+' | ')&&text.split('\n')[0].includes(PROTOCOL.meaning),'V06-ASSETS: prompt markers differ');
 }
 requireValue(readJSON(refs.catalog_schema).title==='N05-M07-OTHER-CANDIDATES-0.1'&&readJSON(refs.expected_schema).title===PROTOCOL.expected&&readJSON(refs.audit_schema).title===PROTOCOL.audit,'V06-ASSETS: catalog/expected markers differ');
 const policyText=new TextDecoder('utf-8',{fatal:true}).decode(readArtifact(refs.policy,{roots:[ROOT]}));
 requireValue(policyText.split('\n')[1]===PROTOCOL.policy,'V06-ASSETS: policy version differs');
 const bridge=readJSON(refs.approval_bridge),old=loadApprovedEvidence();
 requireValue(bridge.schema_version==='N05-M07-APPROVAL-BRIDGE-0.1'&&bridge.from_criteria==='N05-M07-JUDGMENT-0.3'&&bridge.to_criteria===PROTOCOL.criteria&&bridge.new_user_approval===false&&bridge.whole_m07_user_final==='not_run'&&bridge.other_checks_user_final==='not_run','V06-APPROVAL: bridge scope differs');
 for(const [name,ref] of Object.entries(old.refs))requireValue(bridge.legacy_approval[name]?.sha256===ref.sha256&&bridge.legacy_approval[name]?.bytes===ref.bytes,'V06-APPROVAL: legacy approval binding differs');
 return refs;
 }catch(error){error.asset_field??='assets';throw error;}
}
export function loadSubject(sourceId){
 try{
 const assets=loadAssets(),index=readJSON(assets.subjects_index);
 requireValue(index.schema_version==='N05-M07-OTHER-SUBJECTS-0.3'&&index.policy_version===PROTOCOL.policy,'V06-SUBJECTS: index version mismatch');
 const matches=index.subjects.filter(x=>x.source_id===sourceId);requireValue(matches.length===1,'V06-SUBJECTS: unknown/duplicate source');
 const row=matches[0],result={source_id:sourceId};
 for(const [key,name] of [['inputRef','input'],['outputRef','output'],['catalogRef','catalog'],['expectedRef','expected']]){
  result[key]=descriptor(row[name]);
  try{readArtifact(result[key],{roots:[ROOT]});}
  catch(error){error.asset_field='source.'+name;error.asset_ref=result[key];throw error;}
 }
 return result;
 }catch(error){error.source_id??=sourceId;throw error;}
}
