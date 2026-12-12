import test from '../../candidate/test/support/phase-native-test.mjs';
import {setTimeout as delay} from 'node:timers/promises';
test('observer.native.timeout',{timeout:30},async()=>{await delay(90);});
