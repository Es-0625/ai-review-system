import {inspectLive18LocalProof as inspectInheritedProof} from '../controller-v06/conditions.mjs';
import {ROOT,requireValue} from './plan.mjs';
export const REQUIRED_CONNECTION_TESTS=Object.freeze([
 's07 live connection pins current semantic public assets and unchanged fixed schedule',
 's07 live connection refuses absent authority before operational transport',
 's07 live connection closed CLI rejects mode and dependency injection',
 's07 live connection runtime requires authorization and fresh dispatch guards',
 's07 live connection capability requires Worker verification and rejects replaced guards and halted reuse',
 's07 live connection direct provider cannot accept a forged live transport',
 's07 live connection rejects incomplete and stale local proof',
 's07 live connection synthetic production path validates eighteen slots and R3 B scope',
 's07 live connection first invalid observed candidate blocks all continuation',
 's07 live connection R3 B quantity error at fifth slot preserves raw and blocks thirteen remaining slots',
 's07 live connection current semantic request preserves public private split and source counts',
 's07 live connection rejects old meaning and old OC34 exclusion without widening approval',
 's07 live connection incomplete raw and unresolved catalog stay unavailable',
 's07 live connection rejects stale plan private substitution and public request tampering',
 's07 live connection probe binds exact current input and final receipt',
 's07 live connection unknown transport keeps null and preserves late raw',
 ...['pause','cancel','change','revoked'].map(x=>'s07 live connection pending '+x+' stops adoption and later dispatch')
]);
export function inspectLive18LocalProof(ref,codeHash,roots=[ROOT]){
 const result=inspectInheritedProof(ref,codeHash,roots),raw=result.raw;
 requireValue(raw.signal===null&&raw.error===null&&raw.passed===raw.test_count&&['failed','cancelled','skipped','todo'].every(k=>raw[k]===0),'Current connection proof must be fully passed with no missing outcomes');
 const lines=(raw.stdout??'').split(/\r?\n/);
 requireValue(REQUIRED_CONNECTION_TESTS.every(name=>lines.some(line=>line.startsWith('✔ '+name+' ('))),'Current proof lacks required semantic0.7 live connection regressions');
 return result;
}
