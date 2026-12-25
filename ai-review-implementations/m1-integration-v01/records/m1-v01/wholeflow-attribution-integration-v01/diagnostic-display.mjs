import {renderFailureDiagnostic} from '../wholeflow-f01-attribution-diagnostics-v01/observation.mjs';
export function reportDiagnostic(observation,integrityLost=false){
 const d=structuredClone(observation?.failure_diagnostic??null);if(!d)return null;
 if(integrityLost){d.status='unavailable';d.primary_cause=null;d.checks=null;d.guards=null;d.error={code:'REPORT_EVIDENCE_INTEGRITY',message:'Diagnostic dependencies no longer match their preserved bytes.'};}
 return d;
}
export function renderDiagnosticSection(report){
 // A protocol failure may precede creation of the first F01 turn/diagnostic.
 // Display that absence as unverified; do not invent a semantic cause.
 const rows=report.rows.filter(row=>row.failure_diagnostic!==null||
  (row.arm==='candidate'&&['invalid','unavailable'].includes(row.status)&&row.conversation));
 return ['','<!-- F01-ATTRIBUTION-DIAGNOSTICS-0.1 -->','## F01 중간 실패 진단','',
  '근거 연결 검사와 원출력 의미 판단은 별개입니다. 이 표시는 최종 N05 보고서 채택이나 다음 실행 권한이 아닙니다.','',
  ...(rows.length?rows.flatMap(row=>['### '+row.slot_id,'',renderFailureDiagnostic(row),'']):['해당하는 F01 중간 실패 진단 없음.','']),
  '<!-- END-F01-ATTRIBUTION-DIAGNOSTICS-0.1 -->',''].join('\n');
}
