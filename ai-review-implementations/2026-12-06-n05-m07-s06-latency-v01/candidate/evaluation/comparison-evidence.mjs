import {isDeepStrictEqual as equal} from 'node:util';
import {readArtifact,EvidenceError} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
import {inspectSemantic as inspectNew} from '../src/semantic.mjs';
import {inspectSemantic as inspectOld} from '../../legacy/candidate/src/semantic.mjs';
import {meaningPayload,commonMeaningHash} from './comparison-plan.mjs';

export function readComparisonTransport(descriptor,{roots}){
 const records=[],refs=[],seen=new Set(),terminals=new WeakMap();
 function visit(ref){
  const key=ref?.record_ref+'|'+ref?.sha256;if(seen.has(key))throw new EvidenceError('Cyclic transport evidence');seen.add(key);
  const record=strictParse(readArtifact(ref,{roots}));refs.push(ref);records.push(record);
  if(record.schema_version==='N05-TRANSPORT-0.1'&&record.status==='completed'&&!record.source_transport_record)throw new EvidenceError('Required source transport record missing','unavailable');
  let verifiedSource=null;
  if(record.source_transport_record){
   const source=visit(record.source_transport_record),observation=structuredClone(record.source_transport_observation);
   if(observation&&Object.hasOwn(observation,'record_ref'))delete observation.record_ref;
   if(!equal(source,observation))throw new EvidenceError('Source transport record differs from captured observation');
   verifiedSource=source;
  }
  if(record.prior_transport_record)visit(record.prior_transport_record);
  // The preserved N05 adapter omits its own terminal flag. Only its verified
  // source may supply that missing observation; explicit false/null stays so.
  terminals.set(record,Object.hasOwn(record,'terminal_event_observed')?record.terminal_event_observed:record.schema_version==='N05-TRANSPORT-0.1'&&verifiedSource?terminals.get(verifiedSource):undefined);
  return record;
 }
 const record=visit(descriptor),terminal_unknown=records.some(r=>r.start_uncertain===true||r.turn_start_dispatch_count===null||r.turn_start_dispatch_count>0&&(terminals.get(r)===false||r.status!=='completed'&&terminals.get(r)!==true));
 return {record,records,refs,terminal_unknown};
}

export async function checkComparisonEvidence({row,source,variant,roots,executionMode}){
 const read=ref=>strictParse(readArtifact(ref,{roots}));
 const requireValue=(ok,message)=>{if(!ok)throw new EvidenceError(message);};
 for(const ref of row.dependency_refs??[])readArtifact(ref,{roots});
 if(!row.evidence)return {validity:row.validity,verdicts:row.verdicts??null,m07_assessment:row.m07_assessment??null};
 const args={request_identity:source.inputValue.request_identity,inputRef:source.inputRef,outputRef:source.outputRef,roots,evidence:row.evidence,trustedActors:row.trusted_actors};
 const result=await (row.evaluator==='OLD'?inspectOld:inspectNew)(args);
 requireValue(result.status.ai.status!=='unavailable','Saved evaluator evidence invalid: '+result.check.reason);
 const request=read(row.evidence.ai.request),response=read(row.evidence.ai.response),actor=read(response.actor_record),data=read(request.data_artifact),transport=readComparisonTransport(actor.transport_record,{roots}),wire=transport.record;
 requireValue(!transport.terminal_unknown,'Transport terminal is not confirmed');
 requireValue(request.execution_mode===executionMode&&actor.source_kind===(executionMode==='live'?'model_transport':'local_fixture'),'Stored evaluator mode differs');
 requireValue(equal(data,meaningPayload(source.inputValue,source.outputValue,variant.oracle)),'Exact treatment payload differs');
 requireValue(commonMeaningHash(data)===source.common_input_sha256,'Common comparison payload differs');
 requireValue(wire.kind===(executionMode==='live'?'codex_app_server_transport':'synthetic_app_server_transport')&&wire.turn_start_dispatch_count===1&&wire.actual_model_calls===(executionMode==='live'?1:0)&&wire.simulated_model_calls===(executionMode==='simulation'?1:0),'Stored transport identity/count differs');
 if(row.verdicts)requireValue(equal(row.verdicts,response.verdicts),'Stored row differs from raw verdicts');
 if(row.evaluator==='NEW'&&row.m07_assessment)requireValue(equal(row.m07_assessment,response.m07_assessment),'Stored row differs from raw details');
 return {validity:'passed',verdicts:response.verdicts,m07_assessment:response.m07_assessment??null,common_input_sha256:source.common_input_sha256};
}
