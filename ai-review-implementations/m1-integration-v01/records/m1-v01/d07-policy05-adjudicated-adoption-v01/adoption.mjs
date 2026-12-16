import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {loadVerifiedEvidence,canonicalPath,referenceIdentity,RECORDS} from './evidence.mjs';
import {deriveAdjudication} from './adjudication.mjs';

const exactArgs=(args,names)=>assert.deepEqual(Object.keys(args??{}).sort(),names.slice().sort(),'Unsupported or missing arguments');
export async function inspectEvidence(...args) {
  assert.equal(args.length,0,'Inspection accepts no overrides');
  return deriveAdjudication(await loadVerifiedEvidence());
}
export function buildAdoption(evidence) {
  assert.equal(evidence.schema_version,'M1-D07-SCOPED-ADJUDICATION-EVIDENCE-0.1');
  assert.equal(evidence.eligible_for_development_comparison,true);
  return {schema_version:'M1-D07-ADJUDICATED-DEVELOPMENT-ADOPTION-0.1',
    status:'adopted_for_development_comparison_after_scoped_adjudication',
    scope:'policy05_for_next_fixed_development_comparison_only_not_user_final_or_M1',evidence:structuredClone(evidence),
    original_trial_passed:false,retrospective:true,pre_registered_success:false,independent_accuracy_proof:false,
    R3_B:'undetermined',user_final:'not_run',approval_expanded:false,M1_complete:false};
}
function outputBoundary(outputPath) {
  assert.ok(typeof outputPath==='string'&&path.isAbsolute(outputPath),'Output requires an absolute new JSON path');
  assert.equal(path.extname(outputPath),'.json','Output requires .json extension');
  const destination=canonicalPath(outputPath,{existing:false});
  assert.equal(fs.existsSync(destination),false,'Refusing to overwrite an existing output');
  return destination;
}
export function writeExclusiveJSON(args) {
  exactArgs(args,['outputPath','value']);const target=outputBoundary(args.outputPath);
  fs.writeFileSync(target,JSON.stringify(args.value,null,2)+'\n',{flag:'wx'});
  return referenceIdentity(target);
}
export async function createAdoption(args) {
  exactArgs(args,['outputPath']);outputBoundary(args.outputPath);
  const evidence=await inspectEvidence(),record=buildAdoption(evidence);
  const adoptionRef=writeExclusiveJSON({outputPath:args.outputPath,value:record});
  return {adoptionRef,record};
}
/** Both prepare and execute MUST call this fresh; never trust saved counts/flags. */
export async function verifyAdoption(args) {
  exactArgs(args,['adoptionPath']);
  assert.ok(typeof args.adoptionPath==='string'&&path.isAbsolute(args.adoptionPath),'Adoption requires an absolute path');
  const file=canonicalPath(args.adoptionPath),before=referenceIdentity(file);
  const evidence=await inspectEvidence();
  const {strictParse}=await import(pathToFileURL(path.join(RECORDS,'general-m07-candidate-proposal-v02/candidate/src/contracts.mjs')));
  const record=strictParse(fs.readFileSync(file));
  assert.deepEqual(referenceIdentity(file),before,'Adoption changed during verification');
  assert.deepEqual(record,buildAdoption(evidence),'Adoption does not equal freshly rederived bounded evidence');
  return {adoptionRef:before,record,refs:evidence.refs};
}
