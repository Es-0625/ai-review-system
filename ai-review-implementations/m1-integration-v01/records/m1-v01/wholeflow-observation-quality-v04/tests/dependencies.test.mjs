import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {verifyHandoff} from '../verify-handoff.mjs';
import {inspectObservationPolicy} from '../policy.mjs';
import {prepared} from './controller-fixture.mjs';
import {readPath} from '../../general-m07-candidate-proposal-v02/candidate/src/artifacts.mjs';
test('explicit runtime/test dependency closure and all bounded original hashes remain intact',()=>{
 const checked=verifyHandoff();assert.equal(checked.status,'passed');assert.equal(checked.preserved_originals,336);assert.ok(checked.runtime_files>132);
});
test('complete exact runtime closure satisfies only the live policy dependency boundary, not live execution authority',()=>{
 const p=prepared(),path=resolve(import.meta.dirname,'../dependency-manifest.json'),closure=JSON.parse(readFileSync(path));
 const sourceManifestRef=p.store.append('complete-closure',{schema_version:'M1-WHOLEFLOW-SOURCE-MANIFEST-0.1',files:[readPath(path,{roots:p.roots}).descriptor,...closure.runtime]});
 const planRef=p.store.append('bound-plan',{...p.plan,source_manifest:sourceManifestRef});
 const policyRef=p.store.append('bound-policy',{...p.policy,plan:planRef,source_manifest:sourceManifestRef});
 assert.equal(inspectObservationPolicy({...p.args,executionMode:'live',sourceManifestRef,planRef,policyRef}).status,'passed');
 assert.equal(p.calls.length,0);assert.equal(p.read(p.args.permissionRef).actual_execution_authority,false);
});
