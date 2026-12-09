import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,mkdirSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {runMeaningComparison} from '../evaluation/comparison-runner.mjs';
const root=resolve(import.meta.dirname,'../..');
test('existing alternate code bundle is rejected explicitly before preflight instead of hashing a different loaded implementation',async()=>{
 const base=join(root,'records/comparison-binding');mkdirSync(base,{recursive:true});const directory=mkdtempSync(join(base,'case-'));
 await assert.rejects(runMeaningComparison({directory,planDirectory:join(root,'comparison-plan'),bundleDirectory:join(root,'legacy'),executionMode:'simulation',transportFactory:()=>{throw new Error('must not invoke');}}),/loaded comparison code bundle/);
});
