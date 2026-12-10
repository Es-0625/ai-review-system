// The writer is synchronous. A failed diagnostic never replaces the operation error.
export function recordAndRethrow(primary, writeRecord) {
  try {
    writeRecord();
  } catch (secondary) {
    throw new AggregateError([primary, secondary], 'Operation failed and its failure could not be recorded', {cause: primary});
  }
  throw primary;
}
