/** Fixed read-only evidence boundary. No caller-supplied roots, policy, run, or loader. */
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';

export const HOME = import.meta.dirname;
export const WORKSPACE = path.resolve(HOME, '../../../../..');
export const RECORDS = path.dirname(HOME);
export const RUN = path.join(RECORDS,'d07-meaning-driver-v06/runs/actual18-001');
export const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
export const relativePath = file => path.relative(WORKSPACE,file).replaceAll('\\','/');
const within = file => {const r=path.relative(WORKSPACE,file);return r!==''&&!r.startsWith('..'+path.sep)&&r!=='..'&&!path.isAbsolute(r);};

export function canonicalPath(raw, {existing=true}={}) {
  assert.equal(typeof raw,'string','Artifact path required');
  assert.ok(raw.length>0&&!raw.includes('\0'),'Invalid artifact path');
  assert.ok(!raw.replaceAll('\\','/').split('/').some(x=>x==='.'||x==='..'),'Path aliases are forbidden');
  const lexical=path.resolve(WORKSPACE,raw);
  assert.ok(within(lexical),'Path outside canonical workspace boundary');
  if(existing) {
    const canonical=fs.realpathSync(lexical);
    assert.equal(canonical,lexical,'Path alias or symbolic link is forbidden');
    assert.ok(fs.lstatSync(canonical).isFile(),'Artifact must be a regular file');
  } else {
    const parent=path.dirname(lexical);
    assert.equal(fs.realpathSync(parent),parent,'Output parent alias is forbidden');
    assert.ok(fs.lstatSync(parent).isDirectory(),'Output parent must exist');
  }
  return lexical;
}
export function normalizedRef(ref) {
  assert.ok(ref&&typeof ref==='object'&&!Array.isArray(ref),'Artifact descriptor required');
  const key=Object.hasOwn(ref,'record_ref')?'record_ref':'path';
  assert.ok(!(Object.hasOwn(ref,'record_ref')&&Object.hasOwn(ref,'path')),'Ambiguous artifact descriptor');
  const p=canonicalPath(ref[key],{existing:false});
  assert.match(ref.sha256??'',/^[a-f0-9]{64}$/,'Invalid SHA-256');
  assert.ok(Number.isSafeInteger(ref.bytes)&&ref.bytes>=0,'Invalid artifact byte count');
  return {record_ref:relativePath(p),sha256:ref.sha256,bytes:ref.bytes};
}
export function referenceIdentity(file) {
  const p=canonicalPath(file),bytes=fs.readFileSync(p);
  return {record_ref:relativePath(p),sha256:sha256(bytes),bytes:bytes.length};
}
export function readBoundArtifact(ref) {
  const expected=normalizedRef(ref),p=canonicalPath(expected.record_ref),bytes=fs.readFileSync(p);
  assert.equal(bytes.length,expected.bytes,'Evidence bytes changed');
  assert.equal(sha256(bytes),expected.sha256,'Evidence SHA-256 hash changed');
  return bytes;
}
const locked = (name,digest) => {
  const bytes=fs.readFileSync(path.join(HOME,name));
  assert.equal(sha256(bytes),digest,`${name} checker identity changed`);
  return JSON.parse(bytes);
};
export function trustedMaterials() {
  return {
    manifest:locked('dependency-manifest.json','671c13f285410ff44b5395f54bad21ffbfff2a896b26aaf73a8800491b125d48'),
    identities:locked('identities.json','e0dae34444b936f362482faaf3767a0f3dbf0a407c02ecf97ebf502819f8c9c0')
  };
}
export function verifyReferencedFiles(value, inventory) {
  if(!value||typeof value!=='object')return;
  if(Object.hasOwn(value,'sha256')&&Object.hasOwn(value,'bytes')&&(Object.hasOwn(value,'record_ref')||Object.hasOwn(value,'path'))) {
    const ref=normalizedRef(value);
    assert.deepEqual(inventory.get(ref.record_ref),ref,'Unpinned referenced source');
    readBoundArtifact(ref);return;
  }
  for(const child of Object.values(value))verifyReferencedFiles(child,inventory);
}
export function gateSourceManifest() {
  const manifestPath=path.join(HOME,'source-manifest.json');
  const manifest=JSON.parse(fs.readFileSync(manifestPath));
  assert.equal(manifest.schema_version,'D07-ADJUDICATION-SOURCE-MANIFEST-0.1');
  const names=['adjudication.mjs','adoption.mjs','cli.mjs','dependency-manifest.json','evidence.mjs','identities.json'];
  assert.deepEqual(manifest.files.map(x=>x.path),names);
  for(const row of manifest.files)readBoundArtifact({record_ref:path.join(HOME,row.path),sha256:row.sha256,bytes:row.bytes});
  return referenceIdentity(manifestPath);
}
export async function loadVerifiedEvidence(...args) {
  assert.equal(args.length,0,'Evidence inspection accepts no scope overrides');
  const {manifest}=trustedMaterials();
  const inventory=new Map();
  for(const ref of manifest.files) {
    const r=normalizedRef(ref);
    assert.equal(inventory.has(r.record_ref),false,'Duplicate dependency');
    inventory.set(r.record_ref,r);readBoundArtifact(r);
  }
  const contracts=await import(pathToFileURL(path.join(RECORDS,'general-m07-candidate-proposal-v02/candidate/src/contracts.mjs')));
  const documents={},refs={};
  for(const [key,ref] of Object.entries(manifest.roles)) {
    refs[key]=normalizedRef(ref);
    assert.deepEqual(inventory.get(refs[key].record_ref),refs[key],'Unpinned role');
    documents[key]=contracts.strictParse(readBoundArtifact(ref));
  }
  for(const [key,doc] of Object.entries(documents)) {
    if(['policy_manifest','driver_manifest','confirmation_preservation'].includes(key))continue;
    verifyReferencedFiles(doc,inventory);
  }
  const preservation=documents.confirmation_preservation;
  assert.equal(preservation.status,'passed');assert.deepEqual(preservation.changed_files,[]);
  const preservedPaths=new Set();
  for(const row of preservation.files) {
    const key=relativePath(canonicalPath(row.path));
    assert.equal(preservedPaths.has(key),false,'Duplicate confirmation preservation source');
    preservedPaths.add(key);
    assert.equal(inventory.get(key)?.sha256,row.sha256,'Unpinned confirmation preservation source');
    readBoundArtifact(inventory.get(key));
  }
  const {loadFrozen,createGuards}=await import(pathToFileURL(path.join(RECORDS,'d07-meaning-driver-v06/prepare.mjs')));
  const {inspectPolicyProof,inspectLocalProof}=await import(pathToFileURL(path.join(RECORDS,'d07-meaning-driver-v06/checks.mjs')));
  const frozen=loadFrozen(RUN),guards=createGuards(frozen);
  try {await guards.assertFull();} finally {guards.close();}
  const policyProof=inspectPolicyProof();
  const driverProof=inspectLocalProof(path.dirname(canonicalPath(documents.freeze.local_proof.record_ref)));
  assert.deepEqual(referenceIdentity(path.join(policyProof.directory,'summary.json')),normalizedRef(documents.freeze.policy_proof));
  assert.deepEqual(referenceIdentity(path.join(driverProof.directory,'summary.json')),normalizedRef(documents.freeze.local_proof));
  const {collectRun}=await import(pathToFileURL(path.join(RECORDS,'d07-meaning-driver-v06/execution.mjs')));
  const reconstructed=await collectRun({runDirectory:RUN});
  assert.deepEqual(reconstructed,documents.summary,'Saved summary differs from live read-only reconstruction');
  return {documents,reconstructed,refs,source_manifest:gateSourceManifest(),
    dependency_manifest:referenceIdentity(path.join(HOME,'dependency-manifest.json')),
    identities:referenceIdentity(path.join(HOME,'identities.json')),
    frozen_sources_reverified:true,driver_guards_reverified:true,policy_and_driver_proof_reverified:true};
}
