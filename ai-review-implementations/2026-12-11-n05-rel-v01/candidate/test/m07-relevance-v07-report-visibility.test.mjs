import test from 'node:test';
import assert from 'node:assert/strict';
import {api,context,directory,put,read,fs} from './m07-relevance-v07-fixtures.mjs';

const hostile='<b>HTML-like</b>\n<div hidden>candidate-owned reason must stay visible</div>\n```text\nvisible backtick text\n```\n[reason link](https://example.invalid/)';
const fenceFor=text=>'`'.repeat(Math.max(3,...(text.match(/`+/g)??[]).map(s=>s.length+1)));
const hasLiteralBlock=(md,text)=>{const fence=fenceFor(text);return md.includes(fence+'text\n'+text+'\n'+fence);};

test('B11 passing report visibly preserves all model/source free text and multiline markers',async()=>{
 const m=await api(['workflow','report','diagnostics']),c=await context(),a=c.assessment;
 a.first_action.reason=hostile+' first-action';
 for(const field of ['mandatory_method','explicit_future_comparison_proposal','future_comparison_intent'])a[field].reason=hostile+' '+field;
 for(const [i,d]of a.other_review.decisions.entries())d.reason=hostile+' decision-'+i;
 for(const [i,row]of a.uncertainties.entries()){row.reason=hostile+' row-'+i;for(const [j,item]of (row.items??[]).entries())item.reason=hostile+' item-'+j;}
 const answer=put(a),r=m.runLocalV07({sourceId:c.source_id,answerFile:answer.record_ref,directory:directory()});
 assert.equal(r.status,'passed',JSON.stringify(r));const report=read(r.report),md=fs.readFileSync(r.report_markdown.record_ref,'utf8');assert.equal(m.validateReport(report,md).status,'passed');
 // Automatic gates do not grade reason semantics; rendering must still make
 // every accepted literal string visible instead of allowing Markdown/HTML.
 const reasons=[a.first_action.reason,...['mandatory_method','explicit_future_comparison_proposal','future_comparison_intent'].map(f=>a[f].reason),...a.other_review.decisions.map(d=>d.reason),...a.uncertainties.flatMap(row=>[row.reason,...(row.items??[]).map(i=>i.reason)])];
 for(const reason of reasons)assert.ok(hasLiteralBlock(md,reason),'Accepted reason must be a complete safely sized literal block: '+reason.split('\n').at(-1));
 for(const candidate of report.candidates){assert.ok(hasLiteralBlock(md,candidate.statement));for(const e of candidate.evidence)assert.ok(hasLiteralBlock(md,e.document+' '+e.pointer+': '+e.quote));}
 assert.deepEqual(read(r.raw_response),a);assert.equal(report.assessment.first_action.reason,a.first_action.reason);
 assert.ok(md.includes('[Original input](<'+report.subjects.input.record_ref+'>)'),'artifact links remain clickable Markdown');
 assert.equal(report.user_final,'not_run');assert.equal(report.actual_model_calls,0);
 assert.equal(report.schema_version,'N05-M07-LOCAL-REPORT-0.7');assert.ok(md.startsWith('# M07 0.7 local authored-answer report\n'));assert.equal(m.validateReport(report,md.replace('# M07 0.7','# M07 0.6')).status,'failed');
 for(const status of ['failed','unavailable']){const diagnostic=m.renderDiagnostics({status,subject_actual_model_calls:0,subject_call_status:'observed'});assert.ok(diagnostic.startsWith('# M07 0.7 private validation diagnostics\n'));assert.ok(diagnostic.includes('status='+status+';'));assert.ok(diagnostic.includes('user_final=not_run'));}
});
