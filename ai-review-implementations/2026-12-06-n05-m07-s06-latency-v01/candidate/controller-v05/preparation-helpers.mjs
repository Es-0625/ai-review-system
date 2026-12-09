// Candidate-owned pins connect records helpers to the full candidate proof.
// This manifest is part of candidateSnapshot; helper edits require new pins,
// a new whole local proof and a new environment probe.
import {resolve,join} from 'node:path';
import {readPath,readArtifact,EvidenceError} from '../src/artifacts.mjs';
import {strictParse} from '../src/contracts.mjs';
const ROOT=resolve(import.meta.dirname,'../..');
const PIN_SHA='f9f7ecec4701da7b882d99e25c7c160f7a1c18c0885cac91943000035f190283';
export function inspectPreparationHelpers(){
 const manifest=readPath(join(ROOT,'candidate/controller-v05/preparation-helper-pins.json'),{roots:[ROOT]});
 if(manifest.descriptor.sha256!==PIN_SHA)throw new EvidenceError('Candidate-owned preparation helper pins changed');
 const pins=strictParse(manifest.bytes),files=pins.files.map(pin=>{const ref={record_ref:join(ROOT,pin.path),bytes:pin.bytes,sha256:pin.sha256};readArtifact(ref,{roots:[ROOT]});return {name:pin.name,...ref};});
 return {manifest:manifest.descriptor,files};
}
