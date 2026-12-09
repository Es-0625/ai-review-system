"""Write completion Markdown only from a passing, source-bound final audit."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import argparse
import hashlib
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from closure_artifacts import load, sha, verify, write
from closure_continuation import validate_continuation_seal, verify_input_chain


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--audit', type=Path, required=True)
    args = parser.parse_args()
    audit = load(args.audit)
    assert audit['dataset'] == 'holdout' and audit['passed'] is True
    assert audit['numeric_passed'] is True and audit['semantic_available'] is True
    assert all(g['passed'] for g in audit['gates'].values())
    assert audit['semantic_review']['unsupported_evidence_count'] == 0
    assert audit['verified_original_artifacts'] == 54894
    code = load(ROOT/'reports/closure-code-seal.json')
    inputs = load(ROOT/'reports/closure-input-seal.json')
    verify(code['files']); verify(inputs['files'])
    validate_continuation_seal(ROOT, code)
    verify_input_chain(ROOT, code, inputs)
    refs = code['references']
    tests = load(ROOT/refs['tests']['path'])
    assert tests['success'] and not tests['errors'] and not tests['failures']
    for ref in refs.values():
        assert sha(ROOT/ref['path']) == ref['sha256']
    assert audit['bindings'] == {n:sha(ROOT/audit['run']/n)
                                for n in ('run-input-manifest.json','paired-results.jsonl')}
    date = datetime.now(timezone(timedelta(hours=9))).date().isoformat()
    test_count = f"{tests['passed']:,}/{tests['passed']:,}"
    sem = audit['semantic_review']
    public_count = sem['covered_evidence']
    nested_count = audit['gates']['source_evidence_exact_offsets']['checked'] - public_count
    assert nested_count >= 0
    table = ['| 검색 방식 | 첫 정답 문서 | 상위 3개 안 정답 문서 | 무정답 질문에 결과를 반환한 수 |',
             '|---|---:|---:|---:|']
    for arm, label in [('body','본문'),('metadata','기존 메타데이터'),
                       ('improved','개선 검색의 확인된 결과')]:
        m = audit['public_metrics']['arms'][arm]
        table.append(f"| {label} | {m['hit1_correct']}/60 | {m['hit3_correct']}/60 | {m['false_positive']}/12 |")
    m = audit['candidate_metrics']['arms']['improved']
    table.append(f"| 개선 검색의 참고 후보 | {m['hit1_correct']}/60 | {m['hit3_correct']}/60 | {m['false_positive']}/12 — 답으로 표시하지 않음 |")
    table = '\n'.join(table)
    metrics = []
    for gate, label in [('question_form_and_direction','질문 성격·상태 방향'),
                        ('explicit_completion_scope','명시한 완료 범위'),
                        ('answerable_explicit_state_filter','정답 있는 상태 조건'),
                        ('answerable_state_critical_fact','핵심 상태 사실')]:
        g = audit['gates'][gate]
        metrics.append(f"{label} {g['actual']}/{g['denominator']}")
    checks = ' · '.join(metrics)
    local_audit = args.audit.resolve().relative_to(ROOT).as_posix()
    summary = f'''사용자가 선택한 **로컬 시제품 완료 기준으로 첫 작업을 완료했다.** 기존 오류·무정답 처리를 보완하고, 두 개발 자료와 별도 명세·품질 검토를 통과한 코드를 고정한 뒤 독립 새 가상 자료를 세 방식 각각 한 번 실행했다. 이전 실패를 재실행해 새 평가의 성공으로 세지 않았다.

{table}

정답 있음60문항과 없음12문항의 분모는 평가 전에 고정했다. 표의 정답 수는 정답 문서가 해당 순위에 있었는지를 뜻한다. 인용의 정확성은 별도 전수 의미 검토로 확인했다. 개선 검색의 참고 후보는 탐색용이며 확인된 답으로 표시하지 않는다.

새 평가의 공개 인용{public_count}개와 중첩 근거{nested_count}개를 독립 검토했고, 부적합 인용은0개였다. {checks}. 사전에 정한 모든 수용 조건을 통과했다. 전체 검색/검증 시험{test_count}와 서비스61/61도 통과했지만, 시험 통과와 새 자료의 의미 검토 결과는 별개의 증거다.
'''
    changes = '''질문의 실제 대상·상태와 본문 사실을 연결하고 수행일·보고일·접수일·서명일을 분리했다. 같은 물건의 다른 작업 회차와 수량도 구별한다. 보고서·서명 칸·금액의 명시된 소유자가 다르면 주변 제목이나 이전 문장으로 덮지 않는다. 대상이 생략된 경우에는 실제로 진술된 같은 작업·거래의 근거가 필요하며, 공동 거래의 요금을 개별 품목에 임의로 배분하지 않는다. 구입비는 해당 품목의 명시 구입가를 일반가격보다 먼저 확인하고, 같은 범위·금액을 부정하는 기록도 함께 대조한다. 다른 물건의 미정 상태를 가져오거나, 미확정 구입가를 표시가격으로 대신 답하지 않는다. 근거를 연결하지 못하면 답을 보류하고 탐색 후보를 별도로 제공한다.

개발 과정의 정식 실행·사전검토 실패, 수정 전 소스와 원응답을 보존했다. 09에서 새로 작성한 수량 칸 예문의 기대값 오류 한 건은 독립 판정을 남겨 원문을 근거 부족 대조로 유지하고 명시적인 정상 예문을 추가했다. 상속1,062개 시험의 ID·기대값과 원본 시험49파일은 유지했다.'''
    limits = '''완료 범위는 가상 문서와 고정 메타데이터를 사용하는 오프라인 로컬 시제품이다. 모든 한국어 표현이나 실제 사용자 효용을 입증한 것은 아니다. 기존 AX048의 근거 회수 누락은 남으며 원문 사실이 불확실하다는 뜻이 아니다. AZ005·AZ058은 요구한 날짜 역할을 직접 확인하지 못해 보류한다. 정답 문서 회수 기준은100%가 아니며, 해석하지 못한 문장에 대한 보류가 계속 필요하다.

개발 중 기관·거래를 명시하지 않은 선행 가격 정정4건은 초기 기대와 응답의 차이를 그대로 보존했다. 독립 검토자들은 이를 같은 거래의 충돌이라고 확정할 수 없다고 판단했으며, 두 문장에 기관·품목을 명시한 대조와 구분했다. 원시205/209를209/209로 바꾸지 않았다. 문장 사이의 적용 대상 추론은 남은 한계다.

남은 세 작업은 ② 검토 체계의 범용성 검증, ③ 실제 사용자 효용 확인, ④ 운영 준비다. 모두 미착수로 남긴다. 다음 작업은 다른 유형의 아이디어에서도 분류·검토 기준·에이전트 선택이 적절한지 검증하는 것이다. 실제 사용자 문서 수집이나 운영 배포는 이번 완료에 포함하지 않는다.'''
    readme = f'''# P1-R 검색 오류 보완 — 로컬 시제품 완료

> **남은 네 작업: 1/4 완료 · ① 검색 오류 보완 완료 · ② 검토 체계 범용성 검증, ③ 실제 사용자 효용 확인, ④ 운영 준비 미착수.** 기준일: {date} (Asia/Seoul).

{summary}
## 바뀐 동작과 보존

{changes}

이전 실행54,894파일의 해시 보존을 확인했다. 본문·기존 메타데이터 비교 방식과 개발 입력/정답은 유지했다. 새 자료의 작성자와 최초 정답 검토자를 분리했고, 총괄·구현자는 코드 고정 전 의미 내용을 열람하지 않았다. 코드 고정→자료 최초 열람·PDF 추출→입력 고정→각 방식1회→독립 의미 검토→감사 순서의 원본이 남아 있다.

## 검사와 원본 경로

- [새 평가 최종 감사]({local_audit}) · [새 평가 원응답]({audit['run']}/paired-results.jsonl)
- [검색 전체시험]({refs['tests']['path']}) · [서비스 전체시험]({refs['service_tests']['path']})
- [독립 전체 명세]({refs['spec']['path']}) · [별도 전체 품질]({refs['quality']['path']})
- [코드 고정](reports/closure-code-seal.json) · [자료 최초 열람](reports/closure-holdout-first-open.json) · [입력 고정](reports/closure-input-seal.json) · [단발 실행](reports/closure-holdout-attempt.json)
- [사전 완료 기준](PLAN.md) · [범위](SCOPE.md) · [실패부터 수정까지](DEVELOPMENT.md) · [구현 설명](IMPLEMENTATION.md)

## 남은 한계와 다음 작업

{limits}
'''
    prefix = 'ai-review-runs/2026-11-18-09/'
    section = f'''## 48. P1-R 검색 오류 보완의 로컬 완료 ({date})

{summary}
{changes}

이전 실행54,894파일의 보존을 최종 감사에서 확인했다. 1–47절과 기존 변경 이력은 유지하고 이번 결과를 덧붙였다. 완료 기준·분모·정답은 새 평가 전에 고정했고, 코드 승인 후에만 새 자료를 열었다. 저장된 원출력은 사후 수정하지 않았다.

{limits}

[완료 보고서]({prefix}README.md) · [새 평가 최종 감사]({prefix}{local_audit}) · [개발의 실패·보완 기록]({prefix}DEVELOPMENT.md) · [구현 설명]({prefix}IMPLEMENTATION.md)

'''
    main_path = ROOT.parents[1]/'ai-review-system-design.md'
    old = (ROOT/'reports/main-before.md').read_bytes()
    assert main_path.read_bytes() == old, 'Main document changed since preserved snapshot; reconcile before editing.'
    marker = '## 변경 이력'.encode()
    assert old.count(marker) == 1 and '## 48.'.encode() not in old
    for name in ['final-section-48.md','final-changelog-entry-48.md','finalization-record.json']:
        assert not (ROOT/'reports'/name).exists()
    newline = '\r\n' if b'\r\n' in old else '\n'
    section_bytes = section.replace('\n',newline).encode()
    entry_bytes = (newline+f'- {date}: 독립 새 가상 평가와 전체 검증·보존을 통과해 첫 작업을 로컬 시제품 기준으로 완료하고48절에 기록했다. 네 작업1/4 완료이며 나머지 세 작업은 미착수다.'+newline).encode()
    new = old.replace(marker,section_bytes+marker,1)+entry_bytes
    progress = (f'> **전체 진행상황: 남은 네 작업 1/4 완료 · ① 검색 오류 보완 완료 · ② 검토 체계 범용성 검증, ③ 실제 사용자 효용 확인, ④ 운영 준비 미착수.** 사용자가 선택한 로컬 시제품 완료 기준을 충족했다. '
                '독립 새 가상 자료의 세 검색 각1회·전수 의미 검토·전체 시험·원본 보존 결과는 [48절 완료 보고서](ai-review-runs/2026-11-18-09/README.md)에 기록했다. 실제 사용자 효용과 운영 준비는 별도다. 전체 프로젝트의 가중 백분율로 환산하지 않는다.').encode()
    new, n = re.subn(rb'^> [^\r\n]*',lambda _:progress,new,count=1,flags=re.M)
    assert n == 1
    new, n = re.subn(rb'^'+re.escape('- 마지막 갱신: '.encode())+rb'[^\r\n]*',
                    lambda _:f'- 마지막 갱신: {date} (Asia/Seoul)'.encode(),new,count=1,flags=re.M)
    assert n == 1
    body_marker = '## 1. 사용자가 제시한 방향과 설계의 상태'.encode()
    restored = new.replace(section_bytes,b'',1).replace(entry_bytes,b'',1)
    assert restored[restored.index(body_marker):] == old[old.index(body_marker):]
    backup = ROOT/'reports/markdown-before-final'
    backup.mkdir(exist_ok=False)
    for name in ['README.md','DEVELOPMENT.md','IMPLEMENTATION.md']:
        (backup/name).write_bytes((ROOT/name).read_bytes())
    (ROOT/'reports/final-section-48.md').write_bytes(section_bytes)
    (ROOT/'reports/final-changelog-entry-48.md').write_bytes(entry_bytes)
    (ROOT/'README.md').write_text(readme,encoding='utf8')
    main_path.write_bytes(new)
    write(ROOT/'reports/finalization-record.json',{'date_kst':date,'audit_sha256':sha(args.audit),
        'script_sha256':sha(Path(__file__)),'main_before_sha256':hashlib.sha256(old).hexdigest(),
        'main_after_sha256':sha(main_path),'history_preserved':True})
    print('Wrote completion README and section 48 from passing audit; delivery verification remains required.')


if __name__ == '__main__':
    main()
