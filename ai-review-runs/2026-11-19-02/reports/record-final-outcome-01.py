"""Record an observed one-shot result; never run search or change acceptance."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import hashlib
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from closure_artifacts import load, rows, sha, verify, write
from closure_successor import validate_generation_seal, validate_generation_inputs


def main():
    audit_path = ROOT / 'reports/holdout-audit-01.json'
    audit = load(audit_path)
    assert audit['dataset'] == 'holdout'
    code_path = ROOT / 'reports/closure-code-seal.json'
    input_path = ROOT / 'reports/closure-input-seal.json'
    code, inputs = load(code_path), load(input_path)
    verify(code['files']); verify(inputs['files'])
    validate_generation_seal(ROOT, code)
    validate_generation_inputs(ROOT, code, inputs)
    refs = code['references']
    refpath = lambda name: ROOT / refs[name]['path']
    for item in refs.values():
        assert sha(ROOT / item['path']) == item['sha256']
    search, service = load(refpath('tests')), load(refpath('service_tests'))
    assert search['success'] and search['passed'] == search['executed'] >= 1195
    assert service['exit_code'] == 0 and service['passed'] == service['executed'] == 61
    attempt = load(ROOT / 'reports/closure-holdout-audit-attempt.json')
    assert (ROOT / attempt['output']).resolve() == audit_path
    run = ROOT / audit['run']
    assert audit['bindings'] == {name: sha(run / name) for name in ('run-input-manifest.json', 'paired-results.jsonl')}
    semantic_ref = attempt['bindings']['semantic_review']
    semantic_path = ROOT / semantic_ref['path']
    assert sha(semantic_path) == semantic_ref['sha256']
    semantic = load(semantic_path)
    assert semantic['bindings'] == audit['bindings'] and len(semantic['rows']) == 72
    assert audit['semantic_available'] is True
    expected_preservation = (54894, 12625, 6923)
    actual_preservation = tuple(audit[key] for key in ('verified_original_artifacts', 'verified_parent09_artifacts', 'verified_parent1901_artifacts'))
    assert actual_preservation == expected_preservation
    preserved = sum(actual_preservation)
    passed = audit['passed'] is True
    failed_gates = [name for name, value in audit['gates'].items() if value['passed'] is not True]
    if passed:
        assert audit['numeric_passed'] and not failed_gates
        assert audit['semantic_review']['unsupported_evidence_count'] == 0
    else:
        assert failed_gates
    qa = load(ROOT / 'reports/qa-independent-ready-20261118T195720571292Z.json')
    assert qa['ready'] and all(qa['checks'].values())
    for name, expected in qa['artifacts'].items():
        assert sha(ROOT / name) == expected
    date = datetime.now(timezone(timedelta(hours=9))).date().isoformat()
    count = 1 if passed else 0
    status = '완료' if passed else '진행 중'
    table = ['| 검색 방식 | 첫 결과에 정답 문서 | 상위3개에 정답 문서 | 무정답에 공개 결과 반환 |', '|---|---:|---:|---:|']
    for arm, label in (('body', '본문 검색'), ('metadata', '기존 메타데이터 검색'), ('improved', '개선 검색의 확인된 결과')):
        metric = audit['public_metrics']['arms'][arm]
        table.append(f"| {label} | {metric['hit1_correct']}/60 | {metric['hit3_correct']}/60 | {metric['false_positive']}/12 |")
    table = '\n'.join(table)
    candidate = audit['candidate_metrics']['arms']['improved']
    candidate_text = f"표는 문항마다 첫 결과 또는 상위3개에 정답 문서가 하나 이상 있는지를 집계하며, 모든 정답 문서를 회수했다는 뜻은 아니다. 개선 검색의 참고 후보는 첫 정답{candidate['hit1_correct']}/60·상위3개{candidate['hit3_correct']}/60이다. 참고 후보는 확인된 답과 분리하며 무정답의 후보 존재를 답변 성공으로 세지 않는다."
    public = audit['public_metrics']['arms']['improved']
    sr = audit['semantic_review']
    direct = sr['covered_evidence']
    nested = audit['gates']['source_evidence_exact_offsets']['checked'] - direct
    conflict_direct = sr['covered_conflict_evidence']
    conflict_nested = audit['gates']['source_evidence_exact_offsets']['checked_conflict_spans'] - conflict_direct
    assert nested >= 0 and conflict_nested >= 0
    form = audit['gates']['question_form_and_direction']
    dev_lines, dev_misses = [], {}
    for label, prefix in (('AX', 'development'), ('AZ', 'promoted'), ('BB', 'expanded'), ('BD', 'recovery')):
        dev = load(refpath(prefix + '_audit'))
        assert dev['passed'] is True and all(g['passed'] for g in dev['gates'].values())
        m = dev['public_metrics']['arms']['improved']
        dev_lines.append(f"{label} {m['hit1_correct']}/60·{m['hit3_correct']}/60")
        dev_misses[label] = [r['task_id'] for r in rows(refpath(prefix + '_paired')) if r['answerability'] == 'answerable' and not r['improved']['hit3']]
    fresh_misses = [r['task_id'] for r in rows(run / 'paired-results.jsonl') if r['answerability'] == 'answerable' and not r['improved']['hit3']]
    dev_miss_text = '; '.join(k + ': ' + (', '.join(v) or '없음') for k, v in dev_misses.items())
    fresh_miss_text = ', '.join(fresh_misses) or '없음'
    if passed:
        conclusion = '**첫 작업 ‘검색 오류 보완’을 사용자가 선택한 로컬 시제품 기준으로 완료했다.** 사전에 정한 기준을 유지한 새 독립 평가, 근거 의미 검토, 실제 감사와 원본 보존을 확인했다. 나머지 세 작업은 미착수다.'
    else:
        conclusion = '**새 독립 평가가 사전 기준에 미달해 첫 작업을 완료하지 않았다.** 실제 단발 실패와 모든 원응답을 보존한다. 실패 기준: ' + ', '.join(failed_gates) + '. 새 자료는 후속 개발용으로만 전환하며 성공할 때까지 이 평가를 재실행하지 않는다.'
    result = f'''{conclusion}

{table}

{candidate_text}

새 가상 자료는 문서36개·질문72개(정답 있음60·없음12)다. 원천·메타데이터·질문·독립 QA를 분리했으며, 최초 QA의72×12=864개 후보 판정을 정답표 열람 전에 저장했다. 최종 정답 문서 쌍은{qa['counts']['accepted_pairs']}개이고 작성자 대비 질문·정답·주석 변경은0이다. 코드 고정 → 최초 열람/PDF 생성 → 입력 고정 → 같은 조건의 세 검색 각1회 → 독립 전수 의미 판정 → 실제 감사1회의 순서를 지켰다.

질문 모드·방향{form['actual']}/{form['denominator']}, 명시 범위{sr['scope_correct']}/{sr['scope_total']}, 상태 조건{sr['explicit_filter_correct']}/{sr['explicit_filter_total']}, 핵심 상태 사실{sr['critical_state_correct']}/{sr['critical_state_total']}이다. 공개 직접{direct}·중첩{nested}개, 충돌 직접{conflict_direct}·중첩{conflict_nested}개의 원문 근거와 구조화 필드를 독립 검토했다. 부적합 지원은{sr['unsupported_evidence_count']}건이다. 실제 감사{len(audit['gates'])}개 기준 중{len(audit['gates'])-len(failed_gates)}개 통과·{len(failed_gates)}개 실패이고, 이전{preserved:,}파일을 원장과 대조해 보존했다.
'''
    process = f'''네 개발 자료의 공개 첫/상위3개 적중은 {', '.join(dev_lines)}이며 무정답 각12개를 모두 보류했다. 기존1195개 검색 시험의 ID·소스·기대 의미와 서비스61개를 유지하고, 같은 최종 소스에서 검색/검증{search['passed']}/{search['executed']}·서비스61/61 시험을 통과했다. 시험 통과와 새 자료에 대한 답변·근거의 정확성은 별도로 확인했다.

질문의 정보 요구·승인/완료 조건·전체/부분 범위를 모든 답변 경로에 전달하고, 원문의 업무·동작·값 소유자에 연결했다. 명시한 다른 업무의 가격·입회자·날짜, 다른 기관의 같은 약칭, 전언·부정 값을 확정 답으로 옮기지 않도록 보완했다. 이전 사전 검토에서 발견한7개·2개·1개 실패와 수정 전후 대조는 그대로 보존했다. 사전 명세 대조22개와 이전 인용25개, 신규 회귀의 정상 API 검사 수를 서로 중복되는 검사로 구분한다.

별도 품질 검토의 원6대조 중2개에서는 동일 업무·범위·시점의 완료/미완료를 한쪽 상태로 확정하는 오류가 있었다. 이 원실패도 보존한 뒤 요청한 상태를 고르기 전에 상반 근거의 쌍을 확인하도록 보완했다. 같은 관측의 두 인용을 충돌로 유지하고 확정 답을 보류하며, 다른 시점의 상태 변화나 부분/전체는 구별한다. 소스가 바뀌었으므로 전체 시험과 네 개발·감사·승인을 새 번호로 다시 연결했다.

검사 도구는 네 개발 입력과 응답, 시험, 명세·별도 품질 검토를 정확한 해시로 연결한다. 실제 새 평가와 감사는 각각 한 번만 허용하고, 기존19-01 실패를 성공 기록으로 바꾸지 않았다.'''
    limits = f'''이 판정의 범위는 로컬 시제품과 가상 표본이다. 모든 한국어 표현, 실제 사용자 효용, 운영 준비를 완료했다는 뜻이 아니다. 개발 상위3개 미회수는 {dev_miss_text}. 새 평가 상위3개 미회수는 {fresh_miss_text}. BD021은 정답이 있지만 전달 날짜 연결을 놓친 사례로 유지하며 원문 사실의 불확실이나 무정답으로 바꾸지 않는다.

새 평가의 독립 전수 검토에서는 정답 문서112쌍 중95쌍의 공개 근거가 누락됐으며, 그중30쌍은 같은 질문에 다른 정답 문서가 공개된 경우다. 이는 정답 문서가 전혀 회수되지 않은45개 질문이나 부적합 공개 지원6건과 집계 단위가 다르다. [전체 의미 검토]({ROOT.as_posix()}/reports/spec-holdout-01/review.md)에 문항·문서·근거별 판단을 보존했다.

BD의 정답 문서 쌍 미회수는17개이고 그중16쌍의 질문에는 다른 정답 문서가 공개됐다. 별도 실험 설명의 query_constraints에는 BD042·057·072의 승인 해석, BD058의 대상명, BD051·067의 배경 분리 한계6개를 남겼다. 이 객체는 공개 API 응답에 없고 해당 공개 답의 근거·대상은 맞았지만, 내부 경로의 인과나 다른 입력에서도 영향이 없다는 검증은 아니다. [독립 검토 기록]({ROOT.as_posix()}/reports/spec-recovery-prepare-01/review.md)에 구분해 보존했다.

남은 세 작업은② 검토 체계 범용성 검증,③ 실제 사용자 효용 확인,④ 운영 준비다. 이번에는 첫 작업의 로컬 완료까지를 범위로 삼았으며 세 작업에 착수하지 않았다.'''
    rel = lambda p: p.resolve().relative_to(ROOT).as_posix()
    links = f"[실제 새 감사]({rel(audit_path)}) · [새 원응답]({rel(run/'paired-results.jsonl')}) · [독립 의미 판정]({rel(semantic_path)}) · [검색 시험]({rel(refpath('tests'))}) · [서비스 시험]({rel(refpath('service_tests'))}) · [명세]({rel(refpath('spec'))}) · [품질]({rel(refpath('quality'))})"
    dev_links = ' · '.join(f"[{label} 감사]({rel(refpath(prefix+'_audit'))})" for label,prefix in (('AX','development'),('AZ','promoted'),('BB','expanded'),('BD','recovery')))
    progress = f'남은 네 작업: {count}/4 완료 · ① 검색 오류 보완 {status} · ②~④ 미착수'
    readme = f'# P1-R 검색 오류 보완 결과\n\n> **{progress}** · {date} (Asia/Seoul). 작업 개수이며 프로젝트의 가중 백분율은 아니다.\n\n{result}\n{process}\n\n{limits}\n\n{links}\n\n{dev_links}\n\n[개발 기록](DEVELOPMENT.md) · [구현](IMPLEMENTATION.md) · [기준](PLAN.md)\n'
    implementation = '# P1-R 현재 구현과 검증 범위\n\n' + process + '\n\n원문에 선언된 정식명·약칭과 각 문장의 실제 업무 소유자를 함께 보존한다. 관찰 상태, 수행 범위, 질문 조건 충족은 별도 판단이다. 지원하지 않는 요구나 연결을 확정 근거로 바꾸지 않고 공개 답과 참고 후보를 구분한다. 기존 날짜·서명·가격 등 전용 판정 및 소유자·버전·할당량 계약은 유지한다. 외부 모델 호출이나 실제 사용자 문서는 사용하지 않았다.\n\n' + limits + '\n\n[실제 평가와 근거](README.md) · [수정 전 실패와 검사](DEVELOPMENT.md) · [공통 규약](EVIDENCE-CONTRACT.md)\n'
    main_path = ROOT.parents[1] / 'ai-review-system-design.md'
    old = (ROOT / 'reports/main-before.md').read_bytes()
    assert main_path.read_bytes() == old, 'Main document changed after its preserved snapshot'
    marker, first = '## 변경 이력'.encode(), '## 1.'.encode()
    assert old.count(marker) == 1 and '## 50.'.encode() not in old
    nl = '\r\n' if b'\r\n' in old else '\n'
    prefix = 'ai-review-runs/2026-11-19-02/'
    section_text = f'## 50. P1-R 첫 검색 작업의 로컬 검증 결과 ({date})\n\n{result}\n{process}\n\n{limits}\n\n[실행 기록]({prefix}README.md) · [실제 감사]({prefix}{rel(audit_path)}) · [독립 의미 판정]({prefix}{rel(semantic_path)}) · [개발 기록]({prefix}DEVELOPMENT.md)\n\n'
    section = section_text.replace('\n', nl).encode()
    entry = (nl + f'- {date}: 19-02 독립 새 평가 공개 적중{public["hit1_correct"]}/60·{public["hit3_correct"]}/60, 부적합 지원{sr["unsupported_evidence_count"]}건, 실제 감사 통과{len(audit["gates"])-len(failed_gates)}/{len(audit["gates"])}과 이전{preserved:,}파일 보존을50절에 기록했다. 첫 작업 {status}, 네 작업{count}/4 완료다.' + nl).encode()
    updated = old.replace(marker, section + marker, 1) + entry
    top = f'> **전체 진행상황: 남은 네 작업 {count}/4 완료 · ① 검색 오류 보완 {status} · ② 검토 체계 범용성 검증, ③ 실제 사용자 효용 확인, ④ 운영 준비 미착수.** 로컬 새 평가 공개 첫/상위3개 적중{public["hit1_correct"]}/60·{public["hit3_correct"]}/60, 부적합 지원{sr["unsupported_evidence_count"]}건. 검색/검증{search["passed"]}/{search["executed"]}·서비스61/61과 실제 감사·이전{preserved:,}파일 보존 결과는 [50절 실행 보고서]({prefix}README.md)에 있다. 전체 프로젝트의 가중 백분율이나 실사용·운영 완료를 뜻하지 않는다.'
    updated, n = re.subn(rb'^> \*\*' + '전체 진행상황:'.encode() + rb'[^\r\n]*', top.encode(), updated, count=1, flags=re.M)
    assert n == 1
    assert updated[updated.index(first):updated.index('## 50.'.encode())] == old[old.index(first):old.index(marker)]
    assert updated[updated.index(marker):-len(entry)] == old[old.index(marker):]
    backup = ROOT / 'reports/markdown-before-outcome'
    backup.mkdir(exist_ok=False)
    for name, content in (('README.md', readme), ('IMPLEMENTATION.md', implementation)):
        target = ROOT / name
        if target.exists(): (backup / name).write_bytes(target.read_bytes())
        target.write_text(content, encoding='utf8')
    (backup / 'DEVELOPMENT.md').write_bytes((ROOT / 'DEVELOPMENT.md').read_bytes())
    with (ROOT / 'DEVELOPMENT.md').open('a', encoding='utf8') as stream:
        stream.write('\n## 실제 단발 평가와 최종 기록\n\n' + result + '\n' + process + '\n\n' + links + '\n')
    main_path.write_bytes(updated)
    for name, data in (('outcome-section-50.md', section), ('outcome-changelog-entry-50.md', entry)):
        with (ROOT / 'reports' / name).open('xb') as stream: stream.write(data)
    write(ROOT / 'reports/outcome-finalization-01.json', {
        'recorded': True, 'acceptance_passed': passed, 'completed_workstreams': count,
        'audit_sha256': sha(audit_path), 'semantic_sha256': sha(semantic_path),
        'main_before_sha256': hashlib.sha256(old).hexdigest(), 'main_after_sha256': sha(main_path),
        'readme_sha256': sha(ROOT/'README.md'), 'implementation_sha256': sha(ROOT/'IMPLEMENTATION.md'),
        'development_sha256': sha(ROOT/'DEVELOPMENT.md'), 'preserved_files': preserved,
        'failed_gates': failed_gates, 'development_misses': dev_misses, 'fresh_misses': fresh_misses,
        'scope': 'Documentation from saved one-shot evidence, not a new acceptance attempt.'})
    print({'recorded': True, 'acceptance_passed': passed, 'completed_workstreams': count})


if __name__ == '__main__':
    main()
