export const LEGACY_COMPARISON_MS=60000;
export const DIAGNOSTIC_NATIVE_GUARD_MS=180000;
export const DIAGNOSTIC_OUTER_GUARD_MS=195000;
export const REQUIRED_PHASES=['diagnostic.prepare','diagnostic.first_batch','diagnostic.independent_read','diagnostic.cached_batch','diagnostic.next_batch','test.cleanup'];
export const POLICY={schema_version:'N05-TIME-AXES-0.1',legacy_comparison_ms:LEGACY_COMPARISON_MS,performance_requirement:null,native_guard_ms:DIAGNOSTIC_NATIVE_GUARD_MS,outer_guard_ms:DIAGNOSTIC_OUTER_GUARD_MS,normal_duration_calibrated:false,full_acceptance_proof_allowed:false};
