import {detailSync,detailRoot} from '../test/support/detail-observer-v01.mjs';
import {resolve} from 'node:path';
import {strictParse} from '../src/contracts.mjs';
import {readArtifact,readPath,EvidenceError,sha256} from '../src/artifacts.mjs';
import {readPrivateArtifact} from './audit-relocation.mjs';
import {loadApprovedEvidence} from '../v03/contracts.mjs';
export {resolveString} from '../v03/contracts.mjs';
export const ROOT=resolve(import.meta.dirname,'../..');
export const PROTOCOL=Object.freeze({criteria:'N05-M07-JUDGMENT-0.5',meaning:'N05-M07-MEANING-0.5',request:'N05-M07-LOCAL-REQUEST-0.5',validation:'N05-M07-LOCAL-VALIDATION-0.5',validator:'N05-M07-RELATIONSHIPS-0.5',record:'N05-M07-LOCAL-RECORD-0.5',report:'N05-M07-LOCAL-REPORT-0.5',policy:'N05-M07-OTHER-POLICY-0.2',expected:'N05-M07-OTHER-EXPECTED-0.2',audit:'N05-M07-OTHER-DERIVATION-0.2'});
// Replaced only when authoring a new frozen local release; never data-supplied.
const PINS_SHA256="50cea5a07b58a8f3ebe3c3133046be5ad08a842d6e2f0f0085b8b39a1da7ae1c";
export const requireValue=(condition,message)=>{if(!condition)throw new EvidenceError(message);};
export const descriptor=pin=>({record_ref:resolve(ROOT,pin.path),sha256:pin.sha256,bytes:pin.bytes});
export const readJSON=ref=>strictParse(readPrivateArtifact(ref));
export const pathDescriptor=path=>readPath(path,{roots:[ROOT],baseDirectory:ROOT}).descriptor;
function pins(){
 try{
 const bytes=readPath(resolve(ROOT,'candidate/v05/pins.json'),{roots:[ROOT]}).bytes;
 requireValue(sha256(bytes)===PINS_SHA256,'V05-PINS: canonical asset pins changed');
 const p=strictParse(bytes);requireValue(p.schema_version==='N05-M07-V05-PINS-0.5','V05-PINS: version mismatch');return p;
 }catch(error){error.asset_field='assets.pins';throw error;}
}
function loadAssetsDetailBody(){
 try{
 const refs=Object.fromEntries(Object.entries(pins().assets).map(([name,p])=>[name,descriptor(p)]));
 for(const [name,ref] of Object.entries(refs))try{readArtifact(ref,{roots:[ROOT]});}catch(error){error.asset_field='assets.'+name;error.asset_ref=ref;throw error;}
 const s=readJSON(refs.output_schema);
 requireValue(s.title===PROTOCOL.meaning&&s.properties.schema_version.const===PROTOCOL.meaning&&s.properties.criteria_version.const===PROTOCOL.criteria,'V05-ASSETS: output schema markers differ');
 for(const name of ['meaning_prompt','rubric','policy']){
  const text=new TextDecoder('utf-8',{fatal:true}).decode(readArtifact(refs[name],{roots:[ROOT]}));
  requireValue(text.startsWith(PROTOCOL.criteria+' | ')&&text.split('\n')[0].includes(PROTOCOL.meaning),'V05-ASSETS: prompt markers differ');
 }
 requireValue(readJSON(refs.catalog_schema).title==='N05-M07-OTHER-CANDIDATES-0.1'&&readJSON(refs.expected_schema).title===PROTOCOL.expected&&readJSON(refs.audit_schema).title===PROTOCOL.audit,'V05-ASSETS: catalog/expected markers differ');
 const policyText=new TextDecoder('utf-8',{fatal:true}).decode(readArtifact(refs.policy,{roots:[ROOT]}));
 requireValue(policyText.split('\n')[1]===PROTOCOL.policy,'V05-ASSETS: policy version differs');
 const bridge=readJSON(refs.approval_bridge),old=loadApprovedEvidence();
 requireValue(bridge.schema_version==='N05-M07-APPROVAL-BRIDGE-0.1'&&bridge.from_criteria==='N05-M07-JUDGMENT-0.3'&&bridge.to_criteria===PROTOCOL.criteria&&bridge.new_user_approval===false&&bridge.whole_m07_user_final==='not_run'&&bridge.other_checks_user_final==='not_run','V05-APPROVAL: bridge scope differs');
 for(const [name,ref] of Object.entries(old.refs))requireValue(bridge.legacy_approval[name]?.sha256===ref.sha256&&bridge.legacy_approval[name]?.bytes===ref.bytes,'V05-APPROVAL: legacy approval binding differs');
 return refs;
 }catch(error){error.asset_field??='assets';throw error;}
}
function loadSubjectDetailBody(sourceId){
 try{
 const assets=loadAssets(),index=readJSON(assets.subjects_index);
 requireValue(index.schema_version==='N05-M07-OTHER-SUBJECTS-0.2'&&index.policy_version===PROTOCOL.policy,'V05-SUBJECTS: index version mismatch');
 const matches=index.subjects.filter(x=>x.source_id===sourceId);requireValue(matches.length===1,'V05-SUBJECTS: unknown/duplicate source');
 const row=matches[0],result={source_id:sourceId};
 for(const [key,name] of [['inputRef','input'],['outputRef','output'],['catalogRef','catalog'],['expectedRef','expected']]){
  result[key]=descriptor(row[name]);
  try{readArtifact(result[key],{roots:[ROOT]});}
  catch(error){error.asset_field='source.'+name;error.asset_ref=result[key];throw error;}
 }
 return result;
 }catch(error){error.source_id??=sourceId;throw error;}
}

export function loadAssets(...args){return detailSync('assets.load',()=>loadAssetsDetailBody(...args));}

export function loadSubject(...args){return detailSync('subject.load',()=>loadSubjectDetailBody(...args));}
