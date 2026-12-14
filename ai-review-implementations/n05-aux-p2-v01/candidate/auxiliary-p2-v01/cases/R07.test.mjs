import test from 'node:test';
import {runCase} from '../case-runtime.mjs';
test('R07 fixed local auxiliary reproduction',{timeout:180000},async t=>{await runCase('R07',t);});
