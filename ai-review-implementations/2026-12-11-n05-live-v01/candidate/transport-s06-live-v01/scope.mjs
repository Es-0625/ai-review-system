import {inspectOperationalCapability} from '../controller-s06-live-v01/monitor.mjs';
export function requireLiveScope(options){
 if(options?.liveAuthorized!==true)throw Object.assign(new Error('Operational runtime requires controller authorization and fresh dispatch guards'),{status:'unavailable',code:'LIVE_SCOPE_NOT_ENABLED'});
 // Control/permission bytes are checked synchronously here; full checks stay
 // in the monitor Worker. Caller-provided guard functions are never authority.
 const verified=inspectOperationalCapability(options.operationalCapability,options.probeOnly===true);
 return {signal:verified.signal,beforeDispatch:verified.beforeDispatch,finalCheck:verified.finalCheck};
}
