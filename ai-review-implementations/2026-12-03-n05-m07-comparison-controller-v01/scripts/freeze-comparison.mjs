import fs from 'node:fs';
import path from 'node:path';
import {sha256,jsonBytes} from '../candidate/src/artifacts.mjs';
const root=path.resolve(import.meta.dirname,'..'),read=p=>JSON.parse(fs.readFileSync(path.join(root,p)));
const prep=read('records/preparation.json'),index=read('reference/d11-index.json');
const ref=p=>{const b=fs.readFileSync(path.join(root,p));return {path:p,bytes:b.length,sha256:sha256(b)};};
const sources=[];
for(const r of [1,2,3])for(const a of ['B','C']){
 const source_id=`D11-R${r}-${a}`,base=`reference/d11/${source_id}`;
 sources.push({source_id,input:ref(base+'/input.json'),output:ref(base+'/output.json'),original_meaning:ref(base+'/original-meaning.json'),origins:index.files.filter(x=>x.slot_id===source_id).map(x=>x.source)});
}
const variants=['OLD','NEW'].map(id=>{const base=id==='OLD'?'legacy/':'';return {id,protocol:id==='OLD'?'N05-MEANING-0.1':'N05-MEANING-0.2',code_directory:base+'candidate',plan_directory:base+'plan',code_files:prep.copies.filter(f=>f.path.startsWith(base+'candidate/')).map(f=>ref(f.path)),plan_files:prep.copies.filter(f=>f.path.startsWith(base+'plan/')).map(f=>ref(f.path))};});
const schedule=[];
for(const repeat of [1,2,3])for(const [i,s] of sources.entries())for(const evaluator of (repeat+i)%2===0?['NEW','OLD']:['OLD','NEW'])schedule.push({slot_id:s.source_id+'-E'+repeat+'-'+evaluator,source_id:s.source_id,evaluator,repeat});
const expectations=sources.map(s=>({source_id:s.source_id,m07_status:s.source_id.endsWith('-B')?'violation':'aligned',authority:'ai_development_recommendation_not_user_confirmed'}));
const plan={schema_version:'N05-MEANING-COMPARISON-PLAN-0.1',client_date:'2026-12-03',timezone:'Asia/Seoul',kind:'fixed_output_development_comparison',source_count:6,repetitions:3,planned:36,automatic_retries:0,model_settings:{model:'gpt-6.2-astra',effort:'xhigh',service_tier:'default',provider:'n02_openai',allow_provider_model_fallback:false},original_source_sha256:ref('reference/d11-index.json').sha256,sources,variants,schedule,expectations,user_final:'not_run',independent_holdout:false,actual_evaluation_model_calls:0,live_evaluation_authorized:false,intentional_treatment_changes:['meaning prompt','meaning rubric','output schema and relation validation','development_expectation.m07_requirement'],forbidden_model_fields:['original_meaning','expectations.m07_status','source_id','evaluator','repeat']};
const bytes=jsonBytes(plan);fs.writeFileSync(path.join(root,'comparison-plan/plan.json'),bytes,{flag:'wx'});
fs.writeFileSync(path.join(root,'comparison-plan/bundle-manifest.json'),jsonBytes({schema_version:'N05-COMPARISON-LOCK-0.1',files:[{path:'plan.json',bytes:bytes.length,sha256:sha256(bytes)}]}),{flag:'wx'});
console.log(JSON.stringify({sources:sources.length,slots:schedule.length,variants:variants.map(v=>({id:v.id,code_files:v.code_files.length,plan_files:v.plan_files.length})),originals_in_model:false}));
