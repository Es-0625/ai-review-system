import {existsSync, mkdirSync, mkdtempSync} from 'node:fs';
import {resolve, join} from 'node:path';
import {pathToFileURL} from 'node:url';
export {ArtifactStore, jsonBytes, sha256, readArtifact, readPath} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
export {strictParse} from '../../wholeflow-baseline-proposal-v01/contracts.mjs';

// A missing implementation falls back to its unchanged predecessor for the first RED run.
// Fixtures and transport in these tests are authored locally; no real model is invoked.
export const versionRoot=resolve(import.meta.dirname,'..');
export const workspace=resolve(import.meta.dirname,'../../../../../..');
export async function implementation(file,previous){
 const target=resolve(versionRoot,'routing',file);
 return import(pathToFileURL(existsSync(target)?target:resolve(import.meta.dirname,previous)).href);
}
export const ledgerAPI=await implementation('reply-ledger.mjs','../../wholeflow-proposal-v01/reply-ledger.mjs');
export const reviewAPI=await implementation('contract.mjs','../../wholeflow-routing-review-proposal-v01/contract.mjs');
export const source=(id,text)=>({id,kind:'user_message',synthetic:true,locator:'authored-local://routing/'+id,lines:[{n:1,text}]});
export const question=(id,text,options=[])=>({id,text,options,recommendation:null});
export const answer=(id,text,requires=[])=>({answer_id:id,topic:'authored local routing test',requires_answers:requires,source:source('S-'+id,text)});
export const quote=(s,text=s.lines[0].text,line=1)=>({source_id:s.id,line,quote:text});
export const noSelection=()=>({kind:'none',option_index:null,option_text:null,reason:'No ordinal selection is claimed.'});
export function unit(q,index,excerpt,status='provided_value',extra={}){
 return {unit_id:q.id+'/U'+String(index).padStart(2,'0'),question_excerpt:excerpt,activation:'active',parent_unit_ids:[],response_status:status,evidence_quotes:[],reason:'Authored local semantic annotation; not independently adjudicated.',...extra};
}
export function assignment(q,units,extra={}){
 return {question_id:q.id,relation:'direct',question_quote:q.text,answer_ids:['A1'],available_source_ids:[],reason:'Authored local mapping against exact source evidence.',ai_result:'provisionally_aligned',source_quotes:[],selection:noSelection(),units,coverage:'full',all_decisions_resolved:true,uncertainty_kind:'none',...extra};
}
export function fixture({questions=[question('Q1','공유 대상은 누구인가요?')],answers=[answer('A1','공유 대상은 회의 참석자입니다.')],initial_sources=[source('S0','로컬 처리와 외부 전송 금지를 유지한다.')],supplied=[]}={}){
 const ledger={schema_version:'M1-ANSWER-LEDGER-0.1',case_id:'AUTHORED-LOCAL-ROUTING-02',initial_sources,answer_ledger:answers};
 const turn={turn_id:'LOCAL-T1',output_sha256:'1'.repeat(64),questions,delivery:{status:'sent',receipt_ref:'AUTHORED-LOCAL-DELIVERY',questions_sha256:ledgerAPI.questionsSha256(questions)}};
 const args={ledger,supplied_answer_ids:supplied,turn};args.routing=ledgerAPI.routingRequest(args);
 const s=answers[0]?.source??initial_sources[0],e=quote(s);
 const row=assignment(questions[0],[unit(questions[0],1,questions[0].text,'provided_value',{evidence_quotes:[e]})],{answer_ids:answers.length?[answers[0].answer_id]:[],source_quotes:[e]});
 const response={schema_version:'M1-ROUTING-REVIEW-0.2',request_sha256:args.routing.request_sha256,assignments:[row],user_final:'not_run',approval_expanded:false};
 return {args,response,row};
}
export const check=f=>reviewAPI.validateRoutingReview({...f.args,response:f.response});
export function rebuild(f){
 f.args.turn.delivery.questions_sha256=ledgerAPI.questionsSha256(f.args.turn.questions);
 f.args.routing=ledgerAPI.routingRequest(f.args);f.response.request_sha256=f.args.routing.request_sha256;
}
export function tempProof(label){
 const base=resolve(versionRoot,'proof');mkdirSync(base,{recursive:true});return mkdtempSync(join(base,'routing-'+label+'-'));
}
