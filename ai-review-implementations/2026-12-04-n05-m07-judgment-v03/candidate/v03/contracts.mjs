import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {strictParse} from '../src/contracts.mjs';
import {readArtifact,readPath,EvidenceError,sha256} from '../src/artifacts.mjs';

export const ROOT=resolve(import.meta.dirname,'../..');
export const PROTOCOL=Object.freeze({criteria:'N05-M07-JUDGMENT-0.3',meaning:'N05-M07-MEANING-0.3',request:'N05-M07-LOCAL-REQUEST-0.3',validation:'N05-M07-LOCAL-VALIDATION-0.3',validator:'N05-M07-RELATIONSHIPS-0.3',record:'N05-M07-LOCAL-RECORD-0.3',report:'N05-M07-LOCAL-REPORT-0.3'});
// The local code is the trust root. The data file cannot supply its own new pins.
const PINS_SHA256='da4cbb0531ae27e8b576b28f0d9774ecb0a51f4ca1ec48b0781b12ee8b72e561';
export function requireValue(condition,message){if(!condition)throw new EvidenceError(message);}
function pins(){const bytes=readFileSync(new URL('./pins.json',import.meta.url));requireValue(sha256(bytes)===PINS_SHA256,'v03 canonical asset/approval pins changed');return strictParse(bytes);}
export const descriptor=pin=>({record_ref:resolve(ROOT,pin.path),sha256:pin.sha256,bytes:pin.bytes});
export const readJSON=ref=>strictParse(readArtifact(ref,{roots:[ROOT]}));
export const pathDescriptor=path=>readPath(path,{roots:[ROOT],baseDirectory:ROOT}).descriptor;
export function loadAssets(){
 const result={};
 for(const [name,pin] of Object.entries(pins().assets)){
  const ref=descriptor(pin),bytes=readArtifact(ref,{roots:[ROOT]});
  if(name==='output_schema'){
   const schema=strictParse(bytes);requireValue(schema.title===PROTOCOL.meaning&&schema.properties?.schema_version?.const===PROTOCOL.meaning&&schema.properties?.criteria_version?.const===PROTOCOL.criteria,'v03 schema protocol markers differ');
  }else{
   const text=new TextDecoder('utf-8',{fatal:true}).decode(bytes);requireValue(text.startsWith(PROTOCOL.criteria+' | '),'v03 prompt criteria marker missing');
   if(['meaning_prompt','rubric'].includes(name))requireValue(text.split('\n')[0].includes(PROTOCOL.meaning),'v03 meaning prompt protocol marker missing');
  }
  result[name]=ref;
 }
 return result;
}
export function loadApprovedEvidence(){
 const refs=Object.fromEntries(Object.entries(pins().approval).map(([name,pin])=>[name,descriptor(pin)]));
 for(const ref of Object.values(refs))readArtifact(ref,{roots:[ROOT]});
 const approval=readJSON(refs.approval),evidence=readJSON(refs.evidence);
 requireValue(approval.schema_version==='N05-M07-SCOPED-USER-DECISIONS-0.1'&&approval.source_kind==='explicit_current_user_message'&&approval.decision_status==='approved','Current scoped approval format/status invalid');
 requireValue(evidence.criteria_version===PROTOCOL.criteria&&evidence.record_kind==='approved_issue_adjudication_not_model_reevaluation','Approved expectation criteria/evidence kind invalid');
 return {refs,approval,evidence};
}
// RFC6901 own string leaves only; no prototype members, array aliases or malformed escapes.
export function resolveString(value,pointer){
 if(typeof pointer!=='string'||!pointer.startsWith('/')||/~(?![01])/u.test(pointer))return null;
 const tokens=pointer.slice(1).split('/').map(t=>t.replace(/~1/g,'/').replace(/~0/g,'~'));
 let at=value;
 for(const token of tokens){
  if(at===null||typeof at!=='object'||!Object.hasOwn(at,token))return null;
  if(Array.isArray(at)&&(!/^(0|[1-9][0-9]*)$/u.test(token)||!Number.isSafeInteger(Number(token))||Number(token)>=at.length))return null;
  at=at[token];
 }
 return typeof at==='string'?{tokens,value:at}:null;
}
