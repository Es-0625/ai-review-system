"""Write result documents from saved, audited artifacts; never run searches."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent
ARMS=('body','metadata','improved');LABELS=('본문','기존 메타데이터','개선안')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def write_new(p,text):
    with p.open('x',encoding='utf8') as f:f.write(text)
def metric_table(summary):
    n=summary['answerable_total'];rows=[]
    for label,key in [('첫 결과 정답(Hit@1)','hit1_correct'),('상위 3개 정답(Hit@3)','hit3_correct')]:
        rows.append('| '+label+' | '+' | '.join(f"{summary['arms'][a][key]}/{n} ({summary['arms'][a][key]/n*100:.2f}%)" for a in ARMS)+' |')
    rows.append('| 평균 역순위(MRR) | '+' | '.join(f"{summary['arms'][a]['mrr']:.6f}" for a in ARMS)+' |')
    for label,key,den in [('반환 목록 내 정답','gold_retrieved',n),('무정답 오탐','false_positive',summary['unanswerable_total']),('정답 있는 질의의 1위 동점','top_tie_count',n)]:
        rows.append('| '+label+' | '+' | '.join(f"{summary['arms'][a][key]}/{den}" for a in ARMS)+' |')
    return '\n'.join(['| 지표 | 본문 | 기존 메타데이터 | 개선안 |','| --- | ---: | ---: | ---: |',*rows])
def kind_table(summary):
    labels={'status_version':'상태·버전','temporal':'시점','direct_fact':'직접 사실','terse_ambiguous':'모호함','token_variant':'표현 변화'}
    lines=['| 유형 | 분모 | 본문 첫 정답 | 기존 첫 정답 | 개선 첫 정답 |','| --- | ---: | ---: | ---: | ---: |']
    for k,l in labels.items():
        s=summary['by_kind'][k]
        lines.append('| '+' | '.join(map(str,[l,s['answerable_total'],*[s['arms'][a]['hit1_correct'] for a in ARMS]]))+' |')
    return '\n'.join(lines)
def main():
    seal=read(ROOT/'code-manifest.json');dev_path=seal['development_run'];dev=read(ROOT/dev_path/'summary.json');held=read(ROOT/'reports/holdout-01/summary.json')
    audit=read(ROOT/'reports/post-run-audit.json');tests=read(ROOT/seal['new_tests_run']/'result.json');reg=read(ROOT/seal['regression_run']/'result.json')
    assert dev['status']==held['status']=='completed'
    n=held['answerable_total'];before=held['arms']['metadata']['hit1_correct'];after=held['arms']['improved']['hit1_correct'];delta=after-before
    headline=(f'새 합성 평가에서 개선안의 첫 결과 정답이 기존보다 {delta}개 많았다. 이 표본에서의 추가 효용이며 실제 사용자 효용·통계적 우위로 일반화하지 않는다.' if delta>0 else
              '새 평가에서 개선안의 첫 결과 정답이 기존과 같았다. 전체 우위를 확인했다고 해석하지 않는다.' if delta==0 else
              f'새 평가에서 개선안의 첫 결과 정답이 기존보다 {-delta}개 적었다. 전체적인 개선을 확인하지 못했다.')
    pair=held['pairs']['metadata_to_improved'];sem=held['semantic_diagnostics']
    counts={'prior':len(read(ROOT/'reports/prior-artifact-ledger.json')),'code':len(seal['files']),
            'held':len(read(ROOT/'holdout-manifest.json')['files']),'raw':len(read(ROOT/'reports/raw-output-manifest.json')['files'])}
    gold=read(ROOT/'holdout/authoring/gold-review.json')
    diagnosis=read(ROOT/'reports/holdout-failure-analysis.json')
    forms_positive=diagnosis['state_form_answerable'];forms_negative=diagnosis['state_form_unanswerable']
    absent_gold=len(diagnosis['filter_gold_absent_ids']);missing_gold=len(diagnosis['filter_missing_gold_explanation_ids'])
    oldrows={r['task_id']:r for r in [json.loads(l) for l in (ROOT.parent/'2026-11-11-08/reports/holdout-01/paired-results.jsonl').read_text(encoding='utf8').splitlines()]}
    devrows={r['task_id']:r for r in [json.loads(l) for l in (ROOT/dev_path/'paired-results.jsonl').read_text(encoding='utf8').splitlines()]}
    cases=['| 개발 회귀 | 이전 개선안 정답 순위 | 이번 개선안 정답 순위 | 질문 성격·상태 요구 |','| --- | ---: | ---: | --- |']
    for ident in ('H040','H053','H015'):
        r=devrows[ident];e=next(iter(r['improved']['candidate_explanations'].values()))['query_constraints']
        cases.append(f"| {ident} | {oldrows[ident]['improved']['rank']} | {r['improved']['rank']} | {e.get('question_mode')} / {e.get('state_requirement')} |")
    cases='\n'.join(cases)
    forms=['| 의미 라벨 | 일치 / 전체 |','| --- | ---: |']
    for f,d in sem['by_form'].items():forms.append(f"| {f} | {d['correct']}/{d['total']} |")
    forms='\n'.join(forms)
    failed_form=[d['task_id'] for d in sem['details'] if not d['form_correct']]
    wrong_scope=[{'task_id':d['task_id'],'doc_id':s['doc_id']} for d in sem['details'] for s in d['wrong_target_checks'] if s['status']=='supported']
    content=f'''# P1-R 승인 확인·상태 조건 구별과 업무 대상 연결

2026-11-11 (Asia/Seoul). **{headline}** 기존 원본을 유지한 09 서비스 사본에서 구현·검사·개발 비교를 수행하고, 코드를 동결한 뒤 새 자료에서 본문/기존 메타데이터/개선 검색을 각각 1회 실행했다.

## 새 평가 결과

36문서·72질의(정답 있음60/없음12). 첫 결과 정답 Hit@1, 상위3개 정답 Hit@3, 첫 허용 정답 순위 역수 평균 MRR을 사용한다. 실패·정답 누락은 0으로 분모에 남기며 복수 정답은 하나라도 찾으면 검색 성공이다. 무정답은 따로 집계한다.

{metric_table(held)}

기존→개선 첫 결과: 개선 {pair['gained']}개·악화 {pair['lost']}개·동일 {pair['unchanged']}개. 차이 {pair['delta_percentage_points']:+.2f}%p. 개선 항목 {pair['gained_ids']}, 악화 항목 {pair['lost_ids']}. 원응답과 모든 변경 사례의 설명은 [72개 전수 기록](reports/holdout-query-results.md)에 있다.

{kind_table(held)}

## 질문 해석과 대상 근거 진단

독립 검토본의 상태 질의 24개와 무정답 중 상태 조건을 요구하는 10개, 합계 {sem['form_total']}개에서 질문 성격·상태 요구를 별도로 비교했다. 문서 종류 조건과 상태 요구는 나누어 검사한다. 정답 유무와 질문 성격은 독립적인 라벨이다.

{forms}

전체 성격·방향 일치는 {sem['form_correct']}/{sem['form_total']}이다. 정답 있는 상태 질문은 {forms_positive['correct']}/{forms_positive['total']}, 무정답 상태 조건은 {forms_negative['correct']}/{forms_negative['total']}이다. 불일치 ID: {failed_form}. 명시 상태 조건에서 지정한 다른 업무 문서의 잘못된 `supported`는 {sem['wrong_target_supported']}/{sem['wrong_target_checked']}, 설명을 확인할 수 없는 건은 {sem['wrong_target_unavailable']}개다. 잘못 지원한 조합: {wrong_scope}. 이 12쌍은 모두 unknown이었다.

상태 조건 질의 {sem['filter_total']}개 중 정답이 있는 12개에서는 정답 `supported`가 있는 질의가 {sem['filter_gold_supported']}개, 정답 상태가 모두 `unknown`인 질의가 {sem['filter_gold_all_unknown']}개였다. 원집계 `filter_gold_unavailable={sem['filter_gold_unavailable']}`은 이번에는 모두 무정답이라 정답 문서 자체가 없는 {absent_gold}개이며, 실제 정답 설명 누락은 {missing_gold}개다. 실행 실패를 뜻하지 않는다. 이 지표가 정답 없음과 설명 확인불가를 합쳐 부르는 한계는 원집계를 보존한 채 별도로 기록했다.

**대상 연결은 새 자료에서 해결되지 않았다.** V063은 안내판 부착 여부를 물었지만, 앞에 언급된 소식지의 배포 완료를 조건·근거로 잡았다. 허용 정답 문서 U017을 1위로 찾았어도 근거 대상은 틀렸다. 이 확인 질문/정답 문서 내부 오연결은 지정한 다른 문서의 필터만 검사하는 0/12 수치 밖이다. 전체 864개 후보 설명 중 상태 unknown은 863개이고 유일한 supported가 이 사례다. [실패·우연한 적중 분석](reports/holdout-failure-analysis.md)·[원설명 발췌](reports/holdout-failure-analysis.json). 정답 검색·질문 분류·본문 의미 판정은 서로 다른 결과다.

## 이전 평가를 개발용으로 전환

08의 평가 bundle 41개 파일을 byte 동일하게 `dev/bundle`로 복사했다. 코드 보완에 사용했으므로 이번 최종 평가로 다시 세지 않는다. 아래는 동결 직전 {Path(dev_path).name} 결과이며 과거 08의 본문·기존 메타데이터 원응답과 일치했다.

{metric_table(dev)}

이전 개선안의 같은 자료 첫 결과 정답은 35/60이었다. 이번 최종 개발 값은 {dev['arms']['improved']['hit1_correct']}/60이다. 개발과 새 평가를 합산하거나 두 자료의 절대 점수 차이를 성능 변화량으로 해석하지 않는다.

{cases}

H040은 정답 T003을 승인 조건과 충돌한다고 감점하던 처리가 없어져 10위→1위로 돌아왔다. H053은 다른 업무 T017의 supported를 unknown으로 낮추어 2위→1위로 돌아왔지만, 정답 T013의 상태도 여전히 unknown이었다. 따라서 잘못된 가점을 제거한 효과이며 올바른 완료 근거를 찾아냈다는 성공으로 세지 않는다. H015는 inquiry로 분류해 부분 수행을 전체 완료처럼 supported로 표시하던 처리를 없앴다. [세 사례 원설명 대조](reports/development-known-errors.json).

개발 회차별 코드·원응답을 전부 보존했다. 최초 `dev-01`은 39/60이었으며 이후 독립 검토에서 새 경계 실패를 수정했다. 최종 개발 [집계]({dev_path}/summary.json)·[72개 전수 결과](reports/dev-query-results.md).

## 변경과 실패 보완

질문에 승인/완료 단어가 있다고 곧바로 긍정 조건을 적용하던 처리를 바꿨다. `question_mode`(확인/조건/없음), `state_requirement`(승인/미승인/완료/미완료/없음), `document_role_requirement`(초안/회의/정산 등)를 분리했다. 종류와 상태 조건이 함께 있으면 둘을 함께 판단한다.

본문의 상태 술어를 같은 업무 대상·동작과 연결하고, 다른 대상·제외한 대상·완료 여부 검토·단어의 일부는 실제 완료의 근거와 구분한다. 상태 해석에는 PDF 물리 줄바꿈을 합친 근거 구간을 쓰며 저장 본문·원 PDF는 유지한다. 근거와 제외 이유를 설명에 남긴다. [구현 계약·예시·한계](IMPLEMENTATION.md) · [상태 처리](service/doc_service/search_intent.py) · [질문·대상 처리](service/doc_service/search_scope.py).

중복 토큰 제한, 기존 두 검색의 점수, 기본 metadata 모드, 상태×4+시간+고유일치 점수식, 기존 인증/소유권/버전/쿼터/복원 계약을 유지했다. 시간 계산 함수는 유지했으며 새 동작 선택이 그 입력에 영향을 줄 수 있다. 시간의 일반적인 사건 관계 추론은 추가하지 않았다.

독립 검토의 최초 14개 경계 중 11개 실패를 원본 그대로 보존했다. 승인된 거야/승인을 받았니 같은 질문, 같은 문장 안 두 대상, 초안 종류가 상태 조건을 지우는 경우, 마지막 조건에 앞 문구 부정이 전염되는 경우, 승인한도 부분 문자열 등을 포함한다. 구현자의 추가 발견인 완료 여부 검토와 제외 대상도 회귀로 남겼다. [최초 독립 검토](reports/code-review-01/REVIEW-01.md)·[최초 원결과](reports/code-review-01/boundary-results-01.json)·[최종 코드 검토](reports/code-final-review.md).

## 분리·통제·실행 순서

원문, 메타데이터, 질의, 정답 검토를 별도 역할로 수행했다. 새 자료 작성자는 기존 코드/개발 자료/성능을 읽지 않고, 구현자는 코드 동결 전 새 원문·질의·정답을 열지 않았다. 지침에 따른 역할 분리이며 OS 접근 차단이나 서로 다른 모델 표본의 통계적 독립성은 아니다.

6업무×6문서, 3소유자×12후보. 각 업무의 상태4개는 승인 확인/승인 조건/완료 확인/완료 조건을 포함한다. 나머지는 시점2·직접사실2·모호1·표현변화1·무정답2다. 새 입력 정답 검토는 {gold['changed_task_count']}개 질의의 {gold['changed_field_count']}개 주석 필드를 검색 실행 전에 보완했다. 후속 문서가 과거 상태를 직접 증명하는 정답 5개를 3문항에 추가하고, 무정답 10개의 필터 라벨과 1문항의 산술 근거 설명을 바로잡았다. 질의 문구·ID·소유자·순서·72/60/12 분모를 유지했다. [원 질의](holdout/authoring/queries-raw.json)·[검토본](holdout/authoring/queries-reviewed.json)·[정답 검토](holdout/authoring/gold-review.md).

동일 PDF·추출문·메타데이터·owner/ready/v1·clock/quota·query·limit20을 사용하고 모드별 저장소를 분리했다. 여섯 실행 순열을 각12회 적용했다. 서비스에는 정답·유형·의도·의미 라벨을 전달하지 않았다. 각 자료의 실제 요청 {held['public_requests']}개는 3×(36반입+36처리+72검색)다. 실시간 AI 호출은 0회이며 독립 작성한 메타데이터 기록을 재생했다.

코드 동결→평가 내용 열람/정답 검토 확인→PDF 생성→입력 동결→실행 1회 순서다. 두 번째 평가 시도는 다른 출력 폴더라도 exclusive 시도 기록 때문에 거부한다. 평가 뒤 코드·정답·태그를 고치거나 좋은 결과가 나올 때까지 반복하지 않았다. [코드 원장](code-manifest.json)·[입력 원장](holdout-manifest.json)·[시도 기록](reports/holdout-attempt.json)·[입력 검사](reports/holdout-input-validation.json).

최초 PDF 생성 검사는 U001의 빈 문단줄 7개를 추출기가 생략해서 실패했다. 동결된 생성기와 부분 PDF를 보존하고, 별도 입력 어댑터에서 추출 예상문에 빈 줄 생략만 반영했다. 36문서 모두 원래 시각 조판을 유지하며 비어 있지 않은 줄의 글자·토큰 순서가 일치한다. 원 작성문과 추출문의 줄바꿈까지 동일하다는 뜻은 아니다. 검색 규칙·원문·질의·정답·메타데이터는 바꾸지 않았고, 어댑터도 검색 전에 입력 원장으로 동결했다. 이 입력 준비 실패는 검색 평가 회차가 아니다. [최초 실패와 보존 파일](reports/materialization-01/failure-diagnosis.json)·[입력 어댑터](holdout/authoring/_materialize_pdf_adapter.py).

p95는 검색 요청 처리 구간만 측정한 단발 관측으로 본문/기존/개선 {held['latency']['body']['p95_ms']:.4f}/{held['latency']['metadata']['p95_ms']:.4f}/{held['latency']['improved']['p95_ms']:.4f}ms다. 처리량·실사용 성능 우위로 해석하지 않는다.

## 검사와 원본 보존

최종 신규·기존 검색 검사 {tests['passed']}/{tests['executed']}, 기존 서비스 회귀 {reg['passed']}/{reg['executed']}. 독립 사후 감사 passed={audit['passed']}, 서비스 재호출 {audit['service_calls']}회, 불일치 {len(audit['failures'])}건이다. 시험 통과는 정답 의미·실제 효용의 보증이 아니다. `new-tests-final`은 독립 최종 검사 로그의 byte 동일한 사본으로 별도 재실행이 아니며 [출처](reports/new-tests-final/provenance.json)를 남겼다.

사후 보고서 생성기의 무정답 Hit@1=None 표시 오류도 [최초 스크립트와 수정 기록](reports/report-generation-recovery.json)에 보존했다. 표 작성의 조건 분기만 고쳤고 동결 집계·검색 코드·원응답은 유지했다. 검색을 다시 실행하지 않았다.

[새 검사]({seal['new_tests_run']}/result.json)·[기존 회귀]({seal['regression_run']}/result.json)·[독립 사후 감사](reports/post-run-audit.md)·[감사 JSON](reports/post-run-audit.json)·[최종 전달 검사](reports/delivery-verification-02.json).

기존 실행 파일 {counts['prior']}개, 동결 코드 {counts['code']}개, 새 평가 입력 {counts['held']}개, 원실행 {counts['raw']}개를 해시 원장으로 대조한다. 주 MD의 과거 1–31절과 기존 변경 이력도 보존한다. [원실행 원장](reports/raw-output-manifest.json)·[이전 파일 원장](reports/prior-artifact-ledger.json)·[주 MD 변경 전 사본](reports/main-before.md).

## 남은 보완점

우선 보완할 것은 실제 질문 대상과 배경 절의 분리다. V002·V026은 승인 조건 뒤의 “몇 대인지/누가 … 하는지”를 승인 여부 질문으로 바꾸었고, V063은 안내판 대신 소식지에 완료 근거를 연결했다. V062는 “승인을 보류한”을 승인 상태로 잘못 분류했다. V014·V038에서는 생략된 대상/예비 물량을 연결하지 못해 정답 근거도 unknown이었다. 단순히 대상 일치 조건을 느슨하게 하는 대신, 맞는 대상의 근거를 찾는 비율과 다른 대상을 지원하는 비율을 함께 검증해야 한다.

기존→개선 악화 12개 중 7개는 정답이 1위 동점에 포함됐지만 ID 정렬에서 밀렸다. 반대로 개선 6개 중 5개도 동점이었다. 첫 결과 동점은 기존 {held['arms']['metadata']['top_tie_count']}/60에서 개선 {held['arms']['improved']['top_tie_count']}/60으로 늘었다. 고유 토큰 제한만으로 관련성을 정렬하기 어렵고, V030은 정답 회의 문서가 1위→9위로 떨어졌다. 기존 점수식에서 상태가 unknown일 때 쓸 기본 관련성 순위·필드 정보·조사/약칭 처리를 별도 비교할 필요가 있다. **현 개선안을 기본 검색으로 승격할 근거는 없다.**

질문 확인/정답 문서 내부의 다른 업무 근거까지 진단 범위를 넓히고, `gold_absent`와 설명 확인불가를 분리할 필요가 있다. V070의 “비상대피 안내 판 12장, 48만원”은 세 방식 모두 고유 토큰 일치가 없어 빈 결과를 반환했다. 띄어쓰기·금액·수량 표현 차이는 상태 처리만으로 해결되지 않는다. 반대로 무정답 12개는 모두 세 방식에서 결과를 반환했다. 사건 날짜/작성일/지급일/귀속월, 무정답·추가 질문 정책도 남는다. 이번에는 필드 가중치·형태소 분석·외부 AI나 배포를 추가하지 않았다.

후속 개선에는 이번 결과를 다시 개발용으로 사용하고 또 다른 새 평가 자료와 사람의 정답 검토를 준비해야 한다. 같은 자료를 다시 튜닝한 수치를 최종 일반화 결과로 제시하지 않는다. 실제 사용자 효용·비용·실시간 AI 품질 및 기존 파일/DB 강제 종료 내구성은 미검증/미보장 범위다.
'''
    write_new(ROOT/'README.md',content)
    section=f'''## 32. 승인 확인·상태 조건 구별과 완료 근거의 업무 대상 연결

2026-11-11, 이전 평가 자료를 개발용으로 전환하고 별도 09 사본에서 질문 성격과 업무 대상 연결을 보완했다. **{headline}** [전체 기록](ai-review-runs/2026-11-11-09/README.md)·[구현 계약](ai-review-runs/2026-11-11-09/IMPLEMENTATION.md).

‘승인됐는지’ 같은 확인 질문과 ‘승인된/승인되지 않은 문서’ 같은 상태 조건을 나누는 규칙을 추가했다. 질문 성격·상태 요구·문서 종류를 분리하고 ‘승인된 초안’의 결합 조건을 유지하는 것이 구현 계약이다. 완료 근거는 같은 업무 대상·동작의 본문 구간에 연결하도록 제한하고 근거·제외 이유·unknown을 기록한다. 개발 경계 검사에서는 통과했지만 새 표현의 분류와 대상 연결은 아래처럼 실패가 남았다. 중복 제한·기존 두 검색·점수식·기본 metadata·기존 서비스 계약은 유지했다.

### 32.1 개발과 새 평가의 실제 결과

08 평가 bundle 41개 파일을 byte 동일하게 복사해 개발용으로 전환했다. 개발은 최종 {Path(dev_path).name}, 새 평가는 코드 동결 후 36문서/72질의(정답 있음60/없음12)에서 세 방식 각1회다. 서로 다른 자료의 점수를 합산하지 않는다.

| 자료·지표 | 본문 | 기존 메타데이터 | 개선안 |
| --- | ---: | ---: | ---: |
| 개발 첫 결과 정답 | {dev['arms']['body']['hit1_correct']}/60 | {dev['arms']['metadata']['hit1_correct']}/60 | {dev['arms']['improved']['hit1_correct']}/60 |
| 개발 상위3개 정답 | {dev['arms']['body']['hit3_correct']}/60 | {dev['arms']['metadata']['hit3_correct']}/60 | {dev['arms']['improved']['hit3_correct']}/60 |
| 새 평가 첫 결과 정답 | {held['arms']['body']['hit1_correct']}/60 | {before}/60 | {after}/60 |
| 새 평가 상위3개 정답 | {held['arms']['body']['hit3_correct']}/60 | {held['arms']['metadata']['hit3_correct']}/60 | {held['arms']['improved']['hit3_correct']}/60 |
| 새 평가 MRR | {held['arms']['body']['mrr']:.6f} | {held['arms']['metadata']['mrr']:.6f} | {held['arms']['improved']['mrr']:.6f} |
| 새 평가 무정답 오탐 | {held['arms']['body']['false_positive']}/12 | {held['arms']['metadata']['false_positive']}/12 | {held['arms']['improved']['false_positive']}/12 |

Hit@1은 첫 결과 정답, Hit@3은 상위3개 정답 포함, MRR은 첫 허용 정답 순위 역수 평균이다. 실패/누락은 0이며 무정답은 별도 집계한다. 새 평가 기존→개선은 개선 {pair['gained']}·악화 {pair['lost']}·동일 {pair['unchanged']}개, {pair['delta_percentage_points']:+.2f}%p다. [개발 전수](ai-review-runs/2026-11-11-09/reports/dev-query-results.md)·[평가 전수·근거](ai-review-runs/2026-11-11-09/reports/holdout-query-results.md)·[집계](ai-review-runs/2026-11-11-09/reports/holdout-01/summary.json).

{kind_table(held)}

### 32.2 의미 진단과 알려진 오류 재검사

{cases}

H040은 정답 T003의 잘못된 승인 조건 감점을 제거했다. H053은 다른 업무 T017의 supported를 unknown으로 내려 정답 순위를 복원했지만 정답 T013도 unknown이었다. 올바른 완료 근거를 찾아냈다는 성공으로 대신하지 않는다. H015는 문의를 긍정 조건으로 읽어 부분 수행을 supported로 표시하던 처리를 없앴다. [개발 원설명 대조](ai-review-runs/2026-11-11-09/reports/development-known-errors.json).

이는 개발 자료의 회귀 결과다. 새 평가에서는 상태 질문24개와 무정답 중 상태 조건10개를 합친 {sem['form_total']}개 중 질문 성격·상태 방향 {sem['form_correct']}개가 일치했다. 정답 있는 상태 질문은 {forms_positive['correct']}/{forms_positive['total']}, 무정답 상태 조건은 {forms_negative['correct']}/{forms_negative['total']}이다. 불일치 ID는 {failed_form}다. 정답 있는 상태 조건12개에서는 정답 supported가 있는 질의 {sem['filter_gold_supported']}개, 정답이 모두 unknown인 질의 {sem['filter_gold_all_unknown']}개였다. 원집계 filter_gold_unavailable={sem['filter_gold_unavailable']}은 모두 정답 문서 자체가 없는 {absent_gold}개를 뜻하며 실제 설명 누락은 {missing_gold}개다. 실행 실패가 아니다. 원집계는 유지하고 지표명의 구분 한계를 기록했다.

지정한 다른 업무 문서의 필터 12쌍은 모두 unknown으로 오지원 {sem['wrong_target_supported']}/{sem['wrong_target_checked']}, 설명 확인불가 {sem['wrong_target_unavailable']}개였다. 그러나 V063은 대피 안내판 부착 여부를 물었는데 소식지 배포 완료를 근거로 supported를 주었다. 허용 정답 U017을 1위로 찾았어도 대상 근거는 잘못됐다. 확인 질문 및 정답 문서 내부의 다른 업무 근거는 이 12쌍 검사 밖이다. 전체 후보864개 중 unknown863개, supported1개이며 유일한 supported가 V063/U017이다. **정답 적중과 근거 의미는 별개이며 대상 연결 해결로 볼 수 없다.** [실패·동점·우연한 적중 분석](ai-review-runs/2026-11-11-09/reports/holdout-failure-analysis.md).

### 32.3 분리·실패·검사·보존

원문/메타데이터/질의/정답 검토를 별도 역할로 분리했고 구현자는 코드 동결 전 새 평가를 열지 않았다. OS 격리가 아닌 지침 기반 분리다. 정답 검토의 사전 변경 {len(gold.get('changes',[]))}건은 원본·검토본·이유를 보존했다. [정답 검토](ai-review-runs/2026-11-11-09/holdout/authoring/gold-review.md). 동일 PDF·추출문·메타데이터·owner/ready/v1·clock/quota·query/limit20, 여섯 순열 각12회, 별도 상태 폴더로 비교했다. 정답·유형·의도·의미 라벨은 서비스에 전달하지 않았다. 실제 요청은 자료별 {held['public_requests']}개다. 실시간 AI 호출은0회로 작성한 메타데이터 기록을 재생했다.

초기 독립 경계14개 중11개 실패(확인 질문 변형·혼합 대상·종류/상태 조건 소실·부정 전염·부분 문자열)를 보존하고 동결 전에 보완했다. 개발 회차별 원코드·원응답과 실패 로그를 유지했다. 평가의 두 번째 시도는 다른 출력 경로라도 거부하도록 했으며 코드·입력 동결 뒤 각 방식1회만 평가했다. [초기 검토](ai-review-runs/2026-11-11-09/reports/code-review-01/REVIEW-01.md)·[코드 원장](ai-review-runs/2026-11-11-09/code-manifest.json)·[평가 원장](ai-review-runs/2026-11-11-09/holdout-manifest.json)·[단발 시도](ai-review-runs/2026-11-11-09/reports/holdout-attempt.json).

최종 검색/집계/보호 시험 {tests['passed']}/{tests['executed']}, 기존 서비스 회귀 {reg['passed']}/{reg['executed']}. 독립 사후 감사 passed={audit['passed']}, 불일치 {len(audit['failures'])}건, 서비스 재호출 {audit['service_calls']}회다. [검색 시험](ai-review-runs/2026-11-11-09/{seal['new_tests_run']}/result.json)·[기존 회귀](ai-review-runs/2026-11-11-09/{seal['regression_run']}/result.json)·[감사](ai-review-runs/2026-11-11-09/reports/post-run-audit.md). 검사 통과와 검색 효용·근거 해석의 정확성은 구분한다.

기존 실행 {counts['prior']}개·동결 코드 {counts['code']}개·평가 입력 {counts['held']}개·원실행 {counts['raw']}개와 주 MD 1–31절·기존 이력을 대조한다. [전달 검사](ai-review-runs/2026-11-11-09/reports/delivery-verification-02.json)·[변경 전 사본](ai-review-runs/2026-11-11-09/reports/main-before.md). 최초 PDF 생성은 추출기가 빈 문단줄7개를 생략해 U001에서 실패했다. 생성기/부분 PDF를 보존하고 별도 입력 어댑터로 빈 줄 생략만 반영했으며 36개 문서의 나머지 글자·토큰은 일치했다. 어댑터도 평가 전 입력으로 동결했다. [준비 실패](ai-review-runs/2026-11-11-09/reports/materialization-01/failure-diagnosis.json). 사후 보고서 표시 오류 수정은 [별도 기록](ai-review-runs/2026-11-11-09/reports/report-generation-recovery.json)에 보존했다. 검색·원응답 재실행/수정은 없다. 단발 p95는 본문/기존/개선 {held['latency']['body']['p95_ms']:.4f}/{held['latency']['metadata']['p95_ms']:.4f}/{held['latency']['improved']['p95_ms']:.4f}ms이며 실사용 처리량 검증이 아니다.

### 32.4 남은 보완점

우선순위는 실제 질문 대상과 배경 절의 분리다. V002/V026의 “승인된 자료 중 누가/몇 대인지”, V063의 “A 완료 연락 때 B도 완료인가”를 구분해야 한다. V062의 승인 보류 방향, V014/V038의 생략된 대상·물량 연결도 남는다. 정확한 대상 근거를 찾는 비율과 잘못된 대상을 지원하는 비율을 함께 검사하고, 확인 질문/정답 문서 내부의 오연결과 gold_absent/설명 확인불가를 구별해야 한다.

첫 결과 동점은 기존 {held['arms']['metadata']['top_tie_count']}/60→개선 {held['arms']['improved']['top_tie_count']}/60으로 늘었다. 악화12개 중7개는 정답이 동점에 있었지만 ID 정렬에서 밀렸고, 개선6개 중5개도 동점이었다. V030은 회의 정답이 1위→9위가 됐다. 상태 unknown일 때 기본 관련성 순위, 필드 정보, 조사/약칭을 별도 평가해야 하며 **현 개선안을 기본 검색으로 승격할 근거는 없다.** 사건 시점·귀속월, 무정답/추가 질문 정책도 남는다.

이번에는 필드 가중치·형태소 분석·외부 AI·배포를 추가하지 않았다. 후속 개선에 이번 결과를 사용하면 이 자료도 개발용으로 전환하고 별도의 새 평가와 사람의 정답 검토가 필요하다. 실제 사용자 효용·통계적 우위·비용·실시간 AI 품질과 기존 파일/DB 강제 종료 내구성은 확인하지 않았다. 구현·단발 비교·원본 보존·기록과 실제 운영 준비를 구분한다.


'''
    snapshot=(ROOT/'reports/main-before.md').read_bytes();main=MAIN/'ai-review-system-design.md'
    assert main.read_bytes()==snapshot,'Main changed concurrently; inspect rather than overwrite'
    marker='## 변경 이력'.encode();before_history,history=snapshot.split(marker,1)
    updated=before_history+section.replace('\n','\r\n').encode()+marker+history
    old_label='- 최신 확인:'.encode();assert updated.count(old_label)==1
    updated=updated.replace(old_label,'- 이전 상태·시점 비교:'.encode(),1)
    latest=f'- 최신 확인: 승인 확인/상태 조건 구분과 완료 근거의 업무 대상 연결을 보완 구현하고 이전 평가를 개발로 전환했다. 새 36문서/72질의에서 세 검색 각1회 비교한 첫 결과 정답은 본문/기존/개선 {held["arms"]["body"]["hit1_correct"]}/60·{before}/60·{after}/60이다. {headline} 정답 있는 상태 질문의 성격·방향 {forms_positive["correct"]}/{forms_positive["total"]}, 대상 오연결·검사·보존은 32절에 기록했다.\r\n\r\n'
    start='## 1. 사용자가 제시한 방향과 설계의 상태'.encode();updated=updated.replace(start,latest.encode()+start,1)
    row=f'| 2026-11-11 | 승인 확인/상태 조건 구별과 완료 근거의 업무 대상 연결을 09 사본에 보완하고 개발 전환·새 평가를 32절에 기록했다. | 새 평가 세 방식각1회, Hit@1 본문/기존/개선 {held["arms"]["body"]["hit1_correct"]}/60·{before}/60·{after}/60. 질문 성격/방향 {sem["form_correct"]}/{sem["form_total"]}; 검색 시험 {tests["passed"]}/{tests["executed"]}·기존 회귀 {reg["passed"]}/{reg["executed"]}. 실패와 기존 {counts["prior"]}개 원본·과거1–31절 보존. 평가 후 튜닝/재실행·실사용 검증 없음. |\r\n'
    tail=b'\r\n[source-code-review]:';assert updated.count(tail)==1
    updated=updated.replace(tail,row.encode()+tail,1);main.write_bytes(updated)
    print({'readme_written':True,'main_section':32,'heldout_hit1':after,'form_correct':sem['form_correct'],'preservation_counts':counts})
if __name__=='__main__':main()
