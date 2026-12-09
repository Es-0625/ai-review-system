"""Write narrative reports from the single sealed evaluation and saved audit."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_new(path, text):
    with (ROOT / path).open('x', encoding='utf8', newline='\n') as stream:
        stream.write(text.rstrip() + '\n')


def main():
    s = read('reports/holdout-01/summary.json')
    audit = read('reports/post-run-audit-01.json')
    seal = read('code-manifest.json')
    selection = read(seal['new_tests_run'] + '/selection.json')
    tests = read(selection['source_run'] + '/result.json')
    service = read(seal['regression_run'] + '/result.json')
    assert s['status'] == 'completed' and audit['passed'] and not audit['failures']
    assert tests['success'] and tests['passed'] == tests['executed'] == 828
    assert service['executed'] == service['passed'] == 61
    assert (ROOT / 'reports/post-evaluation-semantic-review.md').is_file()
    references = read('reports/saved-result-diagnostics.json')['datasets']['holdout']['references']
    actions = Counter(item['reference']['action'] for item in references)
    assert actions == {'approval': 27, 'completion': 29}
    recall = audit['holdout']['state_reference_recall']
    assert (recall['reference_tasks'], recall['reference_claims'], recall['recalled_claims']) == (30, 56, 2)
    assert len(read('holdout/authoring/gold-review.json')['candidate_judgments']) == 864
    sem, ev = s['semantic_diagnostics'], s['evidence_diagnostics']
    assert sem['form_correct'] == 20 and sem['form_total'] == 42
    assert ev['used_evidence_counts']['correct_target'] == 12
    prior_files = len(read('reports/prior-artifact-ledger.json'))
    code_files = len(seal['files'])
    input_files = len(read('holdout-manifest.json')['files'])
    raw_files = len(read('reports/raw-output-manifest.json')['files'])
    rows = []
    for key, label in [('body', '본문'), ('metadata', '기존 메타데이터'), ('improved', '개선 검색')]:
        arm = s['arms'][key]
        rows.append(f"| {label} | {arm['hit1_correct']}/60 ({100 * arm['hit1_correct'] / 60:.2f}%) | {arm['hit3_correct']}/60 | {arm['mrr']:.6f} | {arm['false_positive']}/12 |")
    table = '\n'.join(rows)
    requests = [json.loads(line) for line in (ROOT / 'reports/holdout-01/requests.jsonl').read_text(encoding='utf8').splitlines()]
    operations = Counter(item['request']['op'] for item in requests)
    assert operations == {'search': 216, 'ingest': 108, 'process': 108}

    body = f'''허가·결재·취소 질문의 상태 속성, 문의와 필터, 실제 업무를 구분하도록 보완했다. 개발 승인 질문의 속성·문의/필터·요구 상태 일치는 **3/25→25/25**가 됐다. 새 가상 자료에서는 개선 검색의 첫 결과 정답이 **47/60**, 기존 메타데이터 검색은 **33/60**이었다. 질문 해석과 근거 회수에는 여전히 큰 공백이 있다. 평가 결과를 본 뒤 코드·정답·원출력을 수정하거나 검색을 다시 실행하지 않았다.

## 구현·검토와 실패 보존

질문 전용 문법에서 허가·허락·허용·결재, 허가 취소·철회, 수령 경험의 유무, 이유·여부·종결 문의를 구분했다. 취소 사건에 붙은 가정·추정·부정과 문서 안의 별도 상세를 분리했다. 후행 구절은 명시 업무 핵심어와 구체적인 어휘를 함께 확인하며, 불명확하면 업무와 확정 조건을 비운다. 지원하지 않는 후행 고유명·복잡한 문법을 놓칠 수 있다. 본문 상태 해석, 완료 범위 정책, 검색 점수식과 공식 의미 검사 기준은 유지했다.

개발 단계에서 다섯 후보를 검증했다. 첫 세 후보는 취소의 부정·추정·업무 연결 문제로 명세 검토에서 실패했다. 네 번째 후보는 명세 검토를 통과했으나 별도 품질 검토에서 ‘허가를 받은 적이 없는’과 ‘허가를 받은 건가요?’를 긍정 필터로 읽는 문제가 확인됐다. 최종 다섯 번째 후보는 이 반례를 고쳤고 독립 명세·품질 재검토를 통과했다. 이전 후보의 소스 사본, RED 시험, 실제 실행과 실패 판정을 모두 보존했다.

최종 전체 검색 시험 **828/828**은 원래 793개와 새 질문·진단 30개 및 검사기 포장 5개다. 서비스 시험은 **61/61**이다. 기존 37개 시험 파일의 의미 기대값은 유지했고 허용된 경로·건수 이관만 확인했다. 실제 실행의 전후 코드 해시와 선택한 시험 기록도 대조했다. 선택 폴더는 실제 시험 기록을 그대로 복사한 것이며 추가 실행 횟수는 0이다.

[구현과 지원 경계](IMPLEMENTATION.md) · [개발·실패 기록](DEVELOPMENT.md) · [최종 전체 시험](reports/full-tests-05/result.json) · [서비스 시험](reports/regression-05/result.json) · [최종 명세 검토](reports/spec-review-05/review.json) · [최종 품질 검토](reports/quality-review-02/review.json) · [보존한 품질 검토 실패](reports/quality-review-01/review.json)

## 이전 평가의 개발 전환

직전 `2026-11-18-01/holdout`의 모든 문서·질문·정답·주석을 내용 변경 없이 개발용으로 전환했다. 이전 개발 자료와 더 오래된 회귀 자료도 유지했다.

승인 질문 25개에서 형식 일치는 3→25개, 공식 업무 초점 일치는 10→12개, 오인은 2→0개, 미해결은 13개다. 초점 문구를 포함하는 문자열 진단 25/25를 실제 업무 연결 25/25로 해석하지 않는다. 승인 정답 참조 47쌍 중 업무 기준 사용은 **1→6쌍**, 연결 제외는 4→6쌍, 관찰·제외 모두 없음은 42→35쌍이다. 모든 상태 질문에서는 사용 관찰이 18→27개가 되었으며, 기존 본문 해석 한계가 추가로 드러나 상태 불일치도 4→6개가 됐다.

같은 개발 자료의 개선 검색 첫 결과 정답 **47/60**과 상위 3개 정답 **56/60**은 이전 실행 및 다섯 후보에서 동일했다. 본문과 기존 메타데이터 원응답도 이전 실행과 정확히 같다. 이번 수정의 직접 효과는 개발 질문 해석과 일부 근거 회수에서 확인했고, 개발 순위의 추가 향상은 없었다. [최종 전후 진단](reports/permission-diagnosis/development-comparison-05.json) · [개발 전수 순위](reports/dev-query-results.md) · [개발 근거·범위](reports/dev-scope-results.md)

## 새 가상 자료와 같은 조건의 비교

문서 **36개**, 소유자 3명, 업무 묶음 6개, 원문 근거 60개와 질문 **72개**를 새로 작성했다. 정답 있는 질문 60개와 없는 질문 12개를 구별했다. 원문 작성자, 원문만 보는 메타데이터 작성자, 질문 작성자, 블라인드 정답 검토자를 분리했다. 구현자와 root는 코드 고정 전에 새 내용을 읽지 않았다.

검토자는 `task_id/actor/query`만 보고 **72질문·864후보 판정**을 먼저 고정했다. 채택한 질문/문서 쌍은 75개다. 작성자와 정답 집합 차이는 0/72였으며, 최초 판단의 초점·배경 인용 경계 차이와 최종 채택 이유를 기록했다. 작성 원본에서 최종본으로 바꾼 것은 AN045의 질문 형식과 요구 상태로, 두 파일의 **4필드**다. 완료 여부 문의와 완료 확인 자료를 찾는 조건을 구분한 판단이며, 질문 문구·정답·무정답 여부와 원문 근거는 바꾸지 않았다. [QA 기록](holdout/authoring/QA-NOTES.md)

질문 작성 사전 검사의 첫 시도는 출력 경로 문제로, QA 출처 검사의 첫 시도는 중복 개수 필드 누락으로 실패했다. 두 실패를 보존했다. 최초 판단 원본은 바꾸지 않고 검사기의 임시 입력에서만 생략된 개수를 실제 행 수로 채웠다. 잘못 적힌 개수·누락·중복·후보 불일치를 거부하는 합성 5개를 통과했다. 최종 QA 출처 검사 **5,276개**가 통과했다. 이는 형식·출처·판정 연결의 검사이며 원문 의미의 보증이 아니다.

동일 원문·메타데이터·소유자별 후보 12개·최대 결과 20개·고정 시계·할당량을 사용했다. 원질문을 그대로 입력하고 여섯 실행 순서를 순환했다. PDF 36개의 추출 텍스트와 토큰이 원문과 일치하는지도 확인했다. 방식별 검색 72회, 합계 **216회**이며 각 질문/방식을 한 번 실행했다. 적재 108회와 처리 108회를 합친 전체 요청은 **432회**다. 시제품의 실시간 AI·외부 네트워크 호출은 0이며, 자료 작성·검토에는 실제 AI 에이전트를 사용했다.

| 검색 방식 | 첫 결과 정답 | 상위 3개 정답 | 평균 역순위 | 정답 없음에 결과 반환 |
| --- | ---: | ---: | ---: | ---: |
{table}

평균 역순위는 첫 허용 정답이 높게 나올수록 1에 가까워지는 값이다. 실행 오류는 세 방식 모두 0이다. 기존 메타데이터 대비 첫 결과 개선 **14개**, 악화 **0개**, 유지 **46개**로 순증 **14/60, 23.33%p**다. 개선 14개 중 단독 최고 점수는 12개이고 AN022·AN062는 공동 최고 점수다. 개선 검색의 전체 최고 점수 동률은 60질문 중 12개다. 첫 결과 적중이 악화된 질문은 없지만 AN029는 3→6위, AN034는 4→5위, AN072는 7→8위로 정답 순위가 낮아졌다.

이 비교는 **누적 개선 검색**의 순위 효용을 보여 준다. 새 자료에서 이번 허가 문법 변경만을 분리한 효과는 측정하지 않았다. 서로 다른 회차의 합성 자료 점수를 비교해 장기 성능 향상으로 해석하지 않는다. [새 전수 순위·후보 설명](reports/holdout-query-results.md) · [집계 원본](reports/holdout-01/summary.json) · [원응답](reports/holdout-01/responses.jsonl)

## 질문 해석·실제 근거와 조건

새 자료의 상태 질문은 **42개**, 질문 성격·요구 상태 일치는 **20/42**다. 승인 필터 8/12·승인 문의 5/9, 완료 필터 7/12·완료 문의 0/9이다. 개발 승인 질문 25/25의 성과가 새 승인 질문 전체로 이어진 것은 아니며, 새 승인 질문은 **13/21**이다. 공식 업무 초점은 일치 8·오인 1·미해결 33개다. AN007은 배경 업무인 배수홈 세척을 실제 요청인 완료판 교체와 혼동했고, 순위가 1위여도 그 해석 오류는 남았다.

| 실제 사용한 12관찰의 검사 | 결과 |
| --- | --- |
| 업무 연결 | 같은 업무 12 · 다른 업무 0 |
| 원문 상태 | 일치 8 · 불일치 0 · 검증 불가 4 |
| 완료 범위 | 일치 2 · 불일치 4 · 해당 없음 6 |
| 질문 조건 | 일치 6 · 불일치 2 · 검증 불가 3 · 설명 불일치 1 |

다른 업무 인용과 검증된 상태 오류가 0이라는 수치만으로 정확성을 확정하지 않는다. 정답 상태 근거가 있는 **30질문 중 2질문**에서만 같은 업무 근거를 사용했고, 전부 회수한 질문은 1개, 전혀 사용하지 못한 질문은 28개다. 정답 참조 **56개 질문/참조 쌍** 중 사용 2·연결 제외 7·관찰과 제외 모두 없음 47쌍이다. 승인 참조는 27쌍, 완료 참조는 29쌍이다.

완료의 명시 범위 일치까지 요구하는 엄격한 회수는 **{recall['recalled_claims']}/{recall['reference_claims']}**, 누락은 **{recall['missing_claims']}/{recall['reference_claims']}**다. 상태 검증 성공 **{recall['state_verified_claims']}/{recall['reference_claims']}**, 조건 검증 성공 **{recall['fit_verified_claims']}/{recall['reference_claims']}**다. 완료 범위 검증 성공은 **0/29**이며, 그중 명시 범위가 있는 27쌍으로 좁혀도 0/27이다. 승인 27쌍은 완료 범위 정확도의 분모에 넣지 않는다. 12관찰·30질문·56참조 쌍의 단위와 미회수·검증 불가를 구분한다.

누락 위치를 저장 자료로 나누면 관찰·제외가 모두 없는 47쌍 중 **31쌍은 질문의 상태 종류가 없고**(승인 10·완료 21), **16쌍은 종류가 있는데도 관찰이 없다**(승인 13·완료 3). 승인 13쌍 중 12쌍은 문의/필터와 요구 상태까지 맞았다. 이 중 AN006은 같은 승인 관련 자료에서 ‘조건부로 승인됐다’를 회수했지만 ‘교체를 결재했다’는 놓쳤다. AN052의 ‘야간 관리자가 허가했다’도 관찰·제외에 없었다. 앞단에서 종류를 놓친 31쌍을 모두 본문 문법 문제로 단정하지 않는다.

AN045/AM029의 한 절은 남쪽 3/8 완료와 전체 미완료를 함께 말한다. 질문은 북쪽 3/8의 별도 완료 확인을 요구한다. 같은 절의 두 관찰은 모두 조건 상태를 `unknown`으로 냈지만 사유 선언이 달라 검사에서 설명 불일치 1건으로 남았다. 이를 북쪽 완료를 사실로 지지한 오류라고 해석하지 않는다. AN030·AN046의 조건 불일치 2건도 승인/미승인 수준의 검사 결과다. 원문의 불허와 질문의 취소, 서로 다른 사건·날짜가 구별되므로 전체 질문을 시스템이 잘못 단정했다고 바로 결론 내릴 수 없다. [독립 사후 의미 검토](reports/post-evaluation-semantic-review.md) · [근거·범위 전수 기록](reports/holdout-scope-results.md)

## 실제 감사와 원본 보존

감사 준비는 최신 코드로 합성 **61/61**을 통과했고 이전 준비 기록도 보존했다. 새 평가 뒤 실제 저장 결과 감사는 **1회, {audit['checks']:,}검사, 실패 0**이다. 검색·서비스·점수 재호출은 0이고, 감사 전후 저장 파일 2,963개의 바이트와 경로가 같았다. 감사 통과는 수치·형식·출처·보존의 확인이다. 위 의미 성능 공백을 해결했다는 판정은 아니다.

감사 결과를 문서에 연결하는 별도 보조 도구는 첫 준비 파일을 고정 참조해 한 번 실패했다. 완료된 감사가 명시한 두 번째 준비 파일과 해시를 연결하도록 보조 도구만 수정하고 실패를 보존했다. 실제 감사 결과·코드·입력·원응답은 변경하거나 재실행하지 않았다. [실제 감사](reports/post-run-audit-01.json) · [감사 설명](POST-RUN-AUDIT.md) · [연결 보조 도구 실패](reports/audit-reference-finalization-01-failure.json) · [최종 연결](reports/audit-final-reference.json)

이전 실행 파일 **{prior_files:,}개**와 주 문서 원본을 보존했다. 최종 보호 코드·규약 **{code_files}개**, 새 입력 **{input_files}개**, 개발·평가·서비스 원출력 **{raw_files:,}개**는 각 해시로 고정했다. 전체 시험에 쓰는 보조 진단 두 파일은 검색 스냅샷 밖이므로 [별도 보존 묶음](reports/test-support-source-manifest-05.json)과 함께 사용한다. 주 문서 1–40절과 기존 변경 이력을 보존하고 41절을 추가했다. [보존·링크 검사](reports/delivery-verification-01.json) · [보고 수치 검사](reports/report-numbers-check-01.json)

## 남은 작업과 다음 첫 단계

1. 질문에서 상태 종류를 못 잡은 31쌍과, 종류를 잡았는데 본문 관찰이 없는 16쌍을 별도 개발 묶음으로 전환한다. 다음 첫 실험은 **질문 해석이 맞은 승인 참조 12쌍에서 본문의 허가·결재 사실 회수를 보완**하는 것이다. 긍정·부정·취소·예정·가정·전언 및 다른 업무 반례를 함께 두고, 실제 확정 상태와 질문 조건 충족을 계속 나눈다. 질문 앞단 31쌍의 해석 공백도 별도 후속으로 유지한다.
2. 한 절 안의 부분 완료·전체 미완료를 서로 다른 주장으로 연결하고, AN045 같은 조건 설명의 사유 불일치와 요청 범위 추출을 확인한다. 단지 모든 사유를 같은 문자열로 바꾸어 통과시키지 않는다. 배경 업무 오인, 완료 문의 0/9와 불허·취소 사건/날짜 구별도 남아 있다.
3. 정답 없는 질문 **12/12**에서 세 방식 모두 결과를 반환했다. 충분한 근거가 없을 때 보류하는 정책과 실제 사용자 자료·질문에 대한 검증은 미완료다. 한 묶음의 AI 생성 가상 자료 1회 결과이며 일반 한국어 이해나 운영 준비 완료로 해석하지 않는다.

위 후속 구현과 새 재평가는 이번 작업에서 실행하지 않았다. 원본을 보존하고 새 개발·평가를 분리하는 순서는 계속 유지한다.
'''
    write_new('README.md', '# 허가·결재·취소 질문 보완과 새 평가\n\n'
              '> **전체 진행상황: 100/100 — 이번 요청의 보완·비교·기록 완료.** 전체 프로젝트는 검색 품질 검증 단계이며 실제 사용자 검증과 운영 준비는 남아 있다.\n\n' + body)

    def absolute_link(match):
        target = match.group(1)
        if target.startswith(('https:', 'http:', '#', 'C:')):
            return match.group(0)
        return '](' + (ROOT / target).as_posix() + ')'

    main_body = re.sub(r'(?m)^## ', '### ', body)
    main_body = re.sub(r'\]\(([^)]+)\)', absolute_link, main_body)
    write_new('reports/main-section41.md', '## 41. 허가·결재·취소 질문 보완과 독립 새 평가 — 2026-11-18\n\n' + main_body)

    audit_doc = f'''# 실제 저장 결과 감사

실제 감사는 **1회** 실행해 **{audit['checks']:,}개 검사, 실패 0**을 기록했다. 새 평가 검색을 다시 호출하지 않았다. 검색·서비스·점수 호출은 각각 0이다.

준비 1차는 이전 코드로 합성 61개를 통과했다. 코드 고정 전에 최초 QA 판단의 중복 개수 키 누락을 지원하는 메모리상 어댑터를 추가했고, 정상·오건수·누락·중복·채택 불일치 5개를 별도로 시험했다. 준비 2차는 최신 감사 코드로 기존 합성 61개를 통과했다. 실제 감사는 자신이 기록한 [준비 2차](reports/post-run-audit-preparation-02.json)에 연결된다.

원래 준비·실패·첫 판단 파일을 보존했다. 준비와 최종 828/828 검색 시험 및 61/61 서비스 시험은 실제 감사와 별도다.

실제 감사 전후 저장 파일 2,963개가 정확히 같았다. 고정 코드·입력·원출력 원장, PDF 텍스트와 토큰, 요청/응답, 순위 수치, 독립 정답 후보 행렬, 근거·범위·조건 및 시험 출처를 확인했다. 원문 인용의 의미를 모두 이해했다는 보증은 아니다. 엄격 근거 회수 2/56, 상태 검증 성공 2/56과 완료 범위 검증 성공 0/29가 별도로 남는다.

후속 참조 고정 도구의 첫 호출은 하드코딩한 준비 1차 때문에 실패했다. [당시 도구](reports/audit-reference-finalizer-before-01.py)와 [실패 기록](reports/audit-reference-finalization-01-failure.json)을 보존했다. 감사 보고서에 명시된 preparation_path와 preparation_sha256을 대조하도록 고쳤고 [두 번째 연결 호출](reports/audit-reference-finalization-02.txt)이 통과했다. 이는 참조 연결의 재시도이며 실제 감사는 재실행하지 않았다. 최종 평가 코드와 입력·원출력도 바꾸지 않았다.

[실제 감사 JSON](reports/post-run-audit-01.json) · [실제 감사 상세 MD](reports/post-run-audit-01.md) · [최종 감사 참조](reports/audit-final-reference.json) · [합성 포장 시험](reports/qa-count-adapter-02-green.txt) · [검사기 변경 경계](reports/qa-count-adapter-03-adr.md)
'''
    write_new('POST-RUN-AUDIT.md', audit_doc)
    record = {
        'written_at_utc': datetime.now(timezone.utc).isoformat(), 'search_calls': 0, 'service_calls': 0,
        'source_sha256': {p: sha(ROOT / p) for p in ('reports/holdout-01/summary.json', 'reports/post-run-audit-01.json', 'reports/post-evaluation-semantic-review.md')},
        'document_sha256': {p: sha(ROOT / p) for p in ('README.md', 'POST-RUN-AUDIT.md', 'reports/main-section41.md')},
    }
    write_new('reports/report-writing-01.json', json.dumps(record, ensure_ascii=False, indent=2))
    print({'documents_written': 3, 'search_calls': 0, 'service_calls': 0})


if __name__ == '__main__':
    main()
