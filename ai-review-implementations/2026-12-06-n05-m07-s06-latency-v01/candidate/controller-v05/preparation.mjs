// Preserve private preparation diagnostics across the exception-based plan gate.
// Callers still supply only code-pinned sources in the controller; no policy
// override or private expectation is accepted from a model or runner option.
import {EvidenceError} from '../src/artifacts.mjs';
import {inspectExpected} from '../v05/expected.mjs';
import {diagnostic,statusOf} from '../v05/diagnostics.mjs';

export function withPreparationDiagnostics(fn,{sourceId=null,field='preparation_assets'}={}){
 try{return fn();}
 catch(error){
  const status=statusOf(error);
  error.status=status;
  error.source_id??=sourceId;
  error.preparation_errors??=[String(error.message??error)];
  if(!error.diagnostics?.length)error.diagnostics=[diagnostic({
   code:status==='unavailable'?'EXPECTED_UNAVAILABLE':'EXPECTED_BINDING_MISMATCH',
   source_id:error.source_id,field:error.asset_field??field,
   expected:error.asset_ref??'readable exact pinned preparation assets',
   actual:String(error.message??error)
  })];
  throw error;
 }
}

export function requireExpectedPreparation(source){
 const checked=inspectExpected(source);
 if(checked.status==='passed')return checked;
 throw Object.assign(new EvidenceError(checked.errors.join(' | '),checked.status),{
  source_id:checked.source_id??source.source_id??null,
  preparation_errors:structuredClone(checked.errors),
  diagnostics:structuredClone(checked.diagnostics)
 });
}
