import {EvidenceError} from '../src/artifacts.mjs';
// Cancellation is a stop condition, not authority to lower an already latched failure.
// Call before creating resources; diagnostics may still be persisted by the caller.
export function throwIfCancelled(signal){
 if(signal?.aborted)throw new EvidenceError('Explicit cancellation before resource creation','unavailable','EXPLICIT_CANCELLATION');
}
