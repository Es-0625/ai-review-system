import test from 'node:test';
import * as api from '../index.mjs';
import {completionScenario} from './completion-scenario.mjs';
test('second completion callback cancellation rejects, preserves original response and selects final failed trace',()=>completionScenario(api,2));
test('first completion callback cancellation still rejects with original raw/count evidence',()=>completionScenario(api,1));
test('two allowed completion callbacks without cancellation retain normal successful trace/summary',()=>completionScenario(api,null));
