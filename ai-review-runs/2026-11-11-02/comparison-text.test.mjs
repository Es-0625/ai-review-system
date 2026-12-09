import test from 'node:test';
import assert from 'node:assert/strict';
import {containsProtocolText} from './comparison-text.mjs';

const rules = '선택 이유: selection_reason\n집계: ratio_of_medians\n';
test('recognizes the same protocol across LF and Windows CRLF transport', () => {
  assert.equal(containsProtocolText('입력\r\n' + rules.replace(/\n/g, '\r\n') + '사례', rules), true);
});
test('accepts an unchanged LF protocol', () => {
  assert.equal(containsProtocolText('입력\n' + rules + '사례', rules), true);
});
test('rejects changed key, changed aggregation and missing rule despite newline handling', () => {
  for (const changed of [rules.replace('selection_reason', 'reason'), rules.replace('ratio_of_medians', 'median_of_ratios'), rules.split('\n')[0] + '\n']) {
    assert.equal(containsProtocolText(changed.replace(/\n/g, '\r\n'), rules), false);
  }
});
