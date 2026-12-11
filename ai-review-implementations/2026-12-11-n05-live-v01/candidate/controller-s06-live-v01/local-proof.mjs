import {inspectLive18LocalProof as inspectInheritedProof} from '../controller-v06/conditions.mjs';
import {ROOT,requireValue} from './plan.mjs';
export const REQUIRED_CONNECTION_TESTS=Object.freeze([
 's06 live connection pins current semantic public assets and unchanged fixed schedule',
 's06 live connection refuses absent authority before operational transport',
 's06 live connection closed CLI rejects mode and dependency injection',
 's06 live connection runtime requires authorization and fresh dispatch guards',
 's06 live connection capability requires Worker verification and rejects replaced guards and halted reuse',
 's06 live connection direct provider cannot accept a forged live transport',
 's06 live connection rejects incomplete and stale local proof',
 's06 live connection synthetic production path validates eighteen slots and R3 B scope',
 's06 live connection first invalid observed candidate blocks all continuation',
 's06 live connection probe binds exact current input and final receipt',
 's06 live connection unknown transport keeps null and preserves late raw',
 ...['pause','cancel','change','revoked'].map(x=>'s06 live connection pending '+x+' stops adoption and later dispatch')
]);
export function inspectLive18LocalProof(ref,codeHash,roots=[ROOT]){
 const result=inspectInheritedProof(ref,codeHash,roots),raw=result.raw;
 requireValue(raw.signal===null&&raw.error===null&&raw.passed===raw.test_count&&['failed','cancelled','skipped','todo'].every(k=>raw[k]===0),'Current connection proof must be fully passed with no missing outcomes');
 const lines=(raw.stdout??'').split(/\r?\n/);
 requireValue(REQUIRED_CONNECTION_TESTS.every(name=>lines.some(line=>line.startsWith('✔ '+name+' ('))),'Current proof lacks required semantic0.6 live connection regressions');
 return result;
}
