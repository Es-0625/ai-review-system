// Four narrow test-only evidence seams. Authorization/controller/formal gates are real.
import assert from 'node:assert/strict';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {registerHooks} from 'node:module';
assert.ok(Array.isArray(globalThis.localForbiddenAttempts),'Load the existing no-model guard first');
assert.ok(process.env.C44_PROOF_DIR);
globalThis.c44ProofSeams=[];
globalThis.c44SubstitutionCalls={inspectFinalProof:0,inspectLocalChecks:0,inspectRuntimeEvidence:0,privateFormalRuntimeSampler:0};
const records=path.resolve(import.meta.dirname,'../../../ai-review-implementations/m1-integration-v01/records/m1-v01');
const allowed=new Map([
 [path.join(records,'wholeflow-authorization-boundary-v01/runtime/final-proof.mjs'),['inspectFinalProof','inspectSyntheticProof']],
 [path.join(records,'wholeflow-controller-proposal-v10/preflight.mjs'),['inspectLocalChecks','inspectSyntheticProof']],
 [path.join(records,'wholeflow-authorization-boundary-v01/runtime/readiness.mjs'),['inspectRuntimeEvidence','inspectHistoricalRuntimeReplay']]
]);
const adapter=pathToFileURL(path.join(import.meta.dirname,'synthetic-proof-adapter-v01.mjs')).href;
const formalSampler=path.resolve(records,'../../candidate/acceptance-v02/pipeline.mjs');
registerHooks({load(url,context,nextLoad){
 const result=nextLoad(url,context);
 if(!url.startsWith('file:'))return result;
 if(fileURLToPath(url)===formalSampler){
  const raw=Buffer.isBuffer(result.source)?result.source.toString('utf8'):String(result.source);
  assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),'cca4b4fb8cec1fbf230f802f7ef7f0ace77989e77d5ef4c8aab34c4bac2169a6','Exact historical formal sampler source required');
  const start=raw.indexOf('function runtime(){'),end=raw.indexOf('\nexport function freezePlan(',start);
  assert.ok(start>=0&&end>start);assert.equal(raw.indexOf('function runtime(){',start+1),-1);
  globalThis.c44ProofSeams.push({module:formalSampler,export:'private runtime() sampler only',original_sha256:'cca4b4fb8cec1fbf230f802f7ef7f0ace77989e77d5ef4c8aab34c4bac2169a6'});
  return {...result,source:raw.slice(0,start)+'function runtime(){globalThis.c44SubstitutionCalls.privateFormalRuntimeSampler++;return replayFormalRuntimeSample();}\n'+raw.slice(end)+'\nimport {replayFormalRuntimeSample} from '+JSON.stringify(adapter)+';\n'};
 }
 const selection=allowed.get(fileURLToPath(url));if(!selection)return result;
 const [name,replacement]=selection;
 const raw=Buffer.isBuffer(result.source)?result.source.toString('utf8'):String(result.source);
 const marker='export function '+name+'(';
 assert.equal(raw.split(marker).length,2,'Exact single proof function required');
 globalThis.c44ProofSeams.push({module:fileURLToPath(url),export:name});
 return {...result,source:raw.replace(marker,'function c44UnusedOriginal'+name+'(')+'\nimport {'+replacement+' as c44Fixture'+name+'} from '+JSON.stringify(adapter)+';\nexport function '+name+'(...args){globalThis.c44SubstitutionCalls.'+name+'++;return c44Fixture'+name+'(...args);}\n'};
}});
