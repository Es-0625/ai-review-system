import assert from 'node:assert/strict';
import {inspectFinalReport as prior} from './final-base.mjs';
import {inspectF01Failure} from '../observation/f01-diagnostics.mjs';
import {readArtifact} from '../../wholeflow-stage-evaluation-v01/n05/src/artifacts.mjs';
import {inspectSlotBinding} from '../wiring/slot-binding.mjs';
import {renderDiagnosticSection} from '../diagnostic-display.mjs';
import {inspectWiring} from '../wiring/bindings.mjs';
import {inspectExpectationSidecar} from '../observation/expectation-sidecar.mjs';
import {renderWholeflowReport} from '../controller/report.mjs';
export async function inspectFinalReport(value){
 const {args,evaluation,saved}=value,base=prior(value),read=ref=>JSON.parse(readArtifact(ref,{roots:args.roots}));
 const plan=read(args.planRef),e=read(evaluation.artifact),r=read(saved.json),w=inspectWiring(args,plan);
 const deps=r.report_integrity.dependencies.map(x=>x.ref),captured=new Set(deps.map(x=>JSON.stringify(x)));
 const requireRef=ref=>assert.ok(captured.has(JSON.stringify(ref)),'Integrated evidence missing from report: '+ref?.record_ref);
 for(const ref of w.consumed_refs)requireRef(ref);
 for(const doc of [e,r]){assert.deepEqual(doc.attribution_profile,plan.attribution_profile);assert.deepEqual(doc.attribution_sources,plan.attribution_sources);}
 for(let i=0;i<r.rows.length;i++){
  const row=r.rows[i],original=e.rows[i];assert.deepEqual(row.attribution_summary,original.attribution_summary??null);
  assert.deepEqual(row.recorded_failure_diagnostic,original.observation?.failure_diagnostic??null);
  if(original.validation){
   const v=read(original.validation);assert.deepEqual(v.attribution_summary,original.attribution_summary);
   if(row.status!=='unavailable'){
    const c=inspectSlotBinding({slot:plan.schedule[i],conversationRef:original.conversation,originalFactoryRef:v.transport_summary,promptSummaryRef:v.prompt_summary,
      attributionSummaryRef:v.attribution_summary,expectedAttributionBinding:v.attribution_wiring,expectedBinding:v.wiring,executionDirectory:args.directory,roots:args.roots});
    for(const ref of c.consumed_refs)requireRef(ref);
   }
  }
  if(original.observation?.failure_diagnostic){
   const diagnostic=await inspectF01Failure({conversationRef:original.conversation,roots:args.roots});
   assert.deepEqual(row.failure_diagnostic,diagnostic,'Saved diagnostic differs from independent evidence replay');
   assert.deepEqual(row.secondary_observation_errors,original.observation.secondary_observation_errors??[]);
   for(const ref of diagnostic.evidence)requireRef(ref);
   assert.equal(row.next_independent_case.allowed,false);assert.notEqual(row.status,'valid');assert.equal(row.quality_status,'not_run');
  }else{assert.equal(row.failure_diagnostic,null);assert.deepEqual(row.secondary_observation_errors,[]);}
 }
 assert.ok(readArtifact(saved.markdown,{roots:args.roots}).toString('utf8').endsWith(renderDiagnosticSection(r)),'Diagnostic Markdown differs from saved structured fields');
 const sidecar=inspectExpectationSidecar(value);
 assert.equal(readArtifact(saved.markdown,{roots:args.roots}).toString('utf8'),renderWholeflowReport(r),'Final Markdown differs from structured report');
 for(const ref of [...sidecar.consumed_refs,saved.base,saved.sidecar,...deps,saved.json,saved.markdown,evaluation.artifact])readArtifact(ref,{roots:args.roots});
 return {...base,attribution_integration:'passed',diagnostic_replay:'passed',expectation_replay:'passed',actual_new_model_calls:0,live_execution_authorized:false};
}
