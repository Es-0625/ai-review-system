import test from 'node:test';
import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {mkdtempSync,mkdirSync,writeFileSync,readFileSync} from 'node:fs';
import {join,resolve} from 'node:path';
const root=resolve(import.meta.dirname,'../..'),entry=join(root,'candidate/scripts/compare-meaning.mjs');
test('comparison CLI has no implicit actual or simulation default',()=>{const r=spawnSync(process.execPath,[entry],{encoding:'utf8'});assert.equal(r.status,2);assert.match(r.stderr,/config/i);});
test('comparison CLI without fresh live proof returns hold and no dispatch',()=>{
 const base=join(root,'records/comparison-cli');mkdirSync(base,{recursive:true});const folder=mkdtempSync(join(base,'case-')),config=join(folder,'config.json');
 writeFileSync(config,JSON.stringify({directory:join(folder,'run'),planDirectory:join(root,'comparison-plan'),executionMode:'live'}));const r=spawnSync(process.execPath,[entry,config],{encoding:'utf8'});assert.equal(r.status,3,r.stderr);const result=JSON.parse(r.stdout.trim());assert.equal(result.status,'on_hold');assert.equal(result.actual_model_calls,0);assert.equal(JSON.parse(readFileSync(result.artifact.record_ref)).rows.length,0);
});
