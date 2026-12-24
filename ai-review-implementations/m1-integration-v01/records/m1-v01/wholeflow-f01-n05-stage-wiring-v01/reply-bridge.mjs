import assert from 'node:assert/strict';
import {createF01ReplyBridge as original} from '../wholeflow-routing-boundary-proposal-v01/routing/f01-reply.mjs';
import {PROFILE,verifyWiringSources} from './binding.mjs';
export function createF01ReplyBridge(capabilities){
 const base=original(capabilities);
 const check=args=>{verifyWiringSources();const past=capabilities.strictParse(capabilities.readArtifact(args.outcomeRef,{roots:args.roots}));
  for(const x of [past.input,past.output,past.state?.accepted_output])assert.equal(x?.contract_version,PROFILE.contract_version,'Reply bridge does not migrate an old accepted state');};
 return {prepare:args=>{check(args);return base.prepare(args);},connect:args=>{check(args);const result=base.connect(args);if(result.input){assert.equal(result.input.contract_version,PROFILE.contract_version);assert.equal(result.input.previous.accepted_output.contract_version,PROFILE.contract_version);}return result;}};
}
