import { readFileSync } from 'node:fs';

function freeze(value) {
  if (value && typeof value === 'object') {
    Object.values(value).forEach(freeze);
    Object.freeze(value);
  }
  return value;
}

// Shared behavioral definitions; this does not change the wire schema.
export const RULES_FILE = 'f01-rules-v07.json';
export const RULES = freeze(JSON.parse(readFileSync(new URL(`../basis/${RULES_FILE}`, import.meta.url), 'utf8')));

export function renderSharedRules() {
  return [
    `[공통 행동 규칙 — ${RULES.rules_version}]`,
    '[지원 범위 해석]', ...RULES.scope_rules,
    '[기존 요약과 미확인 보존]', ...RULES.summary_transition_rules,
    '[종료 조건의 독립된 의미]',
    ...RULES.completion.map(row => `${row.id}: ${row.definition}`),
    ...RULES.completion_rules,
    '[C03 교육용 가상 대조 예시]',
    ...RULES.c03_examples.flatMap(example => [
      `가상 요청: ${example.input}`,
      `해석: ${example.interpretation}`,
      `C03: ${example.c03}`,
      `다음 질문: ${example.next_question}`
    ]),
    '[검토 상태 표시와 비차단 과제 인계]', ...RULES.presentation_handoff_rules,
    `[공통 행동 규칙 끝 — ${RULES.rules_version}]`
  ].join('\n');
}
