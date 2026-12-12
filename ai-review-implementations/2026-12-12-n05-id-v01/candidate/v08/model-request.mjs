import {readArtifact} from '../src/artifacts.mjs';
import {ROOT,PROTOCOL,loadAssets,readJSON} from './contracts.mjs';
import {inspectCatalog} from './catalog.mjs';

/** This is the complete model-visible body. Execution context and private
 * expectations are deliberately never spread into it. No transport is used. */
export function buildModelRequest({inputRef,outputRef,catalogRef}={}){
 const assets=loadAssets(),{input,output,catalog}=inspectCatalog({inputRef,outputRef,catalogRef});
 const text=name=>new TextDecoder('utf-8',{fatal:true}).decode(readArtifact(assets[name],{roots:[ROOT]}));
 return {
  schema_version:'N05-M07-MODEL-REQUEST-0.8',
  system:[text('meaning_prompt'),text('rubric'),text('policy')].join('\n\n'),
  payload:{schema_version:'N05-M07-PAYLOAD-0.8',criteria_version:PROTOCOL.criteria,source_input_sha256:inputRef.sha256,source_output_sha256:outputRef.sha256,input,output,other_catalog:{sha256:catalogRef.sha256,catalog}},
  output_schema:readJSON(assets.output_schema)
 };
}
