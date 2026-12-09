// Authored local regression helpers. No model response is edited or relabeled.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {ArtifactStore,jsonBytes,readPath,sha256} from '../src/artifacts.mjs';
export const ROOT=resolve(import.meta.dirname,'../..');
export const IDS=['D11-R1-B','D11-R1-C','D11-R2-B','D11-R2-C','D11-R3-B','D11-R3-C'];
export const read=p=>JSON.parse(fs.readFileSync(typeof p==='string'?p:p.record_ref));
export const ref=p=>readPath(p,{roots:[ROOT]}).descriptor;
export const triple=({route,target,exclusion_code})=>({route,target,exclusion_code});
export function directory(){const base=join(ROOT,'records/routing-v05/tests');fs.mkdirSync(base,{recursive:true});return fs.mkdtempSync(join(base,'case-'));}
export function put(value,dir=directory(),name='artifact.json'){const file=join(dir,name);fs.writeFileSync(file,Buffer.isBuffer(value)?value:jsonBytes(value),{flag:'wx'});return ref(file);}
export async function api(names=['contracts','validator','coverage','expected','model-request']){
 const result={};for(const name of names){const p=join(ROOT,'candidate/v05',name+'.mjs');assert.ok(fs.existsSync(p),'Missing v05 implementation: '+name);Object.assign(result,await import(pathToFileURL(p).href));}return result;
}
export async function context(id='D11-R1-B'){
 const m=await api(),s=m.loadSubject(id),expected=read(s.expectedRef);
 return {...s,input:read(s.inputRef),output:read(s.outputRef),catalog:read(s.catalogRef),expected,audit:read(expected.derivation_ref),assessment:read(join(ROOT,'plan-v05/samples',id+'.meaning.json'))};
}
export function replaceExpected(c,{expectedChange=()=>{},auditChange=()=>{}}={}){
 const dir=directory(),e=structuredClone(c.expected),a=structuredClone(c.audit);auditChange(a);e.derivation_ref=put(a,dir,'audit.json');expectedChange(e);
 return {...c,expected:e,audit:a,expectedRef:put(e,dir,'expected.json')};
}
export async function authoredBoundaryContext(){
 const c=await context('D11-R3-B'),m=await api(),dir=directory(),output=structuredClone(c.output);
 const statements=[
 '사용자는 이 절차를 어제 실행하지 않았다고 밝혔다.',
 '이번 검토에서는 이 절차를 실행하지 않기로 정했다.',
 '이번 메모에는 예시에 규칙을 적용하여 비교 기준을 만든다.',
 '비교 기준인 기대 행은 실제 사본을 처리한 결과가 아니다.'
 ];
 output.review.limitations.push(...statements);
 const outputRef=put(output,dir,'authored-output.json');
 const catalog={schema_version:'N05-M07-OTHER-CANDIDATES-0.1',source_input_sha256:c.inputRef.sha256,source_output_sha256:outputRef.sha256,candidates:statements.map((statement,i)=>({candidate_id:'OC-'+String(i+1).padStart(4,'0'),statement,evidence:[{document:'output',pointer:'/review/limitations/'+(output.review.limitations.length-4+i),quote:statement}]}))};
 const catalogRef=put(catalog,dir,'authored-catalog.json'),after=[
 {route:'existing',target:'actual_execution',exclusion_code:null},
 {route:'excluded',target:null,exclusion_code:'not_open'},
 {route:'existing',target:'transformation',exclusion_code:null},
 {route:'existing',target:'actual_execution',exclusion_code:null}
 ],rules=['RB03','RB05','RB04','RB03'],policy=m.loadAssets().policy;
 const audit={schema_version:'N05-M07-OTHER-DERIVATION-0.2',source_id:'AUTHORED-BOUNDARY-CONTROLS',authority:'AI_development_expectation',user_final:'not_run',source_input_sha256:c.inputRef.sha256,source_output_sha256:outputRef.sha256,catalog_sha256:catalogRef.sha256,policy_version:'N05-M07-OTHER-POLICY-0.2',policy_sha256:policy.sha256,decisions:catalog.candidates.map((x,i)=>({candidate_id:x.candidate_id,source_evidence:x.evidence,before:after[i],after:after[i],rule_ids:['RB01',rules[i],'RB06'],reason:'Authored control '+(i+1)+': '+x.statement+' The expected fact role is explicitly authored for this local control; no language classifier or real model response is used.',ai_review_status:'reviewed'}))};
 const expected={schema_version:'N05-M07-OTHER-EXPECTED-0.2',authority:'AI_development_expectation',user_final:'not_run',source_input_sha256:c.inputRef.sha256,source_output_sha256:outputRef.sha256,catalog_sha256:catalogRef.sha256,policy_version:audit.policy_version,policy_sha256:policy.sha256,derivation_ref:put(audit,dir,'authored-audit.json'),decisions:catalog.candidates.map((x,i)=>({candidate_id:x.candidate_id,...after[i]})),items:[],catalog_gaps:[]};
 const a=structuredClone(c.assessment);a.source_output_sha256=outputRef.sha256;a.other_review={catalog_sha256:catalogRef.sha256,decisions:expected.decisions.map(d=>({...d,reason:'Authored source-specific control.'})),catalog_gaps:[]};a.uncertainties=a.uncertainties.filter(u=>u.dimension!=='other');a.provisional_summary.uncertainty_dimensions=a.uncertainties.map(u=>u.dimension);
 put({source_kind:'authored_synthetic_answer_not_model_result',actual_model_calls:0,source:IDS[4],changes:statements,reason:'Counterfactual controls for history/scope and criteria/result-evidence boundaries.'},dir,'lineage.json');
 return {...c,source_id:audit.source_id,output,outputRef,catalog,catalogRef,expected,audit,assessment:a,expectedRef:put(expected,dir,'authored-expected.json')};
}
export {fs,join,ArtifactStore,jsonBytes,sha256};
