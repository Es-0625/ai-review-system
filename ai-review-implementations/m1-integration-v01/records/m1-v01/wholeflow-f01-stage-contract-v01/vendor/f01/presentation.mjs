import {isDeepStrictEqual} from 'node:util';
import {renderDisplay} from './display.mjs';
import {buildHandoffPacket} from './handoff.mjs';
export {buildHandoffPacket};
/** Check the declared projection only; this does not discover unstated natural-language tasks. */
export function validatePresentation({display,handoffPacket,...context}) {
  const checks=[
    {id:'P01',result:display===renderDisplay(context)?'passed':'failed',detail:'Display must exactly preserve the deterministic status/task projection.'},
    {id:'P02',result:isDeepStrictEqual(handoffPacket,buildHandoffPacket(context))?'passed':'failed',detail:'Handoff gate, binding, task IDs and full task content must match the accepted state.'}
  ];
  return {schema_version:'F01-PRESENTATION-CHECK-0.1',status:checks.every(c=>c.result==='passed')?'passed':'failed',checks,semantic_completeness:'not_checked'};
}
