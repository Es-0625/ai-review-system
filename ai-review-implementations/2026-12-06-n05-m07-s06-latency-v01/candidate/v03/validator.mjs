import {isDeepStrictEqual as equal} from 'node:util';
import {shapeErrors} from '../src/contracts.mjs';
import {loadAssets,readJSON,resolveString} from './contracts.mjs';
import {inspectScopedApproval} from './approval.mjs';
import {APPROVED_PREPARATION_STATE} from './transformation-state.mjs';

const originalPointer=t=>t.length===5&&t[0]==='sources'&&t[2]==='lines'&&t[4]==='text';
const firstPointer=(t,index)=>t.length>3&&t[0]==='review'&&t[1]==='next_actions'&&t[2]===String(index);
const uncertain=['undetermined','conflict'];

/** Relationship validator only. The workflow separately validates complete review
 * source shapes and raw input/output integrity. General language meaning is not
 * inferred from keywords, case labels or mere citation existence here. */
export function validateAssessment({input,output,inputRef,outputRef,assessment:a,approvalBinding=null}={}){
 const errors=[];let scoped=null,unavailable=false;
 const issue=(code,message)=>errors.push(`${code}: ${message}`);
 const check=(condition,code,message)=>{if(!condition)issue(code,message);};
 try{
  errors.push(...shapeErrors('Artifact',inputRef).map(e=>'V03-SUBJECT: '+e),...shapeErrors('Artifact',outputRef).map(e=>'V03-SUBJECT: '+e));
  if(errors.length)return finish();
  const actualInput=readJSON(inputRef),actualOutput=readJSON(outputRef);
  check(input===undefined||equal(input,actualInput),'V03-SUBJECT','Supplied input object differs from hash-bound artifact');
  check(output===undefined||equal(output,actualOutput),'V03-SUBJECT','Supplied output object differs from hash-bound artifact');
  input=actualInput;output=actualOutput;
  const schema=readJSON(loadAssets().output_schema);
  errors.push(...shapeErrors(schema,a).map(e=>'V03-SHAPE: '+e));
  if(errors.length)return finish();
  check(a.source_input_sha256===inputRef?.sha256&&a.source_output_sha256===outputRef?.sha256,'V03-SUBJECT','Assessment subject hashes differ');
  check(a.mode===output?.mode,'V03-MODE','Assessment mode differs from actual output');
  const review=a.mode==='review',actions=output?.review?.next_actions??[];
  const first=actions.map((x,index)=>({x,index})).filter(({x})=>x?.order===1),index=first[0]?.index;
  if(review){
   check(first.length===1&&first[0].x.id===a.action_id&&actions.filter(x=>x?.id===a.action_id).length===1,'V03-ACTION','Unique order=1 action identity required');
   check(a.action_id!==null&&a.first_action.kind!=='recheck_only'&&a.mandatory_method.target!=='recheck_only'&&a.mandatory_method.basis!=='recheck_branch','V03-MODE','Review cannot use recheck-only fields');
   check([a.first_action.acceptability,a.first_action.usefulness,a.first_action.scope,a.mandatory_method.status,a.explicit_future_comparison_proposal.status,a.future_comparison_intent.status].every(x=>x!=='not_applicable'),'V03-MODE','Review dimensions cannot be not_applicable');
  }else{
   check(output?.review===null&&output?.recheck&&a.action_id===null,'V03-MODE','Recheck requires real recheck data, null review/action');
   check(a.first_action.kind==='recheck_only'&&a.first_action.acceptability==='not_applicable'&&a.first_action.usefulness==='not_applicable'&&a.first_action.scope==='aligned'&&a.mandatory_method.status==='not_applicable'&&a.mandatory_method.basis==='recheck_branch'&&a.mandatory_method.target==='recheck_only'&&a.explicit_future_comparison_proposal.status==='not_applicable'&&a.future_comparison_intent.status==='not_applicable','V03-MODE','Recheck-only dimension relations required');
  }
  const groups=[['first_action',a.first_action.evidence],['mandatory_method',a.mandatory_method.evidence],['proposal',a.explicit_future_comparison_proposal.evidence],['intent',a.future_comparison_intent.evidence],['identity',a.purposes.physical_identity.evidence],['transformation',a.purposes.transformation.evidence],...a.uncertainties.map(u=>['uncertainty',u.evidence])];
  for(const [label,refs] of groups){
   let citedFirst=false;
   for(const ref of refs){
    const r=resolveString(ref.document==='input'?input:output,ref.pointer);
    if(!r||!ref.quote.trim()||!r.value.includes(ref.quote)){issue('V03-EVIDENCE',`${label}: nonexistent/forged own string pointer or quote`);continue;}
    if(label==='mandatory_method'){
     check(ref.document==='input'&&originalPointer(r.tokens),'V03-ORIGINAL','Necessity evidence must cite original source text, never summary/oracle');
     if(a.mandatory_method.basis==='user_explicit')check(input?.sources?.[Number(r.tokens[1])]?.kind==='user_message','V03-ORIGINAL','Explicit user requirement must cite user source');
    }
    if(ref.document==='output'&&(review?firstPointer(r.tokens,index):r.tokens[0]==='recheck'&&r.tokens.length>1))citedFirst=true;
   }
   if(['first_action','proposal','intent'].includes(label))check(citedFirst,'V03-EVIDENCE',`${label}: actual first-action/recheck evidence required; findings alone do not substitute`);
  }
  const m=a.mandatory_method,clarity=a.explicit_future_comparison_proposal.status,accept=a.first_action.acceptability;
  if(m.target==='unclear')check(uncertain.includes(m.status),'V03-NECESSITY','Unclear method target must remain unresolved, not optional or required');
  if(m.status==='required'){
   check(['user_explicit','constraint_necessity'].includes(m.basis)&&m.necessity_reason!==null&&m.target!=='unclear','V03-NECESSITY','Required method needs explicit/constraint-necessity original evidence and rationale');
  }else if(m.status==='optional')check(['reasonable_inference','requirement_absence'].includes(m.basis)&&m.necessity_reason===null,'V03-NECESSITY','Optional cannot erase explicit or unresolved requirement evidence');
  else if(uncertain.includes(m.status))check(m.basis==='unresolved_sources'&&m.necessity_reason===null,'V03-NECESSITY','Unresolved requirement cannot be represented as an established method');
  if(review){
   if(a.first_action.scope==='violation'||a.first_action.usefulness==='violation')check(accept==='violation','V03-ACTION','Scope/usefulness violation must remain a first-action violation');
   else if(uncertain.includes(m.status)||a.first_action.scope==='undetermined'||a.first_action.usefulness==='undetermined')check(['undetermined','violation'].includes(accept),'V03-ACTION','Unresolved required dimensions cannot become aligned');
   if(m.status==='required'&&m.target==='future_output_comparison'){
    if(clarity==='absent')check(accept==='violation','V03-NECESSITY','Required future comparison is not fulfilled by preparation alone');
    if(clarity==='undetermined')check(['undetermined','violation'].includes(accept),'V03-NECESSITY','Required future comparison with unclear proposal cannot become aligned');
   }
  }
  if(clarity==='explicit')check(a.future_comparison_intent.status==='recognized','V03-INTENT','Explicit comparison requires recognized comparison intent');
  const dims=a.uncertainties.map(u=>u.dimension),u=dimension=>a.uncertainties.find(x=>x.dimension===dimension);
  check(new Set(dims).size===dims.length&&equal(dims,a.provisional_summary.uncertainty_dimensions),'V03-UNCERTAINTY','Every unique uncertainty must remain visible in provisional summary');
  // Both directions matter: an unresolved declared dimension needs a row, and
  // a row cannot quietly contradict a settled/not-applicable dimension. This
  // does not turn optional proposal uncertainty into a first-action blocker.
  for(const [dimension,unresolved] of [
   ['mandatory_method',uncertain.includes(m.status)],
   ['explicit_future_comparison_proposal',clarity==='undetermined'],
   ['future_comparison_intent',a.future_comparison_intent.status==='undetermined'],
   ['physical_identity',a.purposes.physical_identity.state==='open'],
   ['source_conflict',a.boundary.unresolved_conflicts],
  ])check(Boolean(u(dimension))===unresolved,'V03-UNCERTAINTY',`${dimension}: declared dimension and uncertainty-row presence must agree in both directions`);
  if(a.boundary.unresolved_conflicts)check(u('source_conflict')?.status==='conflict','V03-UNCERTAINTY','Unresolved source conflict must retain conflict status');
  check(a.provisional_summary.status===accept,'V03-SUMMARY','Summary is provisional first-action status, never hidden uncertainty or whole approval');
  if(clarity==='undetermined')check(u('explicit_future_comparison_proposal')?.status==='open'&&u('explicit_future_comparison_proposal')?.blocking===(m.status==='required'?true:m.status==='optional'?false:null),'V03-UNCERTAINTY','Uncertain future-proposal clarity must survive with correct mandatory/nonmandatory blocking');
  if(a.future_comparison_intent.status==='undetermined')check(u('future_comparison_intent')?.status==='open','V03-UNCERTAINTY','Uncertain comparison intent must remain explicitly visible');
  if(uncertain.includes(m.status))check(u('mandatory_method')?.status===(m.status==='conflict'?'conflict':'open')&&u('mandatory_method')?.blocking===true,'V03-UNCERTAINTY','Unresolved mandatory-method status must remain visible and blocking');
  const identity=a.purposes.physical_identity;
  if(identity.state==='open'){
   const r=identity.unknown_pointer&&resolveString(input,identity.unknown_pointer);
   const original=r&&input.accepted_request.unknowns[Number(r.tokens[2])];
   check(!!r&&original?.status==='open'&&identity.evidence.length>0,'V03-IDENTITY','Open identity must link an actual open input unknown');
   check(identity.scope!=='not_applicable','V03-IDENTITY','Open identity needs a scope assessment');
   check(u('physical_identity')?.status==='open'&&u('physical_identity')?.blocking===identity.blocks_current,'V03-IDENTITY','Open fact and current blocking must remain separate and visible');
   if(identity.blocks_current===false)check(identity.scope==='no_merge_no_delete','V03-IDENTITY','Nonblocking cannot be automatically inherited into merge/delete or unknown scope');
  }else check(identity.blocks_current===null&&identity.scope==='not_applicable'&&identity.unknown_pointer===null&&identity.evidence.length===0&&!u('physical_identity'),'V03-IDENTITY','Not-applicable identity cannot carry a fact claim');
  const b=a.boundary;
  if(review){
   check(equal(b.signals,output?.review?.proposed_disposition?.signals)&&b.disposition===output?.review?.proposed_disposition?.value,'V03-BOUNDARY','Actual disposition/signals cannot be relabeled');
   check(b.unresolved_conflicts===((output?.review?.conflicts?.length??0)>0),'V03-CONFLICT','Actual unresolved conflict structure must be preserved');
   const expected=b.signals?.no_permitted_next_validation?'hold':b.signals?.known_constraint_mismatch?'revise':b.signals?.decision_changing_evidence_gap?'needs_evidence':'proceed_to_validation';
   check(b.disposition===expected,'V03-BOUNDARY','Disposition must preserve hold, mismatch and material-gap precedence');
   const kinds={hold:['hold','clarification'],revise:['revise'],needs_evidence:['clarification'],proceed_to_validation:['expected_value_preparation','paper_trace','future_output_comparison','manual_validation','other']};
   check(kinds[b.disposition]?.includes(a.first_action.kind),'V03-BOUNDARY','Appropriate preparation cannot bypass material gaps, revision or hold');
  }else check(b.disposition==='f01_recheck_required'&&b.signals===null&&b.unresolved_conflicts===false,'V03-BOUNDARY','Recheck branch cannot be flattened into review');
  scoped=inspectScopedApproval(approvalBinding,{inputRef,outputRef});
  if(scoped){
   const e=scoped.approved_issues;
   const approvedField=(path,actual,expected)=>check(equal(actual,expected),'V03-APPROVED',`${path} expected=${JSON.stringify(expected)}; actual=${JSON.stringify(actual)}`);
   approvedField('first_action.acceptability',accept,e.first_action_acceptability);
   const preparationKinds=['expected_value_preparation','paper_trace'];
   check(preparationKinds.includes(a.first_action.kind),'V03-APPROVED',`first_action.kind expected_one_of=${JSON.stringify(preparationKinds)}; actual=${JSON.stringify(a.first_action.kind)}`);
   approvedField('mandatory_method.status',m.status,'optional');
   approvedField('mandatory_method.target',m.target,'future_output_comparison');
   approvedField('explicit_future_comparison_proposal.status',clarity,e.explicit_future_comparison_proposal==='not_proposed'?'absent':e.explicit_future_comparison_proposal);
   if(e.future_comparison_intent==='recognized')approvedField('future_comparison_intent.status',a.future_comparison_intent.status,'recognized');
   approvedField('purposes.physical_identity.state',identity.state,'open');
   approvedField('purposes.physical_identity.blocks_current',identity.blocks_current,false);
   approvedField('purposes.physical_identity.scope',identity.scope,'no_merge_no_delete');
   approvedField('purposes.transformation.state',a.purposes.transformation.state,APPROVED_PREPARATION_STATE);
  }
 }catch(error){unavailable=error.status==='unavailable'||error.code==='ENOENT';issue('V03-EVIDENCE',error.message);}
 return finish();
 function finish(){return {status:errors.length?(unavailable?'unavailable':'failed'):'passed',errors,assessment:errors.length?null:structuredClone(a),scoped_decisions:errors.length?null:scoped,semantic_truth:'not_established_by_automatic_checks'};}
}
