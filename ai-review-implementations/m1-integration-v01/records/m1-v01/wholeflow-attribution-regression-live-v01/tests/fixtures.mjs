import crypto from 'node:crypto';import fs from 'node:fs';import path from 'node:path';
import {generated,meaning,assessment,ROOT} from './old-fixtures.mjs';
import {bytes,read} from '../core.mjs';
import {inspectAssessmentRequest,submitAssessment} from '../host-assessment.mjs';
export const newRun=name=>path.join(ROOT,'local-checks',`test-${name}-${crypto.randomUUID()}`);
export async function runner(request){const raw=request.inputBytes.subarray(request.inputBytes.indexOf(Buffer.from('\n\n'))+2),q=JSON.parse(raw),caseId=q.request_id?.replace('ATTR-REG-','');const outputBytes=q.slot_id?bytes(meaning(raw)):generated(caseId);await request.onEvent?.({type:'turn_started',dispatch_count:1,acknowledged:true});return {outputBytes,transport:{kind:'synthetic_app_server_transport',status:'completed',spawn_count:0,turn_start_dispatch_count:1,turn_start_acknowledged_count:1,start_uncertain:false},usage:null};}
export function draftFor(requestRef){const {q,input,output,meaningResponse}=inspectAssessmentRequest(requestRef);return {assessment:assessment({binding:q.binding,input,output,meaningResponse}),meaningRows:meaningResponse.ai_rows.map((r,i)=>({criterion_id:r.criterion_id,status:'supported',public_reason:'Explicit synthetic all-row correspondence, not a real judgment.',source_refs:r.source_refs,output_refs:r.output_refs,meaning_refs:[`/ai_rows/${i}/reason`]})),producer:{origin:'synthetic_test',host_id:'synthetic-test-host',session_id:crypto.randomUUID()}};}
export function respond(requestRef){return submitAssessment({requestRef,...draftFor(requestRef)});}
export function replayOptions(name,changes={}){return {runDirectory:newRun(name),runner,assessmentResponder:respond,readControl:()=>({state:'run',authorization:'local_simulation'}),pollMs:1,...changes};}
