"""Independent post-fix probes; no held-out content or search requests."""
from datetime import datetime,timezone
import hashlib,importlib,importlib.util,json,shutil,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text(encoding='utf8'))
protected=[*sorted((ROOT/'service/doc_service').glob('*.py')),*sorted((ROOT/'tests').glob('*.py')),
           *[ROOT/n for n in ('metrics.py','run_comparison.py','evidence_validation.py','scope_validation.py',
               'PLAN.md','EVIDENCE-CONTRACT.md','AUTHORING-CONTRACT.md','build_holdout.py','seal_inputs.py','run_search_tests.py','preflight_inputs.py')]]
hashes={p.relative_to(ROOT).as_posix():sha(p) for p in protected}
with (OUT/'source-hashes.json').open('x',encoding='utf8') as f:json.dump(hashes,f,indent=2)
for path in protected:
    dest=OUT/'code-snapshot'/path.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest)
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(OUT/'code-snapshot/service'))
from doc_service.search_intent import explain
from doc_service.completion_scope import extract_scope
from evidence_validation import audit_evidence
def observe(q,text):return explain(q,{'text':text,'metadata':{'title':'','category':'','tags':[]}})
Q='은하 표찰 대조를 완료한 문서';D='은하 표찰 대조를 별표라고 부른다. '
checks=[]
def add(name,q,text,expected):
    value=observe(q,text);obs=value['target_evidence']['observations']
    states={o['observed_state'] for o in obs}
    passed=(not obs if expected=='no_observation' else states=={expected})
    checks.append({'name':name,'query':q,'source':text,'expected':expected,'passed':passed,'actual':value})

for name,sentence in [
    ('B1_reference','달빛 목록은 별표를 참고해 대조를 마쳤다.'),
    ('B1_relative','별표를 관리하는 달빛 목록 대조를 완료했다.'),
    ('B1_reference_only','별표를 참고하여 대조를 마쳤다.'),
    ('B1_new_subject_with_same_action','별표를 인용하는 달빛 목록 대조를 끝냈다.'),
    ('B1_new_action','별표 검수를 완료했다.')]:add(name,Q,D+sentence,'no_observation')
add('alias_positive',Q,D+'별표는 열 묶음 전부의 대조를 마쳤다.','done')
add('alias_absent',Q,'은하 표찰 대조 관련 문서다. 별표를 완료했다.','no_observation')
add('alias_collision',Q,D+'달빛 목록 대조를 별표라고 부른다. 별표를 완료했다.','no_observation')
for separator in [', ','， ',' / ',' · ','; ',' 또는 ',' 및 ',' 혹은 ']:
    add('B2_enumeration_'+separator,Q,'은하 표찰'+separator+'달빛 목록 대조는 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.','no_observation')
for phrase in ['은하 표찰을 참고한 달빛 목록','은하 표찰을 관리하는 달빛 목록','은하 표찰을 인용한 달빛 목록']:
    add('adjacent_reference_antecedent_'+phrase,Q,phrase+' 대조는 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.','no_observation')
for name,question,text in [
    ('direct_subject',Q,'은하 표찰 대조는 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.'),
    ('direct_negative',Q,'은하 표찰 대조는 열 묶음을 다룬다. 앞 세 묶음의 대조는 완료하지 않았다.'),
    ('explicit_ownership','은하봉투 대조를 완료한 기록','은하봉투의 표기 기준은 보관 목록과 같다. 앞 세 묶음의 대조를 완료했다.'),
    ('counted_genitive','표본 목록 작성을 완료한 기록','표본 스무 점 모두의 입도 목록 작성을 끝냈다. 하류 열두 점의 목록 작성을 완료했다.'),
    ('canonical_alias_reverse','별표를 완료한 기록',D+'은하 표찰 대조를 완료했다.'),
    ('dated_alias',Q,D+'2026년 7월 3일 별표를 전부 완료했다.')]:
    add('positive_control_'+name,question,text,'not_done' if name=='direct_negative' else 'done')
for index,sentence in enumerate([
    '은하 표찰 대조는 열 묶음을 다루며 달빛 목록 대조는 다섯 묶음을 다룬다.',
    '은하 표찰 대조는 열 묶음을 다룬다고 적혔고 달빛 목록 대조는 다섯 묶음을 다룬다.',
    '은하 표찰 대조는 열 묶음을 다루고, 달빛 목록 대조는 다섯 묶음을 다룬다.',
    '은하 표찰 대조는 열 묶음을 다루며 달빛 목록은 다섯 묶음을 다룬다.',
    '은하 표찰 대조를 참고하며 달빛 목록은 다섯 묶음을 다룬다.'
]):
    add('B7_complete_donor_subject_'+str(index),Q,sentence+' 앞 세 묶음의 대조를 완료했다.','no_observation')
for head in ['비교 대상인 달빛 목록','경쟁 업무인 달빛 목록','부속 문서인 달빛 목록']:
    add('B8_possessive_new_head_'+head,Q,'은하 표찰의 '+head+'은 열 묶음을 다룬다. 앞 세 묶음을 대조 완료했다.','no_observation')
for index,text in enumerate([
    '표본 열 묶음 모두의 입도 목록의 비교 대상인 달빛 대조는 다섯 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.',
    '표본 열 묶음 모두의 비교 대상인 달빛 목록 작성은 이어진다. 앞 세 묶음의 목록 작성을 완료했다.'
]):add('B8_counted_new_head_'+str(index),'표본 목록을 완료한 문서',text,'no_observation')
for head in ['기관 채택안','제작계획','편성안','표기 기준']:
    add('finite_property_positive_'+head,Q,'은하 표찰의 '+head+'은 승인되지 않았다. 앞 세 묶음의 대조를 완료했다.','done')
for head in ['달빛 목록','비교 대상','별도 문서']:
    add('finite_property_reject_'+head,Q,'은하 표찰의 '+head+'은 열 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.','no_observation')
def add_carry(name,question,text,quantities):
    value=observe(question,text);found=value['target_evidence']['observations']
    good=[i['claim_scope']['quantity'] for i in found]==quantities and all(i['observed_state']=='done' for i in found)
    checks.append({'name':name,'query':question,'source':text,'expected_quantities':quantities,'passed':good,'actual':value})
donor='은하 표찰 대조는 열 묶음을 다룬다. '
tail=' 뒤 두 묶음의 대조를 완료했다.'
for name,middle in [
    ('new_action_and_subject','앞 세 묶음의 대조를 완료했고 달빛 목록 대조는 다섯 묶음을 다룬다.'),
    ('new_subject_only','앞 세 묶음의 대조를 완료했고 달빛 목록은 다섯 묶음을 다룬다.'),
    ('new_subject_comma','앞 세 묶음의 대조를 완료했다, 달빛 목록은 다섯 묶음을 다룬다.'),
    ('excluded_other_completion','앞 세 묶음의 대조를 완료했고 달빛 목록 다섯 묶음의 대조도 완료했다.')]:
    add_carry('B9_carry_'+name,Q,donor+middle+tail,[3])
safe=donor+'앞 세 묶음의 대조를 완료했다.'+tail
add_carry('B9_two_safe_carries',Q,safe,[3,2])
add_carry('B9_depth_limit',Q,safe+' 나머지 한 묶음의 대조를 완료했다.',[3,2])
add_carry('B9_separate_new_subject',Q,donor+'앞 세 묶음의 대조를 완료했다. 달빛 목록 대조는 다섯 묶음을 다룬다.'+tail,[3])
add_carry('B9_intervening_unrelated',Q,donor+'앞 세 묶음의 대조를 완료했다. 담당자는 휴가 일정을 공지했다.'+tail,[3])
add_carry('B9_direct_local_fact',Q,'은하 표찰 대조는 앞 세 묶음을 완료했고 달빛 목록 대조는 다섯 묶음을 다룬다.'+tail,[3])
for question in [Q,'별표 대조를 완료한 문서']:
    add_carry('B9_alias_local_fact_'+question,question,D+'별표는 앞 세 묶음의 대조를 완료했고 달빛 목록 대조는 다섯 묶음을 다룬다.'+tail,[3])
for particle in ['도','만']:
    add('B11_initial_alternate_subject_'+particle,Q,'은하 표찰 대조는 열 묶음을 다루며 달빛 목록'+particle+' 다섯 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.','no_observation')
    add_carry('B11_carried_alternate_subject_'+particle,Q,donor+'앞 세 묶음의 대조를 완료했고 달빛 목록'+particle+' 다섯 묶음을 다룬다.'+tail,[3])
    add_carry('B11_single_subject_particle_'+particle,Q,'은하 표찰 대조'+particle+' 열 묶음을 다룬다. 앞 세 묶음의 대조를 완료했다.',[3])
for ending in ['다루겠더라','다룬다고만 하더라','다룬다면서 정리를 이어간다']:
    add('B11_unknown_inventory_tail_'+ending,Q,'은하 표찰 대조는 열 묶음을 '+ending+'. 앞 세 묶음의 대조를 완료했다.','no_observation')
add_carry('B11_unparsed_local_state_tail',Q,'은하 표찰 대조는 앞 세 묶음을 완료했다, 보관용으로 남겨두곤 했다.'+tail,[3])
add('B11_old_unparsed_positive_control_now_unresolved','표본 목록 작성을 완료한 기록','표본 스무 점 모두의 입도 목록 작성은 순서를 정했다. 하류 열두 점의 목록 작성을 완료했다.','no_observation')
for tail in ['보고했다 치자','보고했다 하더라도 사실이 아니다','기록이 있으나 확인되지 않았다',
             '적혀 있다 해도 믿을 수 없다','보고했다, 그러나 사실이 아니다','기록이 있다, 사실 여부는 미확인이다',
             '보고했다고 가정하면 된다','적혀 있지 않다','보고할 예정이다']:
    add('B3_negative_'+tail,Q,'은하 표찰 대조를 마쳤다고 '+tail+'.','uncertain')
for tail in ['보고했다','적혀 있다','기록이 있다','내용이다','기록되어 있다','전달했다','확인했다']:
    add('B3_positive_'+tail,Q,'은하 표찰 대조를 마쳤다고 '+tail+'.','done')

numeric=[]
for label in ['하류','젖은씨 구역','a구역','첫','앞쪽','젖은 표본','가운데 단']:
    text='열 묶음 중 '+label+' 세 묶음';s=extract_scope(text)
    numeric.append({'name':'B5_valid_named_total_'+label,'text':text,'scope':s,
                    'passed':(s['extent'],s['quantity'],s['total'],s['unit'],s['part_label'])==('part',3,10,'묶음',label)})
for text in ['세 묶음 중 하류 네 묶음','열 칸 중 하류 여덟 권','세 개 중 a구역 네 개',
             '열 묶음 중 위치불명 세 묶음 전부','열 묶음 중 앞 세 묶음 또는 네 묶음',
             '1,000묶음 모두','2.5권 전부','-3칸 모두','0종 전체','한~세 구간 전부']:
    s=extract_scope(text);value=observe('은하 표찰 대조에서 '+text+'을 완료한 문서','은하 표찰 대조는 '+text+'을 완료했다.')
    fits=[i['fit']['status'] for i in value['target_evidence']['observations']]
    good=s['extent']=='unspecified' and bool(s['expression']) and all(s[k] is None for k in ['quantity','total','unit','part_label'])
    numeric.append({'name':'B5_invalid_'+text,'text':text,'scope':s,'fits':fits,'passed':good and bool(fits) and set(fits)=={'unknown'}})

docs={d['doc_id']:d for d in read(ROOT/'dev/bundle/assets/documents.json')}
tasks={t['task_id']:t for t in read(ROOT/'dev/bundle/tasks.json')}
catalog=read(ROOT/'dev/annotations/evidence-catalog.json')
focus={f['task_id']:f for f in read(ROOT/'dev/annotations/task-focus.json')['rows']}
texts={k:v['expected_text'] for k,v in docs.items()};dev=[]
for task_id,doc_id,expected in [('AB004','AA006',['HE027','HE028']),('AB018','AA012',['HE060']),('AB041','AA020',['HE096','HE097'])]:
    value=observe(tasks[task_id]['query'],texts[doc_id]);audit=audit_evidence(tasks[task_id],{doc_id:value},catalog,texts,focus[task_id])
    used=audit['used_evidence'];ids=[x['matched_evidence_ids'] for x in used]
    good=sorted([x for group in ids for x in group])==sorted(expected)
    good=good and all(x['claim_scope_check']['status']=='matched' and x['polarity']['status']=='matched' for x in used)
    normalized=' '.join(texts[doc_id].split())
    good=good and all(' '.join(o['clause'].split()) in normalized and ('context_quote' not in o or ' '.join(o['context_quote'].split()) in normalized)
                      for o in value['target_evidence']['observations'])
    if task_id=='AB041':
        good=good and [o['claim_scope']['quantity'] for o in value['target_evidence']['observations']]==[20,12]
        good=good and not any(o['claim_scope']['part_label']=='상류' for o in value['target_evidence']['observations'])
    dev.append({'task_id':task_id,'doc_id':doc_id,'expected_ids':expected,'passed':good,'explanation':value,'audit':audit})

stable=all(sha(ROOT/k)==v for k,v in hashes.items())
result={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'checks':checks,'numeric':numeric,'dev':dev,
        'code_unchanged_during_probe':stable,'holdout_content_reads':0,'search_dispatch_calls':0}
with (OUT/'probe-results.json').open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
summary={'checks':len(checks),'numeric':len(numeric),'dev':len(dev),'failures':[x['name'] for x in checks+numeric if not x['passed']],
         'dev_failures':[x['task_id'] for x in dev if not x['passed']],'code_unchanged':stable}
print(json.dumps(summary,ensure_ascii=False))
for x in checks:
    if not x['passed']:print(x['name'],x['source'],[(o['observed_state'],o['scope']['reason']) for o in x['actual']['target_evidence']['observations']])
