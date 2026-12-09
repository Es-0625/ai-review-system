"""Record the failed one-shot evaluation without changing its inputs or outputs."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from closure_artifacts import load, sha, verify, write


def main():
    audit = load(ROOT/'reports/holdout-audit-02.json')
    assert audit['passed'] is False and audit['semantic_available'] is True
    assert audit['verified_original_artifacts'] == 54894
    assert audit['semantic_review']['unsupported_evidence_count'] == 3
    assert len(audit['gates']) == 26 and sum(g['passed'] for g in audit['gates'].values()) == 17
    for filename in ('closure-code-seal.json', 'closure-input-seal.json'):
        verify(load(ROOT/'reports'/filename)['files'])
    date = datetime.now(timezone(timedelta(hours=9))).date().isoformat()
    table = ['| 검색 방식 | 첫 정답 문서 | 상위3개 안 정답 문서 | 무정답 질문에 결과를 반환한 수 |',
             '|---|---:|---:|---:|']
    for arm, label in [('body','본문'),('metadata','기존 메타데이터'),('improved','개선 검색의 확인된 결과')]:
        m = audit['public_metrics']['arms'][arm]
        table.append(f"| {label} | {m['hit1_correct']}/60 | {m['hit3_correct']}/60 | {m['false_positive']}/12 |")
    m = audit['candidate_metrics']['arms']['improved']
    table.append(f"| 개선 검색의 참고 후보 | {m['hit1_correct']}/60 | {m['hit3_correct']}/60 | {m['false_positive']}/12 — 답으로 표시하지 않음 |")
    table = '\n'.join(table)
    summary = f'''**첫 작업은 아직 완료되지 않았다.** 사용자와 정한 로컬 시제품 기준을 유지했으며, 독립 새 가상 자료의 단발 평가가 기준에 미달했다. 코드 고정 후 BA36문서/BB72질문을 처음 열고 입력65파일을 고정한 뒤 세 방식을 각1회 실행했다. 결과·정답·분모를 사후 수정하거나 검색을 다시 실행하지 않았다.

{table}

정답 있음60·없음12문항을 평가 전에 고정했다. 개선 검색의 공개 첫 정답은48/60 이상, 상위3개는54/60 이상이어야 했으나15/60·16/60이었다. 참고 후보에는 정답60/60이 있었고, 누락된44문항도 모두 후보 상위3개 안에 있었다. 후보를 확인된 답으로 세지 않는다. 무정답12문항은 모두 공개 답을 보류했다.

독립 검토는72질문과36원문, 공개 문서60개에서 직접 인용60개·중첩 근거3개를 확인했다. 직접 인용57개가 지원 판정이며 그중48개는 탐색 결과다. 부적합3개는 BB025의 부분 범위 표시 누락, BB041의 메모 정리일/재허가일 혼동, BB063의 최초 허가 질문에 재허가 문서 공개다. BB025의 원문 인용 자체는 맞지만 구조화 범위가 부분을 나타내지 못했다. 질문별로 적어도 한 지원 인용을 얻은 것은14문항이다.

문의/조건·상태 방향20/24, 명시 완료 범위7/12, 상태 조건4/12, 핵심 상태 사실4/24였다. 실제 최종 감사26개 중17개가 통과하고9개가 실패했다. 이전 실행54,894파일의 해시 보존과 실험 입력·출력·코드 연결은 통과했다.
'''
    process = '''평가 전 고정 후보21은 두 개발 자료에서 AX59/60·AZ58/60, 무정답 각12/12를 유지했고, 검색/검증1,128/1,128·서비스61/61 및 별도 명세·품질 검토를 통과했다. 이 통과를 새 자료의 성능으로 대신하지 않았다. 개발 과정의 모든 실패와 수정 전 소스를 보존했다.

원 감사01은 실제 검색기의 토큰 규약과 달리 단순 소문자/공백 분리를 사용해 BA006의 인덱스 검사에서 중단됐다. 검색기는 NFKC 정규화와 독립 ‘문서’ 토큰 제외도 수행한다. 봉인 소스와 원출력을 바꾸지 않고, 별도 사후 읽기전용 검사기의 그 계산식 한 줄을 맞췄다. 정상 인덱스108/108, 고의 변조3/3 거부를 확인한 감사02가 실제 검색 실패를 위와 같이 확정했다. 이는 검색 재실행이나 실패 기준 완화가 아니다.

원시 품질205/209의 네 기대 차이는 선행 정정의 기관·거래 귀속이 불명확하다는 독립 판단과 함께 보존했다.209/209로 바꾸지 않았다. 작성자·정답 검토자를 분리한 새 자료를 특정 코드 분기에 맞춰 고치지 않았다.'''
    next_work = '''44개 누락은 상태18·날짜/시각9·직접 사실11·역별칭6개다. 문서 후보 회수보다 질문이 요구하는 정보와 제약/배경, 원문의 사건/속성 역할 연결이 우선 보완점이다. ‘물의 양이 얼마’를 화폐로 읽거나 ‘허가된 라벨의 규격’을 승인 상태로 읽는 분기를 공통 구조에서 바로잡아야 한다. 복수 요구를 전부 입증하고 작성일·수행일·보고일·상대 날짜 및 최초/재허가를 구분해야 한다.

BA/BB는 다음 폴더의 개발 자료로 전환한다. 기존 AX·AZ도 유지하고 세 개발 묶음을 같은 기준으로 검사한다. 새로운 독립 자료는 다른 원문으로 작성·검토하고, 다음 코드 승인·고정 뒤에만 열어 각 방식1회 평가한다. 동일 실패 표본을 성공할 때까지 반복해 새 평가라고 부르지 않는다. 나머지 세 작업(검토 체계 범용성 검증·실제 사용자 효용 확인·운영 준비)은 미착수다.'''
    readme = f'''# P1-R 독립 새 평가 실패와 후속 개발

> **남은 네 작업: 0/4 완료 · ① 검색 오류 보완 진행 중.** 기준일: {date} (Asia/Seoul). 로컬 완료 기준 미달이며 별도 다음 폴더에서 계속한다.

{summary}
## 개발 검증과 사후 감사의 구분

{process}

## 남은 보완과 다음 실행

{next_work}

- [최종 실패 감사02](reports/holdout-audit-02.json) · [원 감사01의 도구 오류](reports/holdout-audit-01.json)
- [단발 원응답](reports/holdout-01/paired-results.jsonl) · [독립 의미 검토](reports/holdout-semantic-review-01/review.md)
- [44문항 원인 분석](reports/holdout-failure-analysis-01.md) · [전체 개발 기록](DEVELOPMENT.md)
- [검사기 보정 원문](reports/readonly-audit-correction-01/verify_setup.diff) · [보정 검사](reports/readonly-audit-correction-01/checks.json)
- [전체 검색 시험](reports/final-search-09/result.json) · [서비스 시험](reports/final-service-09/result.json)
- [별도 명세](reports/specification-09/review.md) · [별도 품질](reports/quality-09/review.md)
- [다음 계획](../2026-11-19-01/PLAN.md) · [다음 작업 폴더](../2026-11-19-01/README.md)
'''
    prefix = 'ai-review-runs/2026-11-18-09/'
    section = f'''## 48. P1-R 두 번째 독립 새 평가의 실패와 후속 보완 ({date})

{summary}
{process}

{next_work}

[실패 보고서]({prefix}README.md) · [실제 감사02]({prefix}reports/holdout-audit-02.json) · [독립 의미 판정]({prefix}reports/holdout-semantic-review-01/review.md) · [다음 계획](ai-review-runs/2026-11-19-01/PLAN.md)

'''
    main_path = ROOT.parents[1]/'ai-review-system-design.md'
    original = (ROOT/'reports/main-before.md').read_bytes()
    assert main_path.read_bytes() == original
    marker = '## 변경 이력'.encode()
    assert original.count(marker) == 1 and '## 48.'.encode() not in original
    nl = '\r\n' if b'\r\n' in original else '\n'
    sb = section.replace('\n',nl).encode()
    entry = (nl+f'- {date}: 두 번째 독립 새 가상 평가에서 공개 정답15/60·상위3개16/60, 부적합 지원3개로 실패했다.09 원본과 감사 도구 보정 결과를48절에 보존하고2026-11-19-01에서 첫 작업을 계속한다. 네 작업0/4 완료다.'+nl).encode()
    updated = original.replace(marker,sb+marker,1)+entry
    progress = ('> **전체 진행상황: 남은 네 작업 0/4 완료 · ① 검색 오류 보완 진행 중 · ② 검토 체계 범용성 검증, ③ 실제 사용자 효용 확인, ④ 운영 준비 미착수.** '
                '09는 전체시험1,128/1,128·서비스61/61와 두 개발의 독립 검토를 통과했으나 새 평가에서 공개 첫 정답15/60·상위3개16/60·부적합 지원3개로 실패했다. '
                '48절에 원본과 실제 결과를 보존하고 [다음 계획](ai-review-runs/2026-11-19-01/PLAN.md)에 따라 질문의 요구 정보·조건과 본문 사실 연결을 보완한다. 완료 기준을 낮추거나 동일 새 평가를 성공할 때까지 재실행하지 않는다. 전체 프로젝트의 가중 백분율로 환산하지 않는다.').encode()
    updated,n=re.subn(rb'^> [^\r\n]*',lambda _:progress,updated,count=1,flags=re.M)
    assert n==1
    updated,n=re.subn(rb'^'+re.escape('- 마지막 갱신: '.encode())+rb'[^\r\n]*',lambda _:f'- 마지막 갱신: {date} (Asia/Seoul)'.encode(),updated,count=1,flags=re.M)
    assert n==1
    body='## 1. 사용자가 제시한 방향과 설계의 상태'.encode()
    restored=updated.replace(sb,b'',1).replace(entry,b'',1)
    assert restored[restored.index(body):]==original[original.index(body):]
    backup=ROOT/'reports/markdown-before-failure'
    backup.mkdir(exist_ok=False)
    for name in ('README.md','DEVELOPMENT.md','IMPLEMENTATION.md'):
        (backup/name).write_bytes((ROOT/name).read_bytes())
    (ROOT/'reports/failure-section-48.md').write_bytes(sb)
    (ROOT/'reports/failure-changelog-entry-48.md').write_bytes(entry)
    (ROOT/'README.md').write_text(readme,encoding='utf8')
    main_path.write_bytes(updated)
    with (ROOT/'DEVELOPMENT.md').open('a',encoding='utf8') as f:
        f.write('\n\n## 독립 새 평가의 최종 실패\n\n'+summary+'\n'+process+'\n\n'+next_work+'\n\n[실제 감사02](reports/holdout-audit-02.json) · [독립 의미 검토](reports/holdout-semantic-review-01/review.md)\n')
    text=(ROOT/'IMPLEMENTATION.md').read_text(encoding='utf8')
    text=text.replace('> **남은 네 작업: 0/4 완료 · 첫 작업 진행 중.** 이 문서는 진행 중인 로컬 규칙 시제품의 구현 설명이다. 최종 통과 여부는 실제 평가와 독립 의미 검토 뒤에 기록한다.',
                      '> **남은 네 작업: 0/4 완료 · 첫 작업 진행 중.** 아래는09 고정 구현의 설명이다. 개발 검증은 통과했으나 독립 새 평가가 실패했으며, 최종 결과는 README.md와 이 문서 끝에 기록했다.')
    text+='\n\n## 고정 구현의 독립 평가 결과\n\n'+summary+'\n'+next_work+'\n\n[실패 원인 분석](reports/holdout-failure-analysis-01.md) · [최종 실패 감사](reports/holdout-audit-02.json)\n'
    (ROOT/'IMPLEMENTATION.md').write_text(text,encoding='utf8')
    write(ROOT/'reports/failure-finalization-01.json',{
        'date_kst':date,'script_sha256':sha(Path(__file__)),
        'original_main_sha256':sha(ROOT/'reports/main-before.md'),
        'main_sha256':sha(main_path),'old_body_preserved':True,
        'audit_sha256':sha(ROOT/'reports/holdout-audit-02.json'),
        'status':'first work remains incomplete; continue in 2026-11-19-01'})
    print('Recorded failed evaluation and section 48; delivery verification remains.')


if __name__ == '__main__':
    main()
