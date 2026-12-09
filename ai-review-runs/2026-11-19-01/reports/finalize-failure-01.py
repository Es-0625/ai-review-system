"""Preserve the actual failed fresh result and continue in a new folder."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from closure_artifacts import load, rows, sha, verify, write


def main():
    audit_path = ROOT / 'reports/holdout-audit-01.json'
    audit = load(audit_path)
    assert audit['dataset'] == 'holdout' and audit['passed'] is False
    assert audit['semantic_available'] is True
    assert audit['verified_original_artifacts'] == 54894
    assert audit['verified_parent09_artifacts'] == 12625
    for name in ('closure-code-seal.json', 'closure-input-seal.json'):
        verify(load(ROOT / 'reports' / name)['files'])
    paired = rows(ROOT / audit['run'] / 'paired-results.jsonl')
    assert len(paired) == 72
    positive = [r for r in paired if r['answerability'] == 'answerable']
    misses = [r for r in positive if not r['improved']['hit3']]
    empty = [r for r in misses if not r['improved']['response']['data']['results']]
    wrong_only = [r for r in misses if r['improved']['response']['data']['results']]
    metrics = audit['public_metrics']['arms']['improved']
    sem = audit['semantic_review']
    code = load(ROOT / 'reports/closure-code-seal.json')
    tests = load(ROOT / code['references']['tests']['path'])
    service = load(ROOT / code['references']['service_tests']['path'])
    date = datetime.now(timezone(timedelta(hours=9))).date().isoformat()
    table = ['| 검색 방식 | 첫 정답 문서 | 상위3개 안 정답 문서 | 무정답에 결과를 반환한 수 |',
             '|---|---:|---:|---:|']
    for arm, label in (('body', '본문 검색'), ('metadata', '기존 메타데이터 검색'), ('improved', '개선 검색의 공개 결과')):
        m = audit['public_metrics']['arms'][arm]
        table.append(f"| {label} | {m['hit1_correct']}/60 | {m['hit3_correct']}/60 | {m['false_positive']}/12 |")
    m = audit['candidate_metrics']['arms']['improved']
    table.append(f"| 개선 검색의 참고 후보 | {m['hit1_correct']}/60 | {m['hit3_correct']}/60 | {m['false_positive']}/12 — 답과 구분 |")
    table = '\n'.join(table)
    failed = [name for name, g in audit['gates'].items() if g['passed'] is not True]
    nested = audit['gates']['source_evidence_exact_offsets']['checked'] - sem['covered_evidence']
    conflict_nested = audit['gates']['source_evidence_exact_offsets']['checked_conflict_spans'] - sem['covered_conflict_evidence']
    assert nested >= 0 and conflict_nested >= 0
    form = audit['gates']['question_form_and_direction']
    unsupported_ids = sorted({r['task_id'] for r in sem['unsupported_evidence']})
    summary = f'''**첫 작업은 아직 완료되지 않았다.** 사용자와 정한 로컬 기준을 유지한 독립 새 가상 평가에서 실패했다. 코드144개를 고정한 뒤 BC36문서·BD72질문을 처음 열고 입력67파일을 고정해 세 검색 방식을 각각1회 실행했다. 실행 뒤 코드·입력·정답·분모·원응답을 바꾸거나 재검색하지 않았다.

{table}

정답 있음60·없음12가 분모다. 개선 공개 첫 정답{metrics['hit1_correct']}/60·상위3개{metrics['hit3_correct']}/60은48/60·54/60 기준에 미달했다. 양성 미회수{len(misses)}개는 공개 결과가 빈{len(empty)}개와 비정답 문서만 공개한{len(wrong_only)}개로 나뉜다. 무정답 오공개는{metrics['false_positive']}/12다. 후보 적중을 확인된 답의 성공으로 세지 않는다.

독립 검토는72문항의 일반 결과 직접 인용{sem['covered_evidence']}개·중첩 원문 구간{nested}개, 충돌 직접 인용{sem['covered_conflict_evidence']}개·중첩 구간{conflict_nested}개와 구조화 필드를 대조했다. 부적합 지원은{sem['unsupported_evidence_count']}개이며 해당 질문은{', '.join(unsupported_ids) or '없음'}이다. 문서 적중과 인용의 의미 정확성을 구분한다.

문의/조건·상태 방향{form['actual']}/{form['denominator']}, 명시 완료 범위{sem['scope_correct']}/{sem['scope_total']}, 상태 조건{sem['explicit_filter_correct']}/{sem['explicit_filter_total']}, 핵심 상태 사실{sem['critical_state_correct']}/{sem['critical_state_total']}이었다. 실제 감사{len(audit['gates'])}개 중{len(audit['gates']) - len(failed)}개가 통과하고{len(failed)}개가 실패했다. 이전 원본67,519개(54,894+12,625)의 해시·크기·목록 보존도 확인했다.
'''
    process = f'''평가 전 단계24는 검색/검증{tests['passed']}/{tests['executed']}·서비스{service['passed']}/{service['executed']}, 세 개발의 실제 비교·독립 의미 판정·감사·명세02·별도 품질02를 통과했다. AX 공개59/60·59/60, AZ58/60·58/60, BB60/60·60/60 및 각 무정답12/12 보류를 유지했다. 다른 작업의 완료/날짜 전이를 막는 마지막 Q1 대조도 독립 명세12개·품질12개에서 통과했다. 이 통과는 새 자료의 정확성이나 첫 작업 완료를 뜻하지 않는다.

모든 개발 중 실패와 수정 전 소스·응답을 보존했다. 새 실제 감사는 실패를 포함해1회만 허용하는 경로로 수행했으며 다른 이름으로 재호출하지 않았다. 문서 작성용 성공 템플릿은 실행하지 않았고 실패 기록을 별도로 남긴다.'''
    next_work = '''직전 새 자료에서는 많은 질문이 공통 요청 계획으로 연결되지 않았고, 그 일부가 기존 답변 경로에서 질문의 정보 종류·상태·부분 범위와 다른 근거를 공개했다. 물 사용량을 묻는데 미완료 상태를 답한 BD023도 포함된다. 한글 수사 범위 파서가 이미 올바로 읽는 사례와 그 제약을 최종 답에 전달하지 못한 문제를 구분한다. 실제 원인 분해는 독립 의미 검토와 별도 구현 분석에 남긴다.

BC/BD를 다음19-02의 recovery-dev로 동일 복사하고 AX·AZ·BB와 함께 네 개발 자료로 유지한다. 질문의 필수 요구를 모든 답변 경로에 전달하고, 명시 업무·세부 작업·약칭과 사실의 관계를 공통으로 처리한다. 다음 독립 BE/BF 자료는 별도 작성·최초 정답 QA 뒤 새 코드 고정 후에만 열어 한 번 평가한다. 동일 실패 자료를 새 평가의 성공으로 재집계하거나 통과선을 낮추지 않는다. 검토 체계 범용성·실제 사용자 효용·운영 준비의 나머지 세 작업은 미착수다.'''
    links = '''[실제 단발 실패 감사](reports/holdout-audit-01.json) · [원응답](reports/holdout-01/paired-results.jsonl) · [독립 의미 판정](reports/semantic-holdout-01.json) · [독립 검토 설명](reports/spec-holdout-01/review.md)

[전체 검색 시험](reports/final-search-03/result.json) · [서비스 시험](reports/final-service-03/result.json) · [명세02](reports/specification-02/review.md) · [품질02](reports/quality-02/review.md) · [개발 기록](DEVELOPMENT.md)

[다음 계획](../2026-11-19-02/PLAN.md) · [다음 작업 폴더](../2026-11-19-02/README.md)'''
    readme = f'''# P1-R 세 번째 독립 새 평가 실패와 후속 보완

> **남은 네 작업: 0/4 완료 · ① 검색 오류 보완 진행 중 · 나머지 세 작업 미착수.** 기준일: {date} (Asia/Seoul). 로컬 기준 미달이므로 별도 다음 폴더에서 계속한다.

{summary}
## 개발 검증과 새 평가의 구분

{process}

## 남은 보완과 다음 실행

{next_work}

{links}
'''
    implementation = f'''# 단계24의 고정 구현과 실패 범위

질문의 요구 항목·조건·배경과 원문의 사건·속성 역할을 분리하는 로컬 규칙 시제품이다. 지원하는 표현은 같은 업무·동작·사건에 모든 요구를 연결하며, 다른 업무의 완료를 빌려 쓰거나 작성일과 수행일을 섞는 경계를 보완했다. 본문/기존 메타데이터 검색, 소유자·버전·할당량 계약과 고정 가상 메타데이터는 유지했다. 외부 모델이나 실제 사용자 문서는 사용하지 않았다.

{summary}
{process}

{next_work}

{links}
'''
    prefix = 'ai-review-runs/2026-11-19-01/'
    section = f'''## 49. P1-R 세 개발 통과 후 독립 새 평가 실패와 공통 처리 보완 ({date})

{summary}
{process}

{next_work}

[실패 보고서]({prefix}README.md) · [실제 감사]({prefix}reports/holdout-audit-01.json) · [독립 의미 검토]({prefix}reports/spec-holdout-01/review.md) · [다음 계획](ai-review-runs/2026-11-19-02/PLAN.md)

'''
    main_path = ROOT.parents[1] / 'ai-review-system-design.md'
    original = (ROOT / 'reports/main-before.md').read_bytes()
    assert main_path.read_bytes() == original
    marker = '## 변경 이력'.encode()
    assert original.count(marker) == 1 and '## 49.'.encode() not in original
    nl = '\r\n' if b'\r\n' in original else '\n'
    sb = section.replace('\n', nl).encode()
    entry = (nl + f'- {date}: 세 개발 검증과1,195/1,195·서비스61/61 뒤 독립 새 평가에서 공개10/60·10/60, 무정답 오공개1/12, 부적합 지원{sem["unsupported_evidence_count"]}개로 실패했다.19-01 원본과 실제 감사·독립 검토를49절에 보존하고19-02에서 계속한다. 네 작업0/4 완료다.' + nl).encode()
    updated = original.replace(marker, sb + marker, 1) + entry
    progress = (f'> **전체 진행상황: 남은 네 작업 0/4 완료 · ① 검색 오류 보완 진행 중 · ② 검토 체계 범용성 검증, ③ 실제 사용자 효용 확인, ④ 운영 준비 미착수.** '
                f'19-01은 전체시험1,195/1,195·서비스61/61와 세 개발 검증을 통과했으나 새 평가에서 공개10/60·10/60, 무정답 오공개1/12, 부적합 지원{sem["unsupported_evidence_count"]}개로 실패했다. '
                '49절에 원본을 보존하고 [다음 계획](ai-review-runs/2026-11-19-02/PLAN.md)에 따라 공통 질문 제약과 원문 근거 연결을 보완한다. 완료 기준을 낮추거나 같은 새 평가를 성공할 때까지 재실행하지 않는다. 전체 프로젝트의 가중 백분율로 환산하지 않는다.').encode()
    updated, count = re.subn(rb'^> [^\r\n]*', lambda _: progress, updated, count=1, flags=re.M)
    assert count == 1
    body = '## 1.'.encode()
    restored = updated.replace(sb, b'', 1).replace(entry, b'', 1)
    assert restored[restored.index(body):] == original[original.index(body):]
    backup = ROOT / 'reports/markdown-before-failure'
    backup.mkdir(exist_ok=False)
    for name in ('README.md', 'DEVELOPMENT.md', 'IMPLEMENTATION.md'):
        if (ROOT / name).exists():
            (backup / name).write_bytes((ROOT / name).read_bytes())
    (ROOT / 'README.md').write_text(readme, encoding='utf8')
    (ROOT / 'IMPLEMENTATION.md').write_text(implementation, encoding='utf8')
    with (ROOT / 'DEVELOPMENT.md').open('a', encoding='utf8') as f:
        f.write('\n## 실제 단발 새 평가의 실패\n\n' + summary + '\n' + process + '\n\n' + next_work + '\n\n' + links + '\n')
    (ROOT / 'reports/failure-section-49.md').write_bytes(sb)
    (ROOT / 'reports/failure-changelog-entry-49.md').write_bytes(entry)
    main_path.write_bytes(updated)
    write(ROOT / 'reports/failure-finalization-01.json', {
        'passed': True, 'scope': 'Recording integrity only; search acceptance failed.',
        'main_before_sha256': sha(ROOT / 'reports/main-before.md'), 'main_after_sha256': sha(main_path),
        'audit_sha256': sha(audit_path), 'script_sha256': sha(Path(__file__)),
        'failed_gates': failed, 'positive_misses': len(misses), 'empty_public': len(empty),
        'wrong_only_public': len(wrong_only), 'unsupported_evidence': sem['unsupported_evidence_count'],
        'preserved_files': 67519, 'first_workstream_complete': False})
    print({'failure_recorded': True, 'workstreams_completed': 0, 'continue_in': '2026-11-19-02'})


if __name__ == '__main__':
    main()
