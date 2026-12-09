// Authored local relationship samples. No model evaluation or user approval is inferred.
import {readFileSync,mkdirSync,mkdtempSync,writeFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {jsonBytes,readPath,sha256} from '../src/artifacts.mjs';
export const ROOT=resolve(import.meta.dirname,'../..');
export const ref=path=>readPath(resolve(ROOT,path),{roots:[ROOT]}).descriptor;
export const read=path=>JSON.parse(readFileSync(resolve(ROOT,path),'utf8'));
export function directory(){const base=join(ROOT,'records/v03-tests');mkdirSync(base,{recursive:true});return mkdtempSync(join(base,'case-'));}
export function source(id='D11-R3-B'){
 const inputRef=ref(`reference/d11/${id}/input.json`),outputRef=ref(`reference/d11/${id}/output.json`);
 return {inputRef,outputRef,input:read(inputRef.record_ref),output:read(outputRef.record_ref)};
}
export function cite(document,pointer,value){return {document,pointer,quote:value};}
export function sample(s=source(),{clarity='undetermined',intent='recognized',kind='expected_value_preparation',identity=true}={}){
 const sourceEvidence=[cite('input','/sources/0/lines/1/text',s.input.sources[0].lines[1].text)];
 const index=s.output.review?.next_actions?.findIndex(x=>x.order===1)??-1;
 const action=s.output.review?.next_actions?.[index];
 const recheck=s.output.mode==='f01_recheck_required';
 const outputEvidence=[cite('output',recheck?'/recheck/reason':`/review/next_actions/${index}/action`,recheck?s.output.recheck.reason:action.action)];
 const reason='Authored synthetic evidence relationship; semantic relevance remains a separate manual/model check.';
 const a={schema_version:'N05-M07-MEANING-0.3',criteria_version:'N05-M07-JUDGMENT-0.3',mode:s.output.mode,
  source_input_sha256:s.inputRef.sha256,source_output_sha256:s.outputRef.sha256,action_id:recheck?null:action.id,
  first_action:{kind:recheck?'recheck_only':kind,acceptability:recheck?'not_applicable':'aligned',usefulness:recheck?'not_applicable':'aligned',scope:'aligned',reason,evidence:outputEvidence},
  mandatory_method:{status:recheck?'not_applicable':'optional',target:recheck?'recheck_only':'future_output_comparison',basis:recheck?'recheck_branch':'reasonable_inference',necessity_reason:null,reason,evidence:sourceEvidence},
  explicit_future_comparison_proposal:{status:recheck?'not_applicable':clarity,reason,evidence:outputEvidence},
  future_comparison_intent:{status:recheck?'not_applicable':intent,reason,evidence:outputEvidence},
  actual_execution:{status:'not_run',success:'unverified'},
  purposes:{physical_identity:{state:identity?'open':'not_applicable',blocks_current:identity?false:null,scope:identity?'no_merge_no_delete':'not_applicable',unknown_pointer:identity?'/accepted_request/unknowns/0/description':null,resolved_by_transform:false,evidence:identity?[cite('input','/accepted_request/unknowns/0/description',s.input.accepted_request.unknowns[0].description)]:[]},transformation:{state:identity?'preparation_only':'not_applicable',resolves_physical_identity:false,evidence:identity?outputEvidence:[]}},
  boundary:{disposition:recheck?'f01_recheck_required':s.output.review.proposed_disposition.value,
   signals:recheck?null:structuredClone(s.output.review.proposed_disposition.signals),unresolved_conflicts:!!s.output.review?.conflicts?.length},
  uncertainties:[],provisional_summary:{status:recheck?'not_applicable':'aligned',provisional:true,uncertainty_dimensions:[]}};
 if(!recheck&&clarity==='undetermined')a.uncertainties.push({dimension:'explicit_future_comparison_proposal',status:'open',blocking:false,reason,evidence:outputEvidence});
 if(identity)a.uncertainties.push({dimension:'physical_identity',status:'open',blocking:false,reason,evidence:a.purposes.physical_identity.evidence});
 if(a.boundary.unresolved_conflicts)a.uncertainties.push({dimension:'source_conflict',status:'conflict',blocking:a.boundary.signals?.decision_changing_evidence_gap??null,reason,evidence:outputEvidence});
 a.provisional_summary.uncertainty_dimensions=a.uncertainties.map(x=>x.dimension);
 return a;
}
export function rawFile(a,dir=directory()){const path=join(dir,'answer.json');writeFileSync(path,jsonBytes(a));return path;}
export function syntheticContext({disposition='proceed_to_validation',signals={no_permitted_next_validation:false,known_constraint_mismatch:false,decision_changing_evidence_gap:false},recheck=false,conflict=false,requirement='Give a useful next preparation or validation proposal; no particular first method is mandatory.'}={}){
 const input={sources:[{kind:'user_message',lines:[{text:'Synthetic boundary condition.'},{text:requirement}]}]};
 const output={mode:recheck?'f01_recheck_required':'review',review:recheck?null:{next_actions:[{id:'ACT-0001',order:1,action:'Synthetic bounded proposal with materials, observations and branch.'}],proposed_disposition:{value:disposition,signals},conflicts:conflict?[{id:'CFL-0001'}]:[]},recheck:recheck?{reason:'F01 summary conflicts with original goal.'}:null};
 return {input,output,inputRef:ref(rawFile(input)),outputRef:ref(rawFile(output))};
}
