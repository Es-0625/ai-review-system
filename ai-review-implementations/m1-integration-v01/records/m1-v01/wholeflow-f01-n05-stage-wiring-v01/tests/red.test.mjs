import test from 'node:test';import assert from 'node:assert/strict';
import {shapeErrors} from '../n05/src/contracts.mjs';
import {makeRequest} from '../meaning-validator.mjs';
import {validateModelOutput} from '../../wholeflow-f01-stage-contract-v01/vendor/f01/contract.mjs';
import {syntheticReady,jsonBytes,context,bundle,setup} from './support.mjs';
test('N05 receive schema accepts the new F01 stage fields',()=>assert.deepEqual(shapeErrors('F01Output',syntheticReady().output),[]));
test('actual meaning provider uses the new stage-bound request',()=>{const p=syntheticReady(),args={inputBytes:jsonBytes(p.input),outputBytes:jsonBytes(p.output),state:p.state,runtimeSnapshot:p.runtimeSnapshot};args.automaticReport=validateModelOutput(args);const r=makeRequest(args,context,bundle());assert.equal(r.schema_version,'F01-STAGE-MEANING-0.1');});
test('monitored session accepts F01 0.4 and reaches handoff 0.2',async()=>{const f=setup(),r=await f.run();assert.equal(r.outcome.kind,'model_output');assert.equal(r.outcome.handoff_packet.schema_version,'F01-HANDOFF-0.2');});
