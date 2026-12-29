/** Read current actual material or submit an explicit host-authored draft. No gold input. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {inspectAssessmentRequest,submitAssessment} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/host-assessment.mjs';
import {descriptor,read,bytes} from '../../../ai-review-implementations/m1-integration-v01/records/m1-v01/wholeflow-attribution-regression-live-v02/core.mjs';
const H=path.dirname(fileURLToPath(import.meta.url));
const options=read(path.join(H,'evaluation-options-v01.json'));
const prepared=read(options.preparationRef.record_ref),run=prepared.run_directory;
const [command,id,draftName]=process.argv.slice(2);
if(command==='status'){
 const directories=fs.existsSync(path.join(run,'observations'))?fs.readdirSync(path.join(run,'observations')).sort():[];
 const accepted=directories.filter(n=>fs.existsSync(path.join(run,'observations',n,'accepted-provisional-observation.json')));
 const pending=directories.filter(n=>fs.existsSync(path.join(run,'observations',n,'assessment-request.json'))&&!fs.existsSync(path.join(run,'observations',n,'host-submission.json')));
 const report=fs.existsSync(path.join(run,'report.json'))?read(path.join(run,'report.json')):null;
 const dispatchRoot=path.join(run,'dispatches');
 const dispatches=fs.existsSync(dispatchRoot)?fs.readdirSync(dispatchRoot).filter(n=>fs.statSync(path.join(dispatchRoot,n)).isDirectory()).sort():[];
 console.log(JSON.stringify({accepted:accepted.length,pending,observation_directories:directories,dispatch_directories:dispatches,status:report?.status??'running',stop:report?.stop??null}));
}else{
 assert.match(id??'',/^(AC\d{2}|AG\d{2})-R[123]$/u);
 const requestRef=descriptor(path.join(run,'observations',id,'assessment-request.json'));
 const c=inspectAssessmentRequest(requestRef);
 if(command==='packet'){
  const request=JSON.parse(c.raw.meaning_request);
  console.log(JSON.stringify({request_ref:requestRef,binding:c.q.binding,host_instructions:c.q.instructions,attribute_policy_version:c.q.attribute_policy_version,attribute_contract_schema:c.q.attribute_contract_schema,
   input:c.input,output:c.output,meaning_request:request,meaning_response:c.meaningResponse,
   verified_dispatches:c.q.dispatches},null,2));
 }else if(command==='submit'){
  assert.match(draftName??'',/^[A-Za-z0-9_-]+\.json$/u);
  const draft=read(path.join(H,'host-drafts',draftName));
  assert.equal(Object.hasOwn(draft.assessment,'binding'),false,'Binding is copied exactly from inspected request, never hand-retyped');
  const host=read(path.join(H,'host-session-v01.json'));
  const bound={assessment:{...draft.assessment,binding:c.q.binding},meaningRows:draft.meaningRows,
   producer:{origin:'live_host_ai',host_id:host.host_id,session_id:host.session_id}};
  const directory=path.join(H,'host-submissions');fs.mkdirSync(directory,{recursive:true});
  fs.writeFileSync(path.join(directory,id+'-bound-draft.json'),bytes(bound),{flag:'wx'});
  const submission=submitAssessment({requestRef,...bound});
  fs.writeFileSync(path.join(directory,id+'-receipt.json'),bytes({request:requestRef,draft:descriptor(path.join(H,'host-drafts',draftName)),submission}),{flag:'wx'});
  console.log(JSON.stringify({status:'submitted',observation_id:id,submission}));
 }else throw new Error('Use status | packet ID | submit ID DRAFT.json');
}
