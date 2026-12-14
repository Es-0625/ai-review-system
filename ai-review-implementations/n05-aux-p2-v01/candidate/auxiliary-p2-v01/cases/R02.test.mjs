import test from 'node:test';
import {runCase} from '../case-runtime.mjs';
test('R02 fixed local auxiliary reproduction',{timeout:180000},async t=>{await runCase('R02',t);});
