import { createHash } from 'node:crypto';
import { isDeepStrictEqual } from 'node:util';
import { SCHEMA, SUMMARY_FIELDS, strictParse, shapeErrors } from './contracts.mjs';

const object = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const list = (v) => Array.isArray(v) ? v : [];
const text = (v) => typeof v === 'string' && /\S/u.test(v);
const identifier = (prefix, index) => `${prefix}-${String(index + 1).padStart(4, '0')}`;
const digest = (bytes) => createHash('sha256').update(bytes).digest('hex');
const unique = (values) => new Set(values).size === values.length;
const criteriaIds = ['NR01', 'NR02', 'NR03', 'NR04'];

function sequence(items, prefix, errors, path) {
  list(items).forEach((item, i) => {
    if (item?.id !== identifier(prefix, i)) errors.push(`${path}[${i}].id: expected ${identifier(prefix, i)} (ASCII, unique, continuous).`);
  });
}
function duplicateIds(items, errors, path) {
  if (!unique(list(items).map((item) => item?.id))) errors.push(`${path}: duplicate original IDs.`);
}
function checkRefs(value, sources, errors, path = '$') {
  if (Array.isArray(value)) { value.forEach((child, i) => checkRefs(child, sources, errors, `${path}[${i}]`)); return; }
  if (!object(value)) return;
  if (Object.hasOwn(value, 'source_id') && (Object.hasOwn(value, 'line_start') || Object.hasOwn(value, 'line_end'))) {
    const source = sources.get(value.source_id);
    const start = value.line_start; const end = value.line_end;
    if (!source) errors.push(`${path}: unknown source ${String(value.source_id)}.`);
    if (!Number.isSafeInteger(start) || !Number.isSafeInteger(end) || start < 1 || end < start) errors.push(`${path}: invalid source line range.`);
    else if (source) {
      const lines = new Set(list(source.lines).map((line) => line.n));
      // The count guard avoids iterating an attacker-sized line range.
      if (end - start + 1 > lines.size || [...lines].filter((n) => n >= start && n <= end).length !== end - start + 1)
        errors.push(`${path}: not every cited line exists.`);
    }
  }
  for (const [key, child] of Object.entries(value)) checkRefs(child, sources, errors, `${path}.${key}`);
}
function referenceList(values, available, errors, path) {
  if (!Array.isArray(values)) { errors.push(`${path}: reference array missing.`); return; }
  if (!unique(values)) errors.push(`${path}: duplicate references.`);
  for (const id of values) if (!available.has(id)) errors.push(`${path}: unknown reference ${String(id)}.`);
}
function checkAcyclic(graph, errors, path) {
  const visiting = new Set(); const visited = new Set();
  function visit(id) {
    if (visiting.has(id)) { errors.push(`${path}: dependency cycle at ${id}.`); return; }
    if (visited.has(id)) return;
    visiting.add(id);
    for (const dependency of graph.get(id) ?? []) if (graph.has(dependency)) visit(dependency);
    visiting.delete(id); visited.add(id);
  }
  for (const id of graph.keys()) visit(id);
}
function context(input, output) {
  const summaries = [];
  for (const field of SUMMARY_FIELDS) for (const original of list(input?.accepted_request?.summary?.[field]))
    summaries.push({ field, original, id: identifier('SUM', summaries.length) });
  const sources = new Map(list(input?.sources).map((source, i) => [identifier('SRC', i), source]));
  const oldSources = new Map(list(input?.sources).map((source) => [source?.id, source]));
  const review = output?.review;
  return {
    summaries, sources, oldSources,
    summaryIds: new Set(summaries.map((item) => item.id)),
    findings: new Map(list(review?.findings).map((item) => [item?.id, item])),
    tasks: new Map(list(review?.verification_tasks).map((item) => [item?.id, item])),
    actions: new Map(list(review?.next_actions).map((item) => [item?.id, item])),
  };
}
function mappingsAndReferences(input, output, ctx) {
  const errors = [];
  const expected = [];
  const identity = input?.request_identity;
  const add = (entity, internal_id, original_id, origin_field = null) => expected.push({
    entity, internal_id, origin_request_id: identity?.request_id,
    origin_revision: identity?.accepted_revision, origin_field, original_id,
  });
  list(input?.sources).forEach((source, i) => add('source', identifier('SRC', i), source.id));
  ctx.summaries.forEach((item) => add('summary', item.id, item.original.id, item.field));
  list(input?.verification_tasks).forEach((task, i) => add('task', identifier('TSK', i), task.original?.id));
  if (!isDeepStrictEqual(expected, input?.source_id_map)) errors.push('source_id_map: must preserve exact source/summary/task identity, field, order, and request/revision mapping.');
  duplicateIds(input?.sources, errors, 'sources');
  duplicateIds(ctx.summaries.map((item) => item.original), errors, 'summary');
  duplicateIds(input?.accepted_request?.unknowns, errors, 'accepted_request.unknowns');
  sequence(input?.verification_tasks, 'TSK', errors, 'input.verification_tasks');
  for (const [i, source] of list(input?.sources).entries()) {
    const numbers = list(source.lines).map((line) => line.n);
    if (!unique(numbers) || numbers.some((n) => !Number.isSafeInteger(n) || n < 1)) errors.push(`sources[${i}]: invalid or duplicate line numbers.`);
  }
  const sourceIds = [...ctx.sources.keys()];
  const metadataIds = list(input?.source_metadata).map((item) => item.internal_source_id);
  if (!isDeepStrictEqual(sourceIds, metadataIds)) errors.push('source_metadata: expected exactly one entry per source, in source order.');
  const oldSummaryIds = new Set(ctx.summaries.map((item) => item.original.id));
  const oldTaskIds = new Set(list(input?.accepted_request?.unknowns).map((item) => item.id));
  for (const task of list(input?.accepted_request?.unknowns)) {
    referenceList(task.summary_ids, oldSummaryIds, errors, `${task.id}.summary_ids`);
    referenceList(task.depends_on, oldTaskIds, errors, `${task.id}.depends_on`);
  }
  checkRefs(input?.accepted_request, ctx.oldSources, errors, 'accepted_request');
  checkRefs(input?.verification_tasks, ctx.oldSources, errors, 'input.verification_tasks');
  checkRefs(output, ctx.sources, errors, 'output');
  const r = output.review;
  if (output.mode === 'review' && object(r)) {
    for (const [field, prefix] of [['findings', 'FND'], ['conflicts', 'CFL'], ['verification_tasks', 'TSK'], ['next_actions', 'ACT']]) sequence(r[field], prefix, errors, `review.${field}`);
    for (const criterion of list(r.criteria)) referenceList(criterion.finding_refs, ctx.findings, errors, `${criterion.criterion_id}.finding_refs`);
    for (const c of list(r.request_coverage)) {
      if (!ctx.summaryIds.has(c.summary_id)) errors.push(`coverage: unknown summary ${c.summary_id}.`);
      referenceList(c.finding_refs, ctx.findings, errors, 'coverage.finding_refs');
      referenceList(c.action_refs, ctx.actions, errors, 'coverage.action_refs');
    }
    for (const c of list(r.conflicts)) referenceList(c.task_refs, ctx.tasks, errors, `${c.id}.task_refs`);
    const inheritedIds = new Set(list(input?.verification_tasks).map((task) => task.id));
    for (const t of list(r.verification_tasks)) {
      if (t.inherited_task_id !== null && !inheritedIds.has(t.inherited_task_id)) errors.push(`${t.id}: unknown inherited_task_id ${String(t.inherited_task_id)}.`);
      if (t.new_task) referenceList(t.new_task.depends_on, ctx.tasks, errors, `${t.id}.depends_on`);
    }
    referenceList(r.proposed_disposition?.finding_refs, ctx.findings, errors, 'disposition.finding_refs');
    referenceList(r.proposed_disposition?.task_refs, ctx.tasks, errors, 'disposition.task_refs');
    for (const a of list(r.next_actions)) referenceList(a.depends_on, ctx.actions, errors, `${a.id}.depends_on`);
  } else if (output.mode === 'f01_recheck_required') referenceList(output.recheck?.affected_summary_ids, ctx.summaryIds, errors, 'recheck.affected_summary_ids');
  return errors;
}
function classification(output) {
  const errors = shapeErrors('Classification', output.review?.classification);
  if (output.mode !== 'review' || !object(output.review) || output.recheck !== null) errors.push('review classification requires the exclusive review branch.');
  return errors;
}
function criteria(review, ctx) {
  const errors = [];
  const selected = list(review?.criteria);
  if (selected.length !== 4 || !unique(selected.map((row) => row.criterion_id)) || criteriaIds.some((id) => !selected.some((row) => row.criterion_id === id))) errors.push('criteria: NR01–NR04 must each occur exactly once.');
  for (const row of selected) {
    errors.push(...shapeErrors('Criterion', row));
    const mustApply = row.criterion_id !== 'NR03' || ['automation_proposal', 'mixed'].includes(review?.classification?.type);
    if (mustApply && row.applicability !== 'applicable') errors.push(`${row.criterion_id}: required criterion was excluded.`);
    if (row.applicability === 'applicable' && !list(row.finding_refs).length) errors.push(`${row.criterion_id}: applied criterion requires findings.`);
    if (row.applicability === 'not_applicable' && list(row.finding_refs).length) errors.push(`${row.criterion_id}: excluded criterion must have no findings.`);
    referenceList(row.finding_refs, ctx.findings, errors, `${row.criterion_id}.finding_refs`);
    for (const id of list(row.finding_refs)) if (ctx.findings.get(id)?.criterion_id !== row.criterion_id) errors.push(`${row.criterion_id}: finding ${id} belongs to another criterion.`);
  }
  for (const finding of list(review?.findings)) {
    const row = selected.find((item) => item.criterion_id === finding.criterion_id);
    if (row?.applicability !== 'applicable' || !list(row?.finding_refs).includes(finding.id)) errors.push(`${finding.id}: finding lacks its applied criterion's reverse link.`);
  }
  return errors;
}
function findings(review, ctx) {
  const errors = [];
  for (const finding of list(review?.findings)) {
    errors.push(...shapeErrors('Finding', finding));
    if (['user_statement', 'provided_claim', 'inference'].includes(finding.kind) && !list(finding.supports).length) errors.push(`${finding.id}: this claim kind requires supporting refs.`);
    if (['inference', 'proposal'].includes(finding.kind) && !text(finding.reasoning)) errors.push(`${finding.id}: this claim kind requires reasoning.`);
    checkRefs(finding, ctx.sources, errors, finding.id);
  }
  return errors;
}
function citedLineSignature(refs, sources) {
  const lines = new Set();
  for (const ref of list(refs)) {
    // Iterate only real source lines, never a possibly attacker-sized range.
    // Split, repeated, and overlapping ranges then have the same signature.
    for (const line of list(sources.get(ref.source_id)?.lines)) {
      if (line.n >= ref.line_start && line.n <= ref.line_end) lines.add(JSON.stringify([ref.source_id, line.n]));
    }
  }
  return [...lines].sort();
}
function conflicts(review, ctx) {
  const errors = [];
  for (const conflict of list(review?.conflicts)) {
    errors.push(...shapeErrors('Conflict', conflict));
    const sides = list(conflict.sides).map((side) => JSON.stringify([
      typeof side.claim === 'string' ? side.claim.trim() : side.claim,
      typeof side.time_scope === 'string' ? side.time_scope.trim() : side.time_scope,
      // Only the comparison signature uses actual line sets; raw refs stay untouched.
      citedLineSignature(side.source_refs, ctx.sources),
    ]));
    if (!unique(sides)) errors.push(`${conflict.id}: duplicated conflict side.`);
    referenceList(conflict.task_refs, ctx.tasks, errors, `${conflict.id}.task_refs`);
    checkRefs(conflict, ctx.sources, errors, conflict.id);
  }
  return errors;
}
function coverage(review, ctx) {
  const errors = [];
  const requiredIds = ctx.summaries.filter((item) => ['goal', 'key_conditions', 'done_criteria'].includes(item.field) || item.original.critical === true).map((item) => item.id);
  const rows = list(review?.request_coverage); const actual = rows.map((item) => item.summary_id);
  if (!unique(actual) || actual.length !== requiredIds.length || requiredIds.some((id) => !actual.includes(id))) errors.push('request_coverage: must cover exactly the required SUM set once each.');
  for (const row of rows) {
    errors.push(...shapeErrors('Coverage', row));
    referenceList(row.finding_refs, ctx.findings, errors, `${row.summary_id}.finding_refs`);
    referenceList(row.action_refs, ctx.actions, errors, `${row.summary_id}.action_refs`);
    if (row.status === 'addressed' && (list(row.finding_refs).length + list(row.action_refs).length === 0 || row.unmet_reason !== null)) errors.push(`${row.summary_id}: addressed needs an actual finding/action and null unmet_reason.`);
    if (row.status === 'unmet' && !text(row.unmet_reason)) errors.push(`${row.summary_id}: unmet needs a reason.`);
  }
  return errors;
}
function tasks(input, review, ctx) {
  const errors = [];
  const inherited = list(input?.verification_tasks);
  const expectedOriginals = list(input?.accepted_request?.unknowns).filter((item) => item.status === 'open' && item.blocking === false);
  if (!isDeepStrictEqual(inherited.map((item) => item.original), expectedOriginals)) errors.push('inherited originals: all open nonblocking F01 unknowns must be copied unchanged in original order.');
  const result = list(review?.verification_tasks);
  if (result.length < inherited.length) errors.push('verification_tasks: inherited tasks are missing.');
  sequence(result, 'TSK', errors, 'review.verification_tasks');
  const graph = new Map();
  const originalToInternal = new Map(inherited.map((item) => [item.original?.id, item.id]));
  for (const [i, task] of result.entries()) {
    errors.push(...shapeErrors('Task', task));
    if (i < inherited.length) {
      if (task.origin !== 'inherited' || task.id !== inherited[i].id || task.inherited_task_id !== task.id || task.new_task !== null) errors.push(`${task.id}: inherited identity/null relation differs from input.`);
      graph.set(task.id, list(inherited[i].original?.depends_on).map((id) => originalToInternal.get(id)).filter(Boolean));
    } else {
      if (task.origin !== 'new' || task.inherited_task_id !== null || !object(task.new_task)) errors.push(`${task.id}: new task must follow inherited IDs and use the new-task branch.`);
      referenceList(task.new_task?.depends_on, ctx.tasks, errors, `${task.id}.depends_on`);
      graph.set(task.id, list(task.new_task?.depends_on));
    }
    const assessment = task.task_assessment;
    if (assessment?.blocks_next_validation === false && !text(assessment.nonblocking_reason)) errors.push(`${task.id}: nonblocking assessment needs its own reason.`);
    if (assessment?.blocks_next_validation === true && assessment.nonblocking_reason !== null) errors.push(`${task.id}: blocking assessment must have null nonblocking_reason.`);
    checkRefs(task, ctx.sources, errors, task.id);
  }
  checkAcyclic(graph, errors, 'N05 task dependencies');
  return errors;
}
function disposition(review, ctx) {
  const d = review?.proposed_disposition;
  const errors = shapeErrors('Disposition', d);
  if (!object(d) || !object(d.signals)) return errors;
  const priorities = [['no_permitted_next_validation', 'hold'], ['known_constraint_mismatch', 'revise'], ['decision_changing_evidence_gap', 'needs_evidence']];
  const active = priorities.filter(([name]) => d.signals[name] === true);
  const expected = active[0]?.[1] ?? 'proceed_to_validation';
  if (d.value !== expected) errors.push(`disposition: expected ${expected} from signal priority.`);
  for (const [name] of active.slice(1)) if (!list(d.other_reasons).some((reason) => typeof reason === 'string' && new RegExp(`^${name}:\\s*\\S`, 'u').test(reason))) errors.push(`disposition: missing named lower-priority reason ${name}: ...`);
  referenceList(d.finding_refs, ctx.findings, errors, 'disposition.finding_refs');
  referenceList(d.task_refs, ctx.tasks, errors, 'disposition.task_refs');
  if (d.value === 'proceed_to_validation' && list(review?.verification_tasks).some((task) => task.task_assessment?.blocks_next_validation === true)) errors.push('disposition: a blocking task prohibits proceed_to_validation.');
  return errors;
}
function actions(review, ctx) {
  const errors = [];
  const rows = list(review?.next_actions);
  if (!rows.length) errors.push('next_actions: first action is required.');
  for (const [i, action] of rows.entries()) {
    errors.push(...shapeErrors('Action', action));
    if (action.order !== i + 1) errors.push(`${action.id}: order must be consecutive from one in array order.`);
    referenceList(action.depends_on, ctx.actions, errors, `${action.id}.depends_on`);
    for (const dependency of list(action.depends_on)) if (!(ctx.actions.get(dependency)?.order < action.order)) errors.push(`${action.id}: action may depend only on an earlier action.`);
    checkRefs(action, ctx.sources, errors, action.id);
  }
  const kinds = { hold: ['clarify_condition', 'obtain_evidence'], revise: ['revise_proposal'], needs_evidence: ['obtain_evidence', 'clarify_condition'], proceed_to_validation: ['bounded_validation'] };
  if (!kinds[review?.proposed_disposition?.value]?.includes(rows[0]?.kind)) errors.push('next_actions: first kind does not match disposition.');
  return errors;
}
function branch(output, ctx) {
  const errors = [];
  const fields = Object.keys(SCHEMA.definitions.ModelOutput.properties);
  for (const key of Object.keys(output)) if (!fields.includes(key)) errors.push(`output.${key}: model execution/check/approval or other extra key forbidden.`);
  if (output.mode === 'review') {
    if (!object(output.review) || output.recheck !== null) errors.push('review mode requires review object and recheck=null.');
    // A structural extra field anywhere in the review is also a forbidden model
    // declaration; V01 retains the complete shape diagnostics.
    errors.push(...shapeErrors('Review', output.review).filter((error) => error.includes('additional key forbidden')));
  } else if (output.mode === 'f01_recheck_required') {
    if (output.review !== null) errors.push('recheck mode requires review=null.');
    errors.push(...shapeErrors('Recheck', output.recheck));
    referenceList(output.recheck?.affected_summary_ids, ctx.summaryIds, errors, 'recheck.affected_summary_ids');
    checkRefs(output.recheck, ctx.sources, errors, 'recheck');
  } else errors.push('output.mode: unsupported branch.');
  return errors;
}
function semanticRow(input, semanticCheck) {
  if (semanticCheck !== undefined) {
    const valid = object(semanticCheck) && ['passed', 'failed', 'unavailable', 'not_run'].includes(semanticCheck.status)
      && text(semanticCheck.reason) && Array.isArray(semanticCheck.evidence_refs)
      && semanticCheck.evidence_refs.every((item) => shapeErrors('Artifact', item).length === 0);
    if (!valid) return { status: 'unavailable', reason: 'Trusted current-output semantic inspector result is malformed or unavailable.', evidence_refs: [] };
    return {
      status: semanticCheck.status === 'not_run' ? 'unavailable' : semanticCheck.status,
      reason: semanticCheck.status === 'not_run' ? `Required V13 inspector was not run: ${semanticCheck.reason}` : semanticCheck.reason,
      evidence_refs: structuredClone(semanticCheck.evidence_refs),
    };
  }
  // This fallback is only the explicit no-supplied-evidence path. It does not
  // infer that upstream F01 alignment means a current N05 review was performed.
  // Production orchestration supplies its current-output inspector result.
  const ai = input?.upstream_review?.ai; const user = input?.upstream_review?.user_final;
  if (ai?.status === 'not_run' && ai.subject_sha256 === null && ai.request_record === null && ai.response_record === null
    && user?.status === 'not_run' && user.subject_sha256 === null && user.record === null)
    return { status: 'passed', reason: 'Explicit absent review evidence: AI/user not_run policy checked; semantic alignment and user approval remain unverified.', evidence_refs: [] };
  return { status: 'unavailable', reason: 'No trusted current-output semantic result supplied; existing or non-not_run evidence cannot be assumed checked.', evidence_refs: [] };
}

/** Check only structure, references, relations and a trusted semantic boundary.
 * No file reads/model calls or inferred semantic correctness occur here.
 * The parent owns evidence inspection, aggregation, persistence and adoption.
 */
export function validateReview({ input, inputBytes, outputBytes, semanticCheck } = {}) {
  const rows = Array.from({ length: 13 }, (_, i) => ({
    check_id: `N05-V${String(i + 1).padStart(2, '0')}`, status: 'not_run',
    required: true, reason: 'Output parsing has not completed; dependent check not run.', evidence_refs: [],
  }));
  const apply = (n, check, success) => {
    let errors;
    try { errors = check(); } catch (error) { errors = [`Malformed structure prevented this check: ${error.message}`]; }
    Object.assign(rows[n - 1], { status: errors.length ? 'failed' : 'passed', reason: errors.length ? errors.join(' | ') : success });
  };
  let output;
  if (!(outputBytes instanceof Uint8Array)) {
    Object.assign(rows[0], { status: 'unavailable', reason: 'Raw output bytes are unavailable.' });
    if (semanticCheck !== undefined) Object.assign(rows[12], semanticRow(input, semanticCheck));
    return { output: null, rows };
  }
  try { output = strictParse(outputBytes); }
  catch (error) {
    Object.assign(rows[0], { status: 'failed', reason: `Raw output UTF-8/JSON parse failed: ${error.message}` });
    if (semanticCheck !== undefined) Object.assign(rows[12], semanticRow(input, semanticCheck));
    return { output: null, rows };
  }
  const ctx = context(input, output);
  apply(1, () => [...shapeErrors('ModelOutput', output), ...shapeErrors('ModelInput', input).map((error) => `input ${error}`)], 'Strict UTF-8 single-object JSON and closed input/output shapes passed.');
  if (!(inputBytes instanceof Uint8Array)) Object.assign(rows[1], { status: 'unavailable', reason: 'Exact transmitted input bytes are unavailable.' });
  else apply(2, () => {
    const errors = []; let transmitted;
    try { transmitted = strictParse(inputBytes); } catch (error) { return [`Transmitted input JSON invalid: ${error.message}`]; }
    if (!isDeepStrictEqual(input, transmitted)) errors.push('Input object is not deeply equal to exact transmitted input bytes.');
    if (!isDeepStrictEqual(output.request_identity, input?.request_identity)) errors.push('Full request_identity differs from input.');
    if (output.input_sha256 !== digest(inputBytes)) errors.push('input_sha256 differs from SHA-256 of exact transmitted input bytes.');
    return errors;
  }, 'Full request identity and exact transmitted input SHA-256 matched.');
  apply(3, () => mappingsAndReferences(input, output, ctx), 'Internal ID sequences, unchanged original identity mappings, and existing line/reference ranges passed.');
  if (output.mode === 'f01_recheck_required') {
    for (let n = 4; n <= 11; n++) Object.assign(rows[n - 1], { required: false, status: 'not_run', reason: '재확인 분기로 미수행 (review-only check not applicable).' });
  } else {
    apply(4, () => classification(output), 'Fixed purpose, classification enums and exclusive review branch passed.');
    apply(5, () => criteria(output.review, ctx), 'Required criteria, exclusions and bidirectional finding links passed.');
    apply(6, () => findings(output.review, ctx), 'Claim-kind support/reasoning requirements and actual citation ranges passed; meaning remains unverified.');
    apply(7, () => conflicts(output.review, ctx), 'Conflict-side structure, distinct sides, actual refs and task links passed.');
    apply(8, () => coverage(output.review, ctx), 'Required summary coverage occurred exactly once with valid addressed/unmet relationships.');
    apply(9, () => tasks(input, output.review, ctx), 'All inherited originals and task identities preserved; new task sequence, dependencies and assessment relations passed.');
    apply(10, () => disposition(output.review, ctx), 'Disposition priority, named lower active reasons, references and blocking-task relation passed.');
    apply(11, () => actions(output.review, ctx), 'First action kind, consecutive order, earlier-only dependencies and required action fields passed.');
  }
  apply(12, () => branch(output, ctx), 'Review/recheck null relations and forbidden model declaration boundary passed.');
  Object.assign(rows[12], semanticRow(input, semanticCheck));
  return { output, rows };
}
