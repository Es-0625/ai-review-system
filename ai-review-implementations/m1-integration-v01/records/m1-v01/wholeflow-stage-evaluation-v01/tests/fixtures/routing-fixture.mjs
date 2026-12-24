import {readFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {prepared as oldPrepared} from './failure-fixture.mjs';
import {routingHoldPolicyRef} from '../../controller/routing-hold-policy.mjs';
import {policyRef as failurePolicyRef} from '../../controller/policy.mjs';

// Explicit authored simulation through real providers, adapters, replay and Worker.
// These fixtures demonstrate control behavior; they do not establish natural-language truth.
export function prepared(config={}){
 let slot=null;
 const priorBefore=config.beforeLocal,priorTransform=config.transform;
 const p=oldPrepared({...config,beforeLocal:async x=>{slot=x.ctx.slot;await priorBefore?.(x);},transform:(role,value,input,index)=>{
  if(role==='answer_routing'){
   value.schema_version='M1-ROUTING-REVIEW-0.2';
   const held=config.hold?.(slot)??false;
   for(const a of value.assignments){
    const answer=input.request.eligible_answers[0],quotes=answer?[{source_id:answer.source.id,line:answer.source.lines[0].n,quote:answer.source.lines[0].text}]:[];
    Object.assign(a,{units:[{unit_id:a.question_id+'/U01',question_excerpt:a.question_quote,activation:'active',parent_unit_ids:[],response_status:held?'scope_uncertain':answer?'provided_value':'not_addressed',evidence_quotes:quotes,reason:'Authored control fixture; no automatic semantic truth.'}],
     coverage:held?'uncertain':answer?'full':'none',all_decisions_resolved:!held&&!!answer,uncertainty_kind:held?'semantic_scope':'none'});
    if(held)Object.assign(a,{relation:'unavailable',answer_ids:[],available_source_ids:[],source_quotes:[],ai_result:'undetermined'});
   }
  }
  return priorTransform?.(role,value,input,index)??value;
 }});
 Object.assign(p.plan,{f01_profile:JSON.parse(readFileSync(resolve(import.meta.dirname,'../../../wholeflow-f01-n05-stage-wiring-v01/profile.json'))),f01_output_schema:JSON.parse(readFileSync(resolve(import.meta.dirname,'../../../wholeflow-f01-stage-contract-v01/schema/output.json'))),n05_plan_directory:resolve(import.meta.dirname,'../../n05/plan')});
 const closure=JSON.parse(readFileSync(resolve(import.meta.dirname,'../../source-manifest.json'),'utf8'));
 p.args.sourceManifestRef=p.store.append('routing-boundary-source-manifest',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[p.code,...closure.files]});
 Object.assign(p.plan,{source_manifest:p.args.sourceManifestRef,independent_failure_policy:failurePolicyRef,routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2'});
 p.args.planRef=p.store.append('routing-boundary-plan',p.plan);
 p.args.permissionRef=p.store.append('routing-boundary-permission',{...p.read(p.args.permissionRef),independent_failure_policy:failurePolicyRef,routing_hold_policy:routingHoldPolicyRef,routing_schema:'M1-ROUTING-REVIEW-0.2',closed_trial_resume:false,R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false});
 Object.assign(p.control,{plan:p.args.planRef,permission:p.args.permissionRef,source_manifest:p.args.sourceManifestRef});p.saveControl();
 Object.assign(p.policy,{plan:p.args.planRef,permission:p.args.permissionRef,source_manifest:p.args.sourceManifestRef});p.args.policyRef=p.store.append('routing-boundary-observation-policy',p.policy);
 return p;
}
