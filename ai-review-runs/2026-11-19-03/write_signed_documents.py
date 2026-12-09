"""Write the new report only from preserved execution and review artifacts."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf8'))


def link(label, name):
    assert (ROOT / name).is_file(), name
    return f'[{label}]({(ROOT / name).as_posix()})'


def save(name, text):
    with (ROOT / name).open('x', encoding='utf8') as stream:
        stream.write(text.rstrip() + '\n')


def main():
    summary = read('reports/holdout-01/summary.json')
    audit = read('reports/post-run-audit-01.json')
    seal = read('code-manifest.json')
    review = read('reports/code-final-review.json')
    tests = read(seal['new_tests_run'] + '/result.json')
    service = read(seal['regression_run'] + '/result.json')
    assert summary['status'] == 'completed'
    assert tests['executed'] == tests['passed'] and service['executed'] == service['passed'] == 61
    assert audit['passed'] == (not audit['failures'])
    assert review['passed'] and not review['known_blockers']
    notes = (ROOT / 'reports/final-findings.md').read_text(encoding='utf8')
    independent = link('독립 의미 검토', 'reports/post-evaluation-semantic-review.md')
    tasks = read('holdout/authoring/queries-reviewed.json')['rows']
    gold_pairs = sum(len(t['accepted_document_ids']) for t in tasks)
    prior_count = len(read('reports/prior-artifact-ledger.json'))
    counts = {label: len(read(name)['files']) for label, name in (
        ('code', 'code-manifest.json'), ('inputs', 'holdout-manifest.json'),
        ('raw', 'reports/raw-output-manifest.json'))}
    recall = audit.get('holdout', {}).get('state_reference_recall')
    recall_text = (f"원래 업무 단위 참조 {recall['reference_claims']}쌍 중 회수 "
                   f"**{recall['recalled_claims']}/{recall['reference_claims']}**, "
                   f"참조 상태까지 일치 **{recall['state_verified_claims']}/{recall['reference_claims']}**다. "
                   '이는 질문-문서-근거 쌍 지표다. 질문의 핵심 근거와 보조·다른 작업의 근거를 '
                   '사후 의미 검토에서 구분하며 원래 분모나 정답을 변경하지 않는다.') if recall else '참조 회수 집계는 원감사의 확인 가능 범위를 따른다.'
    rows = []
    for arm, label in [('body', '본문'), ('metadata', '기존 메타데이터'), ('improved', '개선 검색')]:
        v, total = summary['arms'][arm], summary['answerable_total']
        rows.append(f"| {label} | {v['hit1_correct']}/{total} ({100*v['hit1_correct']/total:.2f}%) | {v['hit3_correct']}/{total} | {v['mrr']:.6f} | {v['false_positive']}/{summary['unanswerable_total']} |")
    table = '\n'.join(['| 검색 방식 | 첫 결과 정답 | 상위 3개 정답 | 평균 역순위 | 무정답에 결과 반환 |',
                       '| --- | ---: | ---: | ---: | ---: |', *rows])
    pair = summary['pairs']['metadata_to_improved']
    progress = ('> **전체 진행상황: 남은 네 작업 0/4 완료 · ① 검색 오류 보완 진행 중 · '
                '② 검토 체계 범용성 검증, ③ 실제 사용자 효용 확인, ④ 운영 준비 미착수.** '
                '전체 백분율은 완료 기준·가중치가 없어 산정하지 않는다. 이번 요청은 100/100이며 '
                '첫 작업 전체의 완료를 뜻하지 않는다.')
    audit_label = '통과' if audit['passed'] else '실패'
    body = f"""AV013의 서명된 전량 설치 기록을 실제 완료 주장으로 읽고, AV049의 결재 주체와 업무 대상을 분리해 누락 근거를 연결했다. 이전 평가를 개발용으로 전환하고 독립 작성한 새 가상 자료에서 세 검색을 각각 한 번 실행했다. 새 평가 이후 구현·입력·정답을 수정하거나 검색을 다시 실행하지 않았다.

### 지정 오류와 개발 전후

| 대상 | 수정 전 | 최종 개발 결과 |
| --- | --- | --- |
| AV013/AU005/EZ007 | 8개 전체 설치와 확인 서명 기록을 찾고도 `uncertain/unknown` | 같은 원문에서 `done/supported`, 8/8 전량과 서명 기록 연결 |
| AV013/AU003/EZ004 | 3/8 부분 설치 `done`, 전체 요건 `unknown` | 부분 사실과 보류 유지 |
| AV049/AU032/EZ046 | 결재 주체 수식어가 대상에 섞여 명시적 결재 인용 제외 | `approved` 관찰 회수; 문의의 적합도는 `unknown` 유지 |
| 서명 없는 실제 완료 / 다른 작업 불허 | 실제 사실과 추가 서명·작업 조건의 구분 필요 | 실제 완료는 유지하되 서명 요건 보류; 다른 작업의 불허를 질문에 전이하지 않음 |

서명이 기록된 문서의 주장을 읽은 것이며 현장 수행이나 서명의 진위를 검증한 것은 아니다. AV049의 승인 문의를 긍정 상태 필터로 바꾸지 않는다. 별도의 명시적 결재 자료 필터 대조에서는 같은 인용이 조건을 지지한다.

공개 질문 해석 72개와 본문·기존 메타데이터 원응답 144개가 이전과 같았다. 개발 첫 정답/상위 3개 정답은 본문 42/60·53/60, 기존 45/60·56/60, 개선 53/60·57/60으로 유지했다. 상태 인용은 3→4개, 원문 상태 일치는 2/3→4/4, 상태 조건 질문의 정답 문서 `supported`는 1/12→2/12다. 순위와 근거 해석의 성과를 따로 본다. {link('개발 대조', 'DEVELOPMENT.md')} · {link('구현 범위', 'IMPLEMENTATION.md')}

### 새 평가 자료와 실행 조건

전부 가상인 AW001–AW036 문서 36개, AX001–AX072 질문 72개, 업무 6묶음, 소유자 3명을 사용했다. 소유자당 후보 12개와 질문 24개다. 정답 있음 {summary['answerable_total']}개와 무정답 {summary['unanswerable_total']}개를 분리했으며 허용 정답 문서 쌍은 {gold_pairs}개다.

원문·메타데이터·질문 작성자와 정답 검토자를 분리했다. 검토자는 원문 및 `task_id/actor/query`만으로 72질문×12후보=864쌍을 먼저 판단해 저장한 뒤 작성자 주석을 열었다. 원래 정답·독립 첫 판단·최종 정답의 허용 쌍 70개가 일치했고 질문·정답·주석 변경은 0개다. 최초 판단·원본·검토본을 각각 보존했다. 대조 기록은 {link('정답 조정 원본', 'holdout/authoring/qa-adjudication.json')}에 있다. 코드 고정 전 총괄·구현자는 새 의미 내용을 열람하지 않았다. 이는 기록된 작업 경계이며 운영체제 접근 차단을 의미하지 않는다.

코드 고정 → PDF 36개 생성과 원문 추출 일치 확인 → 입력 고정 → 세 검색 각1회 → 원출력 고정 순서다. 동일 문서·소유자·질문·시계·할당량을 사용하고 여섯 실행 순서를 각각 12번 교차했다. 방식당 72회, 총 216회 검색이다. 메타데이터는 원문만 본 작성자의 고정 응답이며 실행 중 외부 AI 호출은 없다.

### 새 평가 결과

{table}

첫 결과와 상위 3개는 허용 정답이 해당 순위에 있는지를 센다. 평균 역순위는 첫 허용 정답 순위의 역수를 평균한 값이며 미회수는 0이다. 무정답 분모는 따로 둔다.

기존 메타데이터 대비 개선 검색은 첫 정답 증가 {pair['gained']}개·감소 {pair['lost']}개, 순증 {pair['gained']-pair['lost']}개, {pair['delta_percentage_points']:+.2f}%p다. 동점과 실제 상태 이해 여부는 별도 검토한다. 이 수치는 동일한 새 자료에서 세 방식을 비교한 것이며 다른 자료를 쓴 이전 회차와의 직접적인 개선률이 아니다. {link('72질문 결과', 'reports/holdout-query-results.md')} · {link('원집계', 'reports/holdout-01/summary.json')}

### 실제 근거와 남은 보완점

{recall_text}

독립 의미 검토에서는34쌍을 질문 핵심27개, 범위·조건 등의 보조5개, 다른 작업2개로 구분했다. 분류 미확정은0개다. 추출 단계별26개 미관찰·6개 연결 제외·2개 업무 연결과는 다른 분류이며, 어떤 집계도 원래 정답표와 엄격 분모를 대신하지 않는다.

{notes}

{independent}는 실제 사용 인용의 대상·작업·상태·범위·조건과 순위 변화·동점·무정답을 저장 결과만으로 검토한다. 원응답과 정답표를 고치지 않았다.

### 실제 검증과 보존

운영 수정 전 기준 시험 907/907을 이전 ID 순서로 통과했다. 최종 후보 {review['selected_candidate']:02}의 전체 검색 시험 **{tests['passed']}/{tests['executed']}**, 서비스 시험 **{service['passed']}/{service['executed']}**가 통과했다. 실제 로그를 바이트 그대로 복사해 시험 선택 기록과 코드 해시에 연결했으며 이를 새 실행으로 세지 않는다.

최종 독립 명세 대조는73개 중71개가 기대와 일치했고, 기존의 임의 승인 표제 누락2개는 차단 사유와 구분해 남겼다. 최종 독립 품질 대조15개는 모두 일치했다. 알려진 한계를 없었던 것으로 바꾸지 않았으며 새 자료의 의미 검토와도 구분한다.

첫 집중 시험의 목록 해체 오류와 첫 구현의 줄바꿈·도면 경계 실패를 보존했다. 후보 01은 926/926을 통과했지만 첫 줄의 미확인 전언·가정이 제목으로 빠지는 오류로 독립 명세 검토에서 탈락했다. 후보 02도 929/929를 통과했으나 콜론·다른 미검증 표현에서 같은 오류가 남았다. 각 후보의 코드와 보조 자료 93개, 최초 대조와 원출력을 보존했다. 후보 03은 단어 목록을 늘리는 대신 서명 기록 앞의 첫 줄을 제외할 때 한정된 표제 구조 전체와 일치해야 하도록 했다. 인식하지 못한 실제 표제에서 보수적 누락이 생길 수 있다. 개발 후보의 재검사와 새 자료의 단 한 번 평가는 구분한다. {link('최초 명세 실패', 'reports/spec-review-01/review.json')} · {link('두 번째 명세 실패', 'reports/spec-review-02/review.json')} · {link('최종 검토 연결', 'reports/code-final-review.json')}

후보 03은 명세 검토를 통과했지만 별도 품질 검토에서 서명을 요구하지 않는 설치 질문에 이동·정비 기록을 연결하는 두 오류를 발견했다. 이전06에서는 두 입력이 보류됐으므로 새 회수 경로에서 생긴 오류다. 세 번째 후보도 93개 파일과 최초 원출력을 보존하고, 명시된 질문 작업과 기록 작업의 대조가 서명 요구 여부에 좌우되지 않도록 보완했다. {link('세 번째 후보 품질 실패', 'reports/quality-review-03/review.json')}

후보 04는 일반 완료 필터의 오류를 고쳤지만, 기존에 인식하던 완료 여부 문의에서는 다른 작업의 `done` 관찰이 남아 품질 검토에서 탈락했다. 문의의 조건값이 `unknown`이어도 근거 연결이 맞다는 뜻은 아니다. 네 번째 후보도 93개 파일과 최초 대조를 보존했다. 새 기록의 명시 작업 연결을 문의·필터 및 서명 요구와 독립적으로 처리하고, 조건 적합도는 기존 정의대로 따로 계산하도록 보완했다. {link('네 번째 후보 품질 실패', 'reports/quality-review-04/review.json')}

저장 결과는 **감사 {audit_label}**, **{audit['checks']:,}개 검사**, 실패 {len(audit['failures'])}건이다. 이전 실행 파일 {prior_count:,}개와 보호 코드 {counts['code']}개, 입력 {counts['inputs']}개, 개발 후보들을 포함한 원출력 {counts['raw']:,}개를 확인했다. 기존 시험 44개 파일의 의미 기대값과 점수식·완료 범위·공식 검증기 정의를 유지했다. 주 문서 1–45절과 이전 변경 이력은 그대로 보존하고 46절을 추가했다. {link('감사 원보고서', 'reports/post-run-audit-01.json')} · {link('감사 연결', 'reports/audit-final-reference.json')}

**시험·감사 통과는 실행·재계산·참조·보존 규약의 통과이며, 모든 자연어 판단의 정확성이나 실제 사용자 효용·운영 준비 완료를 뜻하지 않는다.** 남은 네 작업의 첫 번째는 계속 진행 중이다.

문서 작성 뒤 수행하는 [수치 검사]({(ROOT / 'reports/report-numbers-check-01.json').as_posix()})와 [전달·링크·역사 보존 검사]({(ROOT / 'reports/delivery-verification-01.json').as_posix()})는 원감사의 재실행과 구분한다.
"""
    save('README.md', '# AV013 서명된 전량 기록·AV049 결재 근거 보완과 새 가상 비교\n\n' + progress + '\n\n' + body)
    save('reports/main-section46.md', '## 46. 서명된 전량 설치 기록·결재 주체와 대상 분리, 새 가상 자료 1회 비교\n\n' + progress + '\n\n' + body)
    save('POST-RUN-AUDIT.md', f"""# 저장 결과 감사와 의미 검토

원감사 {audit_label}, {audit['checks']:,}개 검사, 실패 {len(audit['failures'])}건. 실제 저장 결과 감사는 한 번 실행했다. {link('원보고서', 'reports/post-run-audit-01.json')}와 {link('최종 참조', 'reports/audit-final-reference.json')}를 보존했다.

선행 파일 {prior_count:,}개, 보호 코드 {counts['code']}개, 입력 {counts['inputs']}개, 원출력 {counts['raw']:,}개의 목록·크기·해시를 대조했다. 기준907/907, 최종{tests['passed']}/{tests['executed']}, 서비스61/61이다. {recall_text}

감사는 저장 응답으로 수치를 재계산하고 서비스·검색을 재실행하지 않는다. 실제 문장 의미에 대한 판단은 {independent}에서 분리했다. 문서 작성 뒤 수치·링크·과거 문서 보존을 확인하는 최종 검사는 이 원감사의 재실행이 아니다. 최초 실패도 별도 원본으로 남긴다.
""")
    print({'written': ['README.md', 'reports/main-section46.md', 'POST-RUN-AUDIT.md'], 'search_calls': 0})


if __name__ == '__main__':
    main()
