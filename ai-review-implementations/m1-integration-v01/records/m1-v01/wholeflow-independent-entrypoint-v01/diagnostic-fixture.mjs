// Source-derived W2 failure shape. Authored data only, never a live result.
// Completed conversation exists; finishTrace/first coupling failed before observation.
export function diagnosticFixture(w,f,quality,calls){
 const reason='Authored finishTrace persistence failure before final observation';
 f.rows[0].observation={observation_status:'unavailable',quality_status:'not_run',product_adoption:'not_run',report_delivery:{status:'not_run',reason:'No verified final-review user delivery'},render_check:{status:'unavailable',reason},next_independent_case:{allowed:false,reason},user_final:'not_run',approval_expanded:false,R3_B:'undetermined',M1_complete:false};
 delete f.rows[0].validation;f.rows[0].actual_model_calls=calls;
 const row=f.reportValue.rows[0];
 // Fallback history contains neither flag. Neither the report fixture nor the
 // tested validator may synthesize false fields to make the evidence pass.
 delete row.same_conversation_continuation;delete row.blocked_output_downstream_use;
 Object.assign(row,{quality_status:quality,product_adoption:'blocked',report_delivery:{status:'not_run',reason:'No actual user-report delivery observed'},render_check:{status:'not_run',reason:'Product meaning gate stopped before rendering'},recorded_next_independent_case:f.rows[0].observation.next_independent_case,next_independent_case:{allowed:false,reason},recorded_validation:null,recorded_actual_model_calls:calls,actual_model_calls:calls});
 f.reportValue.quality_counts={provisionally_aligned:0,violation:quality==='violation'?1:0,undetermined:quality==='undetermined'?1:0,not_run:155};f.reportValue.actual_model_calls=calls;
 f.refresh();const evaluation=JSON.parse(w.read(f.evaluation.artifact));evaluation.actual_model_calls=calls;
 f.evaluation.artifact=w.record('diagnostic-evaluation',evaluation);f.evaluation.result=w.realm(evaluation);f.reportValue.evaluation=f.evaluation.artifact;
 f.report.json=w.record('diagnostic-report',f.reportValue);f.report.report=w.realm(f.reportValue);
 return f;
}
