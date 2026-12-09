"""Freeze the next scope only after the unchanged inherited suites finish."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, value):
    with path.open('x', encoding='utf8') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2)
        stream.write('\n')


def main():
    for mode, count in (('search',1241),('service',61)):
        folder = ROOT/'reports'/('inherited-'+mode+'-01')
        result, proof = load(folder/'result.json'), load(folder/'source-provenance.json')
        assert result['executed'] == result['passed'] == count
        assert proof['unchanged'] and proof['exit_code'] == 0
        assert not result['errors'] and not result['failures'] and not result['skipped']
        for item in proof['files']:
            assert sha(ROOT/item['path']) == item['sha256'],item['path']
    for name in ('PLAN.md','SCOPE.md','AUTHORING-CONTRACT.md','EVIDENCE-CONTRACT.md'):
        assert sha(ROOT/name) == sha(ROOT/'reports'/('parent1902-'+name))
    author = (ROOT/'AUTHORING-CONTRACT.md').read_text(encoding='utf8')
    for old,new in {
        'P1R-LOCAL-CLOSURE-HOLDOUT-4':'P1R-LOCAL-CLOSURE-HOLDOUT-5',
        'BE001..BE036':'BG001..BG036','BF001..BF072':'BH001..BH072',
        'AE1..AE6':'AF1..AF6','business_id(BG#)':'business_id(BI#)',
        'evidence_id(EH###)':'evidence_id(EI###)',
        '2026111902':'2026111903','2026-11-19-02':'2026-11-19-03',
    }.items():
        assert old in author,old
        author=author.replace(old,new)
    for name in ('PLAN.md','SCOPE.md'):
        (ROOT/name).write_bytes((ROOT/'reports'/('next-'+name)).read_bytes())
    (ROOT/'AUTHORING-CONTRACT.md').write_text(author,encoding='utf8')
    write(ROOT/'reports/fifth-contract-freeze.json',{
        'created_utc':datetime.now(timezone.utc).isoformat(),
        'fresh_semantic_contents_opened_by_root_or_implementer':False,
        'development_datasets':['current-dev','promoted-dev','expanded-dev','recovery-dev','refinement-dev'],
        'fresh_dataset':'P1R-LOCAL-CLOSURE-HOLDOUT-5','seed':2026111903,
        'files':{name:sha(ROOT/name) for name in ('PLAN.md','SCOPE.md','AUTHORING-CONTRACT.md','EVIDENCE-CONTRACT.md')},
    })
    readme='''# P1-R 원문 대상·정보 연결 보완

> **남은 네 작업: 0/4 완료 · ① 검색 오류 보완 진행 중 · 나머지 세 작업 미착수.**

19-02의 독립 새 평가가 공개 정답 문서 적중15/60·15/60, 무정답 오공개1/12로 기준에 미달했다. 참고 후보56/60·58/60과 공개 근거 정확성을 구분한다. 이전 실행은 다시 호출하지 않고 실패 원본·독립 의미 검토·실제 감사를 마무리해 보존한다.

봉인 소스160개와 입력72개의 해시를 대조해 별도 폴더에 복사했다. BE/BF의 bundle·annotations는 refinement-dev로 바이트 동일 전환하고 AX·AZ·BB·BD와 함께 다섯 개발 묶음으로 유지한다. 수정 전 검색/검증1,241/1,241·서비스61/61 기준선은 통과했다.

원문 제목·실제 대상과 동작·명시 별칭·정보 역할을 읽어 질문에 연결하는 공통 처리를 보완한다. 새 독립 자료의 최초 열람·검색은 아직 하지 않았다. 부모의 최종 실패 기록/원장은 별도로 마무리한 뒤 고정해야 하며, 현재 복사만으로 전체 원본 보존을 완료했다고 표시하지 않는다.

[계획](PLAN.md) · [범위](SCOPE.md) · [개발 기록](DEVELOPMENT.md) · [입력 계약](AUTHORING-CONTRACT.md) · [기준선](reports/inherited-search-01/result.json)
'''
    development='''# 개발 기록

사용자가 정한 로컬 시제품 완료 기준과 첫 작업이 끝날 때까지 계속하는 요청을 이어간다. 새 평가의 실패를 성공으로 바꾸지 않고 다음 개발 폴더를 분리했다.

## 격리 복사와 수정 전 확인

부모19-02의 봉인 소스160개·입력72개를 해시 대조하고 기존 폴더 및 BE/BF의 bundle·annotations43파일을 복사했다. 비 reports 복사 파일은1,284개다. 이전 네 개발은 그대로이고 BE/BF는 refinement-dev로 개발 전환했다. 부모 최종 기록과 전체 파일 원장은 아직 마무리 중이며 이를 이후 별도 고정해야 한다.

변경 전 실제 전체 검색/검증1,241/1,241과 서비스61/61을 통과했다. 실패·오류·건너뜀0, 각 소스·자료1,269파일이 실행 전후 동일했다. 서비스 로그의 의도된 timeout 음성 대조는 전체 시험 실패와 구분한다. 기존 시험 ID·소스·기대 의미를 유지한다.

그 다음 PLAN/SCOPE/AUTHORING/EVIDENCE 네 문서를 fifth-contract-freeze로 고정했다. 이전 네 계약의 원문은 parent1902-* 파일에, 이전 세대 계약과 원장은 기존 이름 그대로 보존했다. 새 자료의 의미 내용은 아직 작성·열람하지 않았다.

[복사 절차](reports/bootstrap-fifth-01.py) · [복사 원장](reports/initial-copy-manifest.json) · [검색 기준선](reports/inherited-search-01/result.json) · [서비스 기준선](reports/inherited-service-01/result.json) · [새 기준 고정](reports/fifth-contract-freeze.json)
'''
    for name,text in (('README.md',readme),('DEVELOPMENT.md',development)):
        with (ROOT/name).open('x',encoding='utf8') as stream:stream.write(text)
    print({'frozen':True,'development_sets':5,'inherited_search_tests':1241,'service_tests':61})


if __name__=='__main__':
    main()
