// This release is approved for local latency validation only. A later live
// connection release requires its own explicit scope and current evidence.
export function requireLiveScope(){throw Object.assign(new Error('Latency v01 local-only scope: operational live transport and probes are not enabled'),{status:'unavailable',code:'LIVE_SCOPE_NOT_ENABLED'});}
