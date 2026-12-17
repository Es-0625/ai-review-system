import test from 'node:test';
import * as prior from '../../wholeflow-prompt-overlay-v02/index.mjs';
import {completionScenario} from './completion-scenario.mjs';
test('RED: untouched v02 must reject cancellation inside its second completion callback',()=>completionScenario(prior,2));
