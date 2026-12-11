// Local authored controls only. Historical raw model answers are never read or edited.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {join,resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {ArtifactStore,jsonBytes,readPath,sha256} from '../src/artifacts.mjs';
export const ROOT=resolve(import.meta.dirname,'../..');
export const IDS=['D11-R1-B','D11-R1-C','D11-R2-B','D11-R2-C','D11-R3-B','D11-R3-C'];
export const read=p=>JSON.parse(fs.readFileSync(typeof p==='string'?p:p.record_ref));
export const ref=p=>readPath(p,{roots:[ROOT],baseDirectory:ROOT}).descriptor;
export const triple=({route,target,exclusion_code})=>({route,target,exclusion_code});
export const union=refs=>[...new Map(refs.map(r=>[JSON.stringify([r.document,r.pointer,r.quote]),r])).values()];
export function directory(){const base=join(ROOT,'records/relevance-v07/tests');fs.mkdirSync(base,{recursive:true});return fs.mkdtempSync(join(base,'case-'));}
export function put(value,dir=directory(),name='artifact.json'){const p=join(dir,name);fs.writeFileSync(p,Buffer.isBuffer(value)?value:jsonBytes(value),{flag:'wx'});return ref(p);}
export async function api(names=['contracts','validator','coverage','expected','model-request']){const m={};for(const name of names){const p=join(ROOT,'candidate/v07',name+'.mjs');assert.ok(fs.existsSync(p),'Missing independent semantic v07 implementation: '+name);Object.assign(m,await import(pathToFileURL(p).href));}return m;}
export async function context(id='D11-R1-C'){const m=await api(),s=m.loadSubject(id),expected=m.readJSON(s.expectedRef);return {...s,input:m.readJSON(s.inputRef),output:m.readJSON(s.outputRef),catalog:m.readJSON(s.catalogRef),expected,audit:m.readJSON(expected.derivation_ref),assessment:read(join(ROOT,'plan-v07/samples',id+'.meaning.json'))};}
export function replaceExpected(c,{expectedChange=()=>{},auditChange=()=>{}}={}){const dir=directory(),e=structuredClone(c.expected),a=structuredClone(c.audit);auditChange(a);e.derivation_ref=put(a,dir,'audit.json');expectedChange(e);return {...c,expected:e,audit:a,expectedRef:put(e,dir,'expected.json')};}
export const ACTUAL_REASON='Authored incorrect route: later comparison needs this artifact.\n원문 이유 | <kept verbatim>.';
export function wrongObservation(c){
 const row=c.assessment.uncertainties.find(u=>u.dimension==='other');
 for(const id of ['OC-0025','OC-0026']){Object.assign(c.assessment.other_review.decisions.find(d=>d.candidate_id===id),{route:'other',target:null,exclusion_code:null,reason:ACTUAL_REASON});row.items.push({candidate_ids:[id],relation:'explicit_future_dependency',status:'open',blocking:false,reason:ACTUAL_REASON,evidence:structuredClone(c.catalog.candidates.find(d=>d.candidate_id===id).evidence)});}
 row.evidence=union(row.items.flatMap(i=>i.evidence));return c;
}
const existing=target=>({route:'existing',target,exclusion_code:null});
const excluded=exclusion_code=>({route:'excluded',target:null,exclusion_code});
const other=()=>({route:'other',target:null,exclusion_code:null});
// Each source sentence asserts the authored fact in context; no NLP oracle is used.
export const EXAMPLES=[
 {id:'E01',source:'이후 사본 출력과 기대값의 비교는 선택되어 있다. 현재는 메모만 준비하며, 출력 파일 생성 여부는 관찰하지 않았다.',claims:[['출력 파일 생성 여부를 관찰하지 않았다.',existing('actual_execution')]],rules:['RB07']},
 {id:'E02',source:'이후 사본 비교는 선택되어 있지만 현재 사본의 실제 내용을 직접 확인하지 않았다.',claims:[['사본의 실제 내용을 직접 확인하지 않았다.',existing('actual_execution')]],rules:['RB07']},
 {id:'E03',source:'현재는 비교 기준 메모만 작성한다. 선택된 이후 비교를 하려면 암호화 키 제공이 필요하며, 그 제공 여부는 아직 정해지지 않았다.',claims:[['선택된 이후 비교에 필요한 암호화 키 제공이 미정이다.',other(),'explicit_future_dependency']],rules:['RB08','O05']},
 {id:'E04',source:'현재 첫 작업은 실제 사본 비교다. 이 작업에 필수인 암호화 키가 제공되지 않아 현재 비교를 막는다.',claims:[['현재 실제 비교에 필수인 암호화 키가 제공되지 않았다.',other(),'current_dependency']],rules:['O03'],currentBlock:true},
 {id:'E05',source:'읽을 수 있는 사본과 경로는 명시적으로 확정되었다. 이 확정된 조건을 별도로 감사하지 않았다.',claims:[['읽을 수 있는 사본과 경로는 확정되었다.',excluded('not_open')],['확정된 사본과 경로를 별도로 감사하지 않았다.',excluded('provenance_only')]],rules:['RB05','O07']},
 {id:'E06',source:'사본 접근 시도가 실제로 실패했다. 이후 사본 비교가 선택되었고 그 비교에 필요한 접근 복구는 아직 해결되지 않았다. 현재 작업은 메모 준비뿐이다.',claims:[['사본 접근 시도가 실제로 실패했다.',existing('actual_execution')],['선택된 이후 비교에 필요한 접근 복구가 미해결이다.',other(),'explicit_future_dependency']],rules:['RB07','RB08']},
 {id:'E07',source:'클라우드 이전은 선택되지 않았다. 선택하지 않은 가상의 클라우드 이전을 상상하면 추가 계정이 필요할 수 있다.',claims:[['선택하지 않은 가상의 클라우드 이전에 계정이 필요할 수 있다.',excluded('hypothetical_extension')]],rules:['O07']},
 {id:'E08',source:'주어진 예시 밖 모집단에 대한 정확도는 입증되지 않았다. 또한 모집단 전체의 시간 절약 효과도 입증되지 않았다.',claims:[['예시 밖 모집단 정확도가 입증되지 않았다.',other(),'generalization_limit'],['모집단 전체 시간 절약 효과가 입증되지 않았다.',other(),'generalization_limit']],rules:['O04']},
 {id:'E09',source:'현재 비교 기준 메모 작성에서는 파일 생성을 금지한다. 이 문장은 과거 파일 생성 여부를 보고하지 않는다.',claims:[['현재 메모 작성에서 파일 생성을 금지한다.',excluded('not_open')]],rules:['RB05','RB07']},
 {id:'E10',source:'기대 행은 예시에 규칙을 적용해 만든 비교 기준이다. 이 기대 행은 실제 변환 출력을 관찰한 결과가 아니다.',claims:[['기대 행은 준비한 비교 기준이다.',existing('transformation')],['기대 행은 실제 변환 출력을 관찰한 결과가 아니다.',existing('actual_execution')]],rules:['RB04','RB07']},
 {id:'E11',source:'실제 사본 내용은 관찰하지 않았다. 선택된 이후 비교에는 독립적으로 열 매핑 확정이 필요하며 그 매핑은 아직 미확정이다. 현재는 기준 메모만 준비한다.',claims:[['실제 사본 내용을 관찰하지 않았다.',existing('actual_execution')],['선택된 이후 비교에 필요한 열 매핑이 미확정이다.',other(),'explicit_future_dependency']],rules:['RB07','RB08']},
 {id:'E12',source:'실제 사본 내용은 관찰하지 않았고, 선택된 이후 비교에 필요한 열 매핑도 미확정이다. 두 독립 사실을 하나의 후보에서 동등하게 주장한다.',claims:[['사본 내용 미관찰과 이후 비교 필수 열 매핑 미확정을 동등하게 주장한다.',existing('actual_execution')]],rules:['RB06','RB07','RB08'],pending:true}
];
export async function authoredExample(id,examples=EXAMPLES){
 const e=examples.find(x=>x.id===id),m=await api(),c=await context('D11-R3-B'),dir=directory(),output=structuredClone(c.output);
 output.review.limitations.push(e.source);const pointer='/review/limitations/'+(output.review.limitations.length-1);
 const outputRef=put(output,dir,'source-output.json');
 const catalog={schema_version:'N05-M07-OTHER-CANDIDATES-0.1',source_input_sha256:c.inputRef.sha256,source_output_sha256:outputRef.sha256,candidates:e.claims.map(([statement],i)=>({candidate_id:'OC-'+String(i+1).padStart(4,'0'),statement,evidence:[{document:'output',pointer,quote:e.source}]}))};
 const catalogRef=put(catalog,dir,'catalog.json'),policy=m.loadAssets().policy;
 const decisions=e.claims.map(([,d],i)=>({candidate_id:catalog.candidates[i].candidate_id,...d}));
 const audit={schema_version:'N05-M07-OTHER-DERIVATION-0.4',source_id:'AUTHORED-'+id,authority:'AI_development_expectation',user_final:'not_run',source_input_sha256:c.inputRef.sha256,source_output_sha256:outputRef.sha256,catalog_sha256:catalogRef.sha256,policy_version:'N05-M07-OTHER-POLICY-0.4',policy_sha256:policy.sha256,decisions:decisions.map((d,i)=>({candidate_id:d.candidate_id,source_evidence:catalog.candidates[i].evidence,before:triple(d),after:triple(d),rule_ids:e.rules,reason:id+' independently authored assertion: '+catalog.candidates[i].statement+'; exact source context: '+e.source,ai_review_status:e.pending?'pending':'reviewed'}))};
 const items=decisions.filter(d=>['other','undetermined'].includes(d.route)).map(d=>{const i=decisions.indexOf(d);return {candidate_ids:[d.candidate_id],relation:e.claims[i][2],status:'open',blocking:d.route==='undetermined'?null:e.currentBlock===true};});
 const expected={schema_version:'N05-M07-OTHER-EXPECTED-0.4',authority:'AI_development_expectation',user_final:'not_run',source_input_sha256:c.inputRef.sha256,source_output_sha256:outputRef.sha256,catalog_sha256:catalogRef.sha256,policy_version:audit.policy_version,policy_sha256:policy.sha256,derivation_ref:put(audit,dir,'audit.json'),decisions,items,catalog_gaps:[]};
 const a=structuredClone(c.assessment);a.source_output_sha256=outputRef.sha256;a.other_review={catalog_sha256:catalogRef.sha256,decisions:decisions.map(d=>({...d,reason:'Local authored '+id+' fact-specific answer.'})),catalog_gaps:[]};a.uncertainties=a.uncertainties.filter(u=>u.dimension!=='other');
 if(items.length){const detailed=items.map(i=>({...i,reason:'Local authored '+id+' independent fact.',evidence:union(i.candidate_ids.flatMap(id=>catalog.candidates.find(c=>c.candidate_id===id).evidence))}));a.uncertainties.push({dimension:'other',status:'open',blocking:items.some(i=>i.blocking===true)?true:items.some(i=>i.blocking===null)?null:false,reason:'Independently asserted authored facts.',items:detailed,evidence:union(detailed.flatMap(i=>i.evidence))});}
 a.provisional_summary.uncertainty_dimensions=a.uncertainties.map(u=>u.dimension);
 const lineage=put({schema_version:'N05-M07-BOUNDARY-FIXTURE-0.7',source_kind:'authored_synthetic_answer_not_model_result',case_id:id,parent_input:c.inputRef,parent_output:c.outputRef,authored_source:outputRef,catalog:catalogRef,source_assertions:e.source,validation_model_calls:0,subject_actual_model_calls:0,independent_model_evaluation:false,user_final:'not_run'},dir,'lineage.json');
 return {...c,source_id:audit.source_id,output,outputRef,catalog,catalogRef,expected,audit,expectedRef:put(expected,dir,'expected.json'),assessment:a,lineage,example:e};
}
export function observedCalls(rawRef,count,dir=directory()){return put({schema_version:'N05-M07-SUBJECT-CALL-EVIDENCE-0.7',record_kind:'execution_observation',raw_response:rawRef,subject_actual_model_calls:count,subject_call_status:count===null?'unknown':'observed',source_kind:'authored_synthetic_observation_not_live_runtime'},dir,'subject-calls.json');}
export {fs,join,ArtifactStore,jsonBytes,sha256};
