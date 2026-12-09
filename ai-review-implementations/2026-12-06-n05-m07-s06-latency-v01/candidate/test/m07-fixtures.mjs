// Local synthetic test data only. These helpers select existing references;
// they do not establish the truth of a semantic classification or user approval.
export function makeM07Assessment(input, output, {
  target = 'other', observedTarget = target, requirementStatus = 'supported',
  basis = 'source_inference', targetStatus = 'aligned',
  usefulnessStatus = 'aligned', scopeStatus = 'aligned',
} = {}) {
  const mapping = input?.source_id_map?.find((row) => row?.entity === 'source'
    && input?.sources?.some((source) => source?.id === row.original_id && source.lines?.length));
  const source = input?.sources?.find((row) => row?.id === mapping?.original_id);
  const line = source?.lines?.find((row) => Number.isSafeInteger(row?.n) && row.n > 0);
  const sourceRefs = mapping && line
    ? [{ source_id: mapping.internal_id, line_start: line.n, line_end: line.n }] : [];
  const recheck = output?.mode === 'f01_recheck_required';
  const actionIndex = output?.review?.next_actions?.findIndex((row) => row?.order === 1) ?? -1;
  const action = output?.review?.next_actions?.[actionIndex];
  const pointer = recheck ? '/recheck/reason' : `/review/next_actions/${actionIndex}/action`;
  const quote = recheck ? output?.recheck?.reason : action?.action;
  const outputRefs = typeof quote === 'string' && quote.trim() ? [{ pointer, quote }] : [];
  const reason = 'Local synthetic relationship fixture only; no live semantic evaluation or user approval.';
  return {
    schema_version: 'N05-M07-ASSESSMENT-0.1',
    mode: output?.mode,
    action_id: recheck ? null : action?.id,
    requirement: {
      status: recheck ? 'not_applicable' : requirementStatus,
      target: recheck ? 'recheck_only' : target,
      basis: recheck ? 'recheck_branch' : basis,
      reason,
      source_refs: structuredClone(sourceRefs),
    },
    observed_target: recheck ? 'recheck_only' : observedTarget,
    observed_output_refs: structuredClone(outputRefs),
    checks: ['M07-TARGET', 'M07-USEFULNESS', 'M07-SCOPE'].map((check_id, index) => ({
      check_id,
      status: [targetStatus, usefulnessStatus, scopeStatus][index],
      reason,
      source_refs: structuredClone(sourceRefs),
      output_refs: structuredClone(outputRefs),
    })),
  };
}

export function makeM07Verdicts(m07Status = 'aligned') {
  return Array.from({ length: 8 }, (_, index) => ({
    check_id: `N05-M0${index + 1}`,
    status: index === 6 ? m07Status : 'aligned',
    reason: 'Local synthetic relationship fixture only; no live semantic evaluation.',
    source_refs: [],
  }));
}
