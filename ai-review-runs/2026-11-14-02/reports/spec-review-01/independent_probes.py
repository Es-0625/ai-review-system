"""Finite independent probes of the declared grammar, not a Korean benchmark."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(ROOT),str(ROOT/'service')]
from doc_service.search_intent import query_constraints,target_evidence
from doc_service.search_focus import question_focus
from run_comparison import protected_code_files

rows=[]
DEFAULT='구름 표찰 전체 배포를 완료한 자료'


def probe(name,text,expected,query=DEFAULT,extent=None,fit=None):
    constraints=query_constraints(query)
    result=target_evidence(constraints,text)
    observed=result['observations']
    states=[x['observed_state'] for x in observed]
    passed=states==expected
    if extent is not None: passed=passed and [x['claim_scope']['extent'] for x in observed]==extent
    if fit is not None: passed=passed and [x['fit']['status'] for x in observed]==fit
    rows.append(dict(name=name,query=query,text=text,expected_states=expected,expected_extent=extent,
                     expected_fit=fit,passed=bool(passed),constraints=constraints,result=result))


def focus_probe(name,query,expected_targets=None,expected_role=None,ambiguous=None,kept=None):
    c=query_constraints(query)
    passed=True
    if expected_targets is not None: passed=passed and c['target_terms']==expected_targets
    if expected_role is not None: passed=passed and c['document_role_requirement']==expected_role
    if ambiguous is not None: passed=passed and c['focus_ambiguous']==ambiguous
    if kept is not None: passed=passed and kept in question_focus(query)['focus_text']
    rows.append(dict(name=name,query=query,passed=bool(passed),constraints=c,focus=question_focus(query)))


focus_probe('source location removed','확인 요청서만 보면 구름 표찰 배포는 완료됐는지 알려줘.', ['구름','표찰'])
focus_probe('source relative phrase removed','회신에 함께 적힌 구름 표찰 배포는 완료됐는지 알려줘.', ['구름','표찰'])
focus_probe('state filter retained','승인된 자료에서 구름 표찰 배포는 완료됐는지 알려줘.', kept='승인된 자료에서')
focus_probe('payment document role retained','정산 문서에서 구름 표찰 정산이 완료됐는지 알려줘.', ['구름','표찰'], 'payment')
focus_probe('independent two requests remain ambiguous','구름 표찰 배포 완료 여부를 확인해줘, 메모에서 은빛 장비의 승인 여부도 확인해줘.', ambiguous=True)
focus_probe('post-attributive target with unknown action','별도로 승인된 구름 도색 3판 문서', ['구름','도색'])
focus_probe('negative post-attributive target','이번에는 승인받지 않은 구름 도색 수정판 문서', ['구름','도색'])
focus_probe('document noun does not replace target','구름 표찰 요금이 승인된 초안', ['구름','표찰','요금'])
probe('repeated action name retained','구름 교체 센서 전체의 교체를 완료했다.',['done'],query='구름 교체 센서 전체 교체를 완료한 자료')
probe('repeated action different subject excluded','구름 교체 센서는 보관했고 은빛 센서의 교체를 완료했다.',[],query='구름 교체 센서 전체 교체를 완료한 자료')
probe('reference object excluded','구름 표찰 배포를 참고한 은빛 장비 점검을 마쳤다는 교육지원팀의 완료 보고가 접수되었다.',[])
probe('new front actor factual report','교육지원팀은 구름 표찰 전체 배포를 마쳤다고 보고했다.',['done'],extent=['whole'],fit=['supported'])
probe('new rear actor factual report','구름 표찰 전체 배포를 마쳤다고 교육지원팀이 보고했다.',['done'])
probe('dated receipt with closed destination','구름 표찰 전체 배포를 마쳤다는 안전점검반의 완료 보고가 2026년 4월 9일자로 품질관리실에 도착했다.',['done'])
probe('recorded receipt','구름 표찰 전체 배포를 마쳤다는 보고가 수령된 것으로 기록되어 있었다.',['done'])
probe('factual recorded completion','구름 표찰 전체 배포를 끝냈다고 남아 있었다.',['done'])
for label,tail in [
    ('planned','교육지원팀의 완료 보고가 접수될 예정이다'),
    ('denied','교육지원팀의 완료 보고가 접수되지 않았다'),
    ('hypothetical','교육지원팀의 완료 보고가 접수되었다는 가정이다'),
    ('unverified','교육지원팀의 완료 보고가 접수되었다는 주장은 미확인이다'),
    ('comma-qualified','교육지원팀이 보고했다, 그러나 이는 가정이다'),
    ('whole actor modifier','가정한 교육지원팀의 완료 보고가 접수되었다'),
    ('concatenated unknown modifier','가정하니교육지원팀의 완료 보고가 접수되었다'),
    ('unsupported personal name','민수 담당자가 보고했다'),
]:
    probe('receipt/actor guard '+label,'구름 표찰 전체 배포를 마쳤다는 '+tail+'.',['uncertain'])
probe('front hypothetical actor','가정한 교육지원팀은 구름 표찰 전체 배포를 마쳤다고 보고했다.',['uncertain'])
probe('unverified leading report','확인되지 않은 보고에 따르면 구름 표찰 전체 배포를 마쳤다고 보고했다.',['uncertain'])
probe('partial report never proves whole','교육지원팀은 구름 표찰 열 개 중 앞 세 개의 배포를 마쳤다고 보고했다.',['done'],
      query='구름 표찰 열 개 전체 배포를 완료한 자료',extent=['part'],fit=['unknown'])
probe('whole report never proves requested part','구름 표찰 열 개 전체의 배포를 마쳤다는 교육지원팀의 완료 보고가 접수되었다.',['done'],
      query='구름 표찰 열 개 중 앞 세 개 배포를 완료한 자료',extent=['whole'],fit=['unknown'])
probe('negative completion direct','교육지원팀은 구름 표찰 전체 배포를 끝내지 않았다.',['not_done'],fit=['contradicted'])
probe('negative completion reported','구름 표찰 전체 배포를 끝내지 않았다고 교육지원팀이 보고했다.',['not_done'],fit=['contradicted'])
probe('negative completion hypothetical','가정한 교육지원팀은 구름 표찰 전체 배포를 끝내지 않았다.',['uncertain'])
probe('direct past action','교육지원팀은 구름 표찰을 정비했다.',['done'],query='구름 표찰 정비 완료 여부')
probe('direct past action hypothetical','만약 구름 표찰을 정비했다.',['uncertain'],query='구름 표찰 정비 완료 여부')
probe('refusal direct','안전점검반은 구름 표찰의 승인을 내주지 않았다.',['not_approved'],query='구름 표찰 승인 여부')
probe('refusal hypothetical','가정한 안전점검반은 구름 표찰의 승인을 내주지 않았다.',['uncertain'],query='구름 표찰 승인 여부')
probe('generic definition not new factual completion','구름 표찰 배포의 완료는 모든 표찰을 전달한다는 의미이다.',['uncertain'])

result={'passed':all(r['passed'] for r in rows),'probes':len(rows),'passed_probes':sum(r['passed'] for r in rows),
        'rows':rows,'new_holdout_content_read':False,'search_calls':0,'scoring_calls':0,
        'scope':'Declared grammar only; no claim of complete Korean or actual-world truth verification.'}
with (OUT/'independent-probes.json').open('x',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
source={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(protected_code_files())}
with (OUT/'source-after.json').open('x',encoding='utf-8') as f:
    json.dump({'captured_at_utc':datetime.now(timezone.utc).isoformat(),'source_sha256':source},f,ensure_ascii=False,indent=2)
print(json.dumps({'probes':len(rows),'passed':sum(r['passed'] for r in rows),
                  'failures':[dict(name=r['name'],states=[x['observed_state'] for x in r.get('result',{}).get('observations',[])],constraints=r.get('constraints')) for r in rows if not r['passed']]},ensure_ascii=False))
