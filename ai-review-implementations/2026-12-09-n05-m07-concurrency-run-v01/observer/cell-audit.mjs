export function auditCell(evidence={}){
 const {started,tap,lifecycle,trace,clock,exposure,protection,native_reports,provider_calls,closed}=evidence;
 const required={tap,lifecycle,trace,clock,exposure,protection,native_reports};
 const absent=Object.entries(required).filter(([,value])=>!value).map(([key])=>key);
 const incomplete=Object.entries(required).filter(([,value])=>value&&!value.complete).map(([key])=>key);
 const issues=[...absent.map(gate=>({code:'EVIDENCE_ABSENT',gate})),...incomplete.map(gate=>({code:'EVIDENCE_INCOMPLETE',gate}))];
 if(tap&&tap.passed!==43)issues.push({code:'EXACT_43_PASSES_REQUIRED',passed:tap.passed??null});
 if(provider_calls!==0)issues.push({code:'PROVIDER_ZERO_NOT_ESTABLISHED',observed:provider_calls??null});
 if(!closed||!lifecycle?.closed)issues.push({code:'CELL_NOT_CLOSED'});
 const evidence_status=absent.length===Object.keys(required).length?'unavailable':issues.length?'partial':'complete';
 let execution_outcome='unknown';
 if(started===false)execution_outcome='not_run';
 else if(tap?.failed||lifecycle?.failed)execution_outcome='failed';
 else if(lifecycle?.aborted)execution_outcome='aborted';
 else if(tap?.complete&&tap.passed===43&&lifecycle?.complete)execution_outcome='passed';
 const actualExposure=exposure?.exposure??'unavailable';
 return {execution_outcome,evidence_status,exposure:actualExposure,can_continue:execution_outcome==='passed'&&evidence_status==='complete'&&['serial_isolated','concurrent_overlap_valid'].includes(actualExposure),issues};
}
