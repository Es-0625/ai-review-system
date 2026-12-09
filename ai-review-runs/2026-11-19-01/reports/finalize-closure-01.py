"""Prepare completion records only after the real one-shot acceptance audit passes.

This is documentation tooling, not an acceptance check or a search rerun.
It refuses to run before the sealed tests, three development audits and fresh
audit exist and pass. Earlier experiment artifacts are never rewritten.
"""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import argparse
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from closure_artifacts import load, rows, sha, verify, write
from closure_generation import validate_generation_seal, validate_generation_inputs


def local(path):
    path = Path(path)
    path = (ROOT / path).resolve() if not path.is_absolute() else path.resolve()
    assert path.is_relative_to(ROOT) and path.is_file(), str(path)
    return path


def link(path):
    return Path(path).resolve().relative_to(ROOT).as_posix()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--audit', default='reports/holdout-audit-01.json')
    parser.add_argument('--semantic', required=True)
    args = parser.parse_args()
    audit_path, semantic_path = local(args.audit), local(args.semantic)
    audit = load(audit_path)
    assert audit['dataset'] == 'holdout' and audit['passed'] is True
    assert audit['numeric_passed'] is True and audit['semantic_available'] is True
    assert all(g['passed'] is True for g in audit['gates'].values())
    assert audit['semantic_review']['unsupported_evidence_count'] == 0
    assert audit['verified_original_artifacts'] == 54894
    assert audit['verified_parent09_artifacts'] == 12625
    code = load(ROOT / 'reports/closure-code-seal.json')
    inputs = load(ROOT / 'reports/closure-input-seal.json')
    validate_generation_seal(ROOT, code)
    validate_generation_inputs(ROOT, code, inputs)
    verify(code['files'])
    verify(inputs['files'])
    refs = code['references']
    path = lambda key: local(refs[key]['path'])
    search, service = load(path('tests')), load(path('service_tests'))
    assert search['executed'] == search['passed'] >= 1128
    assert service['executed'] == service['passed'] == 61
    assert all(load(path(key))['passed'] is True for key in ('spec', 'quality'))
    semantic = load(semantic_path)
    assert semantic['dataset'] == 'holdout' and len(semantic['rows']) == 72
    assert semantic['bindings'] == audit['bindings']
    actual_attempt = load(ROOT / 'reports/closure-holdout-audit-attempt.json')
    assert local(actual_attempt['output']) == audit_path
    qa = load(ROOT / 'reports/qa-final-verification-01.json')
    assert qa['passed'] is True and not qa['errors']
    date = datetime.now(timezone(timedelta(hours=9))).date().isoformat()

    table = ['| 검색 방식 | 첫 정답 문서 | 상위3개 안 정답 문서 | 무정답에 결과를 반환한 수 |',
             '|---|---:|---:|---:|']
    for arm, label in (('body', '본문 검색'), ('metadata', '기존 메타데이터 검색'), ('improved', '개선 검색의 확인된 결과')):
        m = audit['public_metrics']['arms'][arm]
        table.append(f"| {label} | {m['hit1_correct']}/60 | {m['hit3_correct']}/60 | {m['false_positive']}/12 |")
    candidate = audit['candidate_metrics']['arms']['improved']
    table.append(f"| 개선 검색의 참고 후보 | {candidate['hit1_correct']}/60 | {candidate['hit3_correct']}/60 | {candidate['false_positive']}/12 — 답과 구분 |")
    table = '\n'.join(table)
    development = []
    misses = {}
    for label, prefix in (('AX', 'development'), ('AZ', 'promoted'), ('BB', 'expanded')):
        dev = load(path(prefix + '_audit'))
        assert dev['passed'] is True and all(g['passed'] is True for g in dev['gates'].values())
        m = dev['public_metrics']['arms']['improved']
        development.append(f"{label} 첫 정답{m['hit1_correct']}/60·상위3개{m['hit3_correct']}/60")
        misses[label] = [r['task_id'] for r in rows(path(prefix + '_paired'))
                         if r['answerability'] == 'answerable' and not r['improved']['hit3']]
    fresh_run = (ROOT / audit['run']).resolve()
    assert fresh_run.is_relative_to(ROOT / 'reports')
    fresh_misses = [r['task_id'] for r in rows(fresh_run / 'paired-results.jsonl')
                    if r['answerability'] == 'answerable' and not r['improved']['hit3']]
    scope = audit['semantic_review']
    nested_spans = audit['gates']['source_evidence_exact_offsets']['checked'] - scope['covered_evidence']
    assert nested_spans >= 0
    form = audit['gates']['question_form_and_direction']
    metrics = audit['public_metrics']['arms']['improved']
    preservation = audit['verified_original_artifacts'] + audit['verified_parent09_artifacts']
    development_text = ', '.join(development)
    miss_text = '; '.join(label + ': ' + (', '.join(ids) or '없음') for label, ids in misses.items())
    fresh_miss_text = ', '.join(fresh_misses) or '없음'
    summary = f'''**첫 작업 ‘검색 오류 보완’을 사용자와 정한 로컬 시제품 기준으로 완료했다.** 사전에 고정한 통과선을 유지하고 독립 새 가상 자료의 실제 단발 평가와 독립 의미 검토, 감사·원본 보존을 확인했다. 나머지 세 작업은 미착수다.

{table}

새 평가 문서36개·질문72개(정답 있음60·없음12)를 준비했다. 원천·메타데이터·질문 작성과 정답 QA를 분리했으며, 최초 QA는 정답표를 보지 않고72×12=864판정을 먼저 저장했다. 최종 정답은{qa['accepted_document_pairs']}개 문서 쌍이다. 코드 고정 뒤 최초 열람/PDF 생성 → 입력 고정 → 세 검색 각1회 → 독립 전수 의미 검토 → 실제 감사1회 순서로 진행했다. 검색 결과를 보고 입력·정답·분모를 바꾸거나 새 검색을 반복하지 않았다.

공개 첫 정답{metrics['hit1_correct']}/60·상위3개{metrics['hit3_correct']}/60은 각각48/60·54/60 이상 기준을 충족했다. 각 질문 유형의 기준도 통과했고, 무정답12개는 모두 빈 공개 결과였다. 참고 후보는 확인된 답과 따로 집계한다.

문의/조건·상태 방향{form['actual']}/{form['denominator']}, 명시 완료 범위{scope['scope_correct']}/{scope['scope_total']}, 명시 상태 조건{scope['explicit_filter_correct']}/{scope['explicit_filter_total']}, 핵심 상태 사실{scope['critical_state_correct']}/{scope['critical_state_total']}이었다. 독립 검토가 대조한 공개 직접 인용{scope['covered_evidence']}건·중첩 원문 구간{nested_spans}건과 충돌 인용{scope['covered_conflict_evidence']}건에서 부적합 지원0건이었다. 구조화 필드도 검토 범위에 포함했다. 실제 최종 감사{len(audit['gates'])}개 게이트가 모두 통과했고, 이전 원본{preservation:,}파일을 보존했다.
'''
    process = f'''개발 자료는{development_text}이며 각 무정답12개를 보류했다. 이전에 노출한 BB는 개발용으로만 집계했다. 최종 동일 소스에서 검색/검증{search['passed']}/{search['executed']}, 서비스{service['passed']}/{service['executed']} 시험을 통과했고, 상속1,128개 검색 시험의 ID·의미 기대값과 서비스61개를 유지했다. 단위 시험 통과와 새 자료의 의미 정확성을 별도 근거로 확인했다.

보완은 질문의 요구 항목·조건·배경과 원문의 사건/속성 역할을 분리하는 데 집중했다. 병렬 요구의 일부만 맞는 답, 다른 업무의 상태 전이, 부분 범위 누락과 잘못된 숫자 추출, 작성일/사건일 및 최초/재허가 혼동을 정상·음성 대조로 확인했다. 개발 중 발견한 실패와 수정 전 소스·원응답은 DEVELOPMENT.md 및 개별 보고서에 보존했다.

검사 도구는 세 개발 묶음과 독립 명세·품질 검토의 정확한 코드/입력/출력을 필수로 연결한다. 실제 인덱스의 NFKC 정규화·독립 ‘문서’ 제외 규칙을 맞추고, 현 입력 작성 규약과 PDF 생성의 검사를 공유했다. 내부 ID 힌트와 실제 새 감사의 재시도도 차단한다. 검토 중 발견한 절차 결함과 호출 오류를 삭제하지 않았다.'''
    limits = f'''이 완료는 로컬 가상 표본과 사전에 고정한 기준의 통과다. 모든 한국어 표현·실제 사용자 효용·운영 준비를 검증한 것은 아니다. 명확한 원문 사실도 지원하지 않는 문법이면 회수하지 못할 수 있으며, 이때 파서의 미회수를 원문 사실의 불확실로 재분류하지 않는다. 원문이 완료를 보고한다는 관찰과 실제 현장의 완료를 외부 검증하는 일도 구분한다.

개발 상위3개 미회수: {miss_text}. 새 평가 상위3개 미회수: {fresh_miss_text}. 이 목록을 숨기거나 후보를 정답으로 올리지 않았다. 과거 품질 대조의 기관·거래 귀속이 불명확했던 네 원시 사례는 이전205/209 기록과 독립 판정을 보존하며, 이번 결과를 그 사례의 의미 확정으로 확대하지 않는다.

남은 세 작업은② 검토 체계 범용성 검증,③ 실제 사용자 효용 확인,④ 운영 준비다. 이번 요청에서는 첫 작업 완료까지만 진행했다.'''
    links = f'''[실제 새 평가 감사]({link(audit_path)}) · [단발 원응답]({link(fresh_run / 'paired-results.jsonl')}) · [독립 의미 판정]({link(semantic_path)})

[전체 검색 시험]({link(path('tests'))}) · [서비스 시험]({link(path('service_tests'))}) · [명세 승인]({link(path('spec'))}) · [별도 품질 승인]({link(path('quality'))})

[세 개발 감사: AX]({link(path('development_audit'))}) · [AZ]({link(path('promoted_audit'))}) · [BB]({link(path('expanded_audit'))}) · [개발 기록](DEVELOPMENT.md) · [기준](PLAN.md) · [구현 설명](IMPLEMENTATION.md)'''
    readme = f'''# P1-R 검색 오류 보완의 로컬 완료

> **남은 네 작업: 1/4 완료 · ① 검색 오류 보완 완료 · ②~④ 미착수.** 기준일: {date} (Asia/Seoul). 네 작업의 개수이며 전체 프로젝트의 가중 백분율은 아니다.

{summary}
## 구현·검사와 실제 평가의 구분

{process}

## 남은 한계와 작업

{limits}

{links}
'''
    implementation = f'''# P1-R 현재 구현과 검증 범위

질문을 요구 항목·대상·조건·배경으로 나누고, 원문은 질문과 독립적인 사건/속성 후보로 읽는다. 모든 요구를 같은 업무와 해당 사건에 연결한 근거만 공개 답으로 사용한다. 해석하지 못한 병렬 항목도 남겨 부분 답변을 차단한다. 지원하는 기존 날짜·서명·가격 등 전용 판정과 연결하며, 수행일·접수일·서명일·작성일과 실제 장소·접수 장소를 구분한다.

관찰 상태·수행 범위·질문 조건 충족은 별도 필드다. 소수·쉼표 등 지원하지 않는 숫자나 유효하지 않은 범위는 원문 표현을 보존하고 미해석으로 남긴다. 다른 업무·논의 완료·가정·보고 부정은 해당 작업의 확정 완료를 입증하지 않는다. 자료가 부족하면 확인된 결과를 비우고 참고 후보를 별도로 제공한다.

원문 인용과 중첩 근거는 실제 문자 위치에 연결한다. 본문 검색과 기존 메타데이터 검색은 비교 기준으로 유지하며 소유자·버전·할당량 계약도 보존한다. 메타데이터는 고정된 가상 기록이고 외부 모델이나 실제 사용자 문서를 사용하지 않았다.

{process}

{limits}

구현·실행 근거는 [README](README.md), 상세 지원 경계와 수정 전 실패는 [DEVELOPMENT](DEVELOPMENT.md), 공통 의미 규약은 [EVIDENCE-CONTRACT](EVIDENCE-CONTRACT.md)에 연결한다. 기준 완화나 새 평가 재실행으로 통과를 만들지 않는다.
'''
    prefix = 'ai-review-runs/2026-11-19-01/'
    section = f'''## 49. P1-R 첫 검색 작업의 로컬 완료 ({date})

{summary}
{process}

{limits}

[최종 보고서]({prefix}README.md) · [실제 감사]({prefix}{link(audit_path)}) · [독립 의미 판정]({prefix}{link(semantic_path)}) · [개발 기록]({prefix}DEVELOPMENT.md)

'''
    main_path = ROOT.parents[1] / 'ai-review-system-design.md'
    original = (ROOT / 'reports/main-before.md').read_bytes()
    assert main_path.read_bytes() == original, 'Main document changed since the preserved snapshot'
    marker = '## 변경 이력'.encode()
    assert original.count(marker) == 1 and '## 49.'.encode() not in original
    nl = '\r\n' if b'\r\n' in original else '\n'
    section_bytes = section.replace('\n', nl).encode()
    entry = (nl + f'- {date}: 새 독립 가상 자료의 단발 평가에서 공개 첫 정답{metrics["hit1_correct"]}/60·상위3개{metrics["hit3_correct"]}/60·부적합 지원0건과 전체 검증을 확인해 첫 검색 작업의 로컬 완료를49절에 기록했다. 이전 원본{preservation:,}파일을 보존했으며 네 작업1/4 완료다.' + nl).encode()
    updated = original.replace(marker, section_bytes + marker, 1) + entry
    progress = (f'> **전체 진행상황: 남은 네 작업 1/4 완료 · ① 검색 오류 보완 완료 · ② 검토 체계 범용성 검증, ③ 실제 사용자 효용 확인, ④ 운영 준비 미착수.** '
                f'사전에 고정한 로컬 기준으로 새 독립 평가 공개 첫 정답{metrics["hit1_correct"]}/60·상위3개{metrics["hit3_correct"]}/60, 무정답12/12 보류·부적합 지원0건을 확인했다. '
                f'검색/검증{search["passed"]}/{search["executed"]}·서비스61/61 및 실제 감사·이전 원본{preservation:,}파일 보존 결과는 [49절 실행 보고서]({prefix}README.md)에 있다. 전체 프로젝트의 가중 백분율이나 실사용·운영 완료를 뜻하지 않는다.').encode()
    updated, n = re.subn(rb'^> \*\*\xec\xa0\x84\xec\xb2\xb4 \xec\xa7\x84\xed\x96\x89\xec\x83\x81\xed\x99\xa9:[^\r\n]*', progress, updated, count=1, flags=re.M)
    assert n == 1
    first = '## 1.'.encode()
    assert updated[updated.index(first):updated.index('## 49.'.encode())] == original[original.index(first):original.index(marker)]
    assert updated[updated.index(marker):-len(entry)] == original[original.index(marker):]
    backup = ROOT / 'reports/markdown-before-completion'
    backup.mkdir(exist_ok=False)
    for name, content in (('README.md', readme), ('IMPLEMENTATION.md', implementation)):
        target = ROOT / name
        if target.exists():
            (backup / name).write_bytes(target.read_bytes())
        target.write_text(content, encoding='utf8')
    (backup / 'DEVELOPMENT.md').write_bytes((ROOT / 'DEVELOPMENT.md').read_bytes())
    with (ROOT / 'DEVELOPMENT.md').open('a', encoding='utf8') as f:
        f.write('\n## 실제 단발 평가 후 완료 판정\n\n' + summary + '\n' + links + '\n')
    (ROOT / 'reports/completion-section-49.md').write_bytes(section_bytes)
    (ROOT / 'reports/completion-changelog-entry-49.md').write_bytes(entry)
    main_path.write_bytes(updated)
    write(ROOT / 'reports/completion-finalization-01.json', {
        'passed': True, 'scope': 'Document generation; final saved-document delivery verification remains separate',
        'audit_sha256': sha(audit_path), 'main_before_sha256': sha(ROOT / 'reports/main-before.md'),
        'main_after_sha256': sha(main_path), 'section_sha256': sha(ROOT / 'reports/completion-section-49.md'),
        'readme_sha256': sha(ROOT / 'README.md'), 'implementation_sha256': sha(ROOT / 'IMPLEMENTATION.md'),
        'search_tests': search['passed'], 'service_tests': service['passed'], 'preserved_files': preservation,
        'development_misses': misses, 'fresh_misses': fresh_misses})
    print({'documentation_written': True, 'workstreams_completed': 1, 'total_workstreams': 4})


if __name__ == '__main__':
    main()
