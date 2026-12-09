import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {resolve,join} from 'node:path';
import {mkdtempSync,mkdirSync} from 'node:fs';
const root=resolve(import.meta.dirname,'../..');
const cli=resolve(root,'candidate/scripts/evaluate.mjs');
test('CLI without explicit run only shows usage and never starts evaluation',()=>{
 const r=spawnSync(process.execPath,[cli],{encoding:'utf8'});assert.equal(r.status,0);assert.match(r.stdout,/--preflight/);assert.match(r.stdout,/--run/);
});
test('CLI live run without authorization produces blocked artifact and zero calls',()=>{
 const p=join(root,'records/cli');mkdirSync(p,{recursive:true});const d=mkdtempSync(join(p,'denied-'));
 const r=spawnSync(process.execPath,[cli,'--live','--run','--directory',d],{encoding:'utf8'});assert.equal(r.status,2,r.stderr);const value=JSON.parse(r.stdout);assert.equal(value.status,'on_hold');assert.equal(value.actual_model_calls,0);assert.ok(value.report);
});
test('CLI rejects ambiguous flags before doing work',()=>{
 const r=spawnSync(process.execPath,[cli,'--live','--simulation','--run'],{encoding:'utf8'});assert.notEqual(r.status,0);
});
