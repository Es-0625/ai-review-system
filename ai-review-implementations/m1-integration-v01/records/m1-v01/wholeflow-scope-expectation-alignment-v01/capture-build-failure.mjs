import {join} from 'node:path';
import {here,desc,read,save} from './dependencies.mjs';
// The shell tool's original returned error, preserved as text, not represented as a raw process capture.
save(join(here,'build-failure-001.json'),{
  status:'failed',command:'node wholeflow-scope-expectation-alignment-v01/build-materials.mjs',exit_code:1,
  source:'exec_command tool response, chunk 2e19b8',
  error:{name:'AssertionError',code:'ERR_ASSERTION',message:'Expected values to be strictly equal: actual undefined, expected false',
    location:'alignment-boundary.mjs:49:53 -> build-materials.mjs:52:1',
    cause:'v04 plan intentionally has no M1_complete property. Strict original-plan-shape preservation must retain that absence; metadata/summary/result remain M1_complete=false.'},
  original_sources:['build-materials.mjs','alignment-boundary.mjs'].map(n=>desc(join(here,n))),
  partial_artifacts:['cases/D10.json','cases/D13.json','cases/P03.json','comparison-fixtures/D10-schedule.json',
    'comparison-fixtures/D13-schedule.json','comparison-fixtures/P03-schedule.json','P03-confirmation-continuity.json'].map(n=>desc(join(here,n))),
  preservation_after:read(join(here,'preservation-before.json')).files.map(ref=>desc(ref.record_ref)),
  v05_created:false,actual_model_calls:0,actual_probe_calls:0,real_prepare:false,
  user_final:'not_run',R3_B:'undetermined',approval_expanded:false,M1_complete:false});
