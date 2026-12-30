/** Pure exception boundary: callbacks are invoked at most once; no I/O on import. */
export async function protectControl({operation, completion, restore, retainOnSuccess = false}) {
  const failures = [];
  let value, restored = false, restorationAttempted = false;
  try { value = await operation(); }
  catch (error) { failures.push({phase: 'operation', error}); }
  if (completion) {
    try { await completion(); }
    catch (error) { failures.push({phase: 'completion', error}); }
  }
  if (!retainOnSuccess || failures.length) {
    restorationAttempted = true;
    try { await restore(); restored = true; }
    catch (error) { failures.push({phase: 'restoration', error}); }
  }
  return {value, failures, restored, restorationAttempted, automatic_retries: 0};
}

export const failureRecords = failures => failures.map(({phase, error}) => ({
  phase, code: error?.code ?? null, message: String(error?.message ?? error)
}));

/** Preserve the exact first thrown value as cause and every thrown value in order. */
export function failureError(failures, executionResult) {
  const errors = failures.map(failure => failure.error);
  const error = new AggregateError(errors, failureRecords(failures).map(e => `${e.phase}: ${e.message}`).join('; '), {cause: errors[0]});
  error.code = 'EVALUATION_WRAPPER_FAILED';
  error.failures = failures;
  if (executionResult !== undefined) error.executionResult = executionResult;
  return error;
}
