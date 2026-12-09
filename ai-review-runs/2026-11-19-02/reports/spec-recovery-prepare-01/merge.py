"""Merge two independent partitions and bind them to the official recovery run."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent;PARENT=ROOT.parent/'2026-11-19-01'
PART2=ROOT/'reports/spec-recovery-part2-01';RUN=ROOT/'reports/recovery-01'
sys.path.insert(0,str(ROOT))
from closure_audit import review_semantics
def load(p):return json.loads(p.read_text('utf8'))
def lines(p):return [json.loads(x) for x in p.read_text('utf8').splitlines()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ref(p):return {'path':str(p.resolve()),'sha256':sha(p)}
def save(p,x):
    with p.open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=False,indent=2)
p1=load(OUT/'part1-judgments.json');p2=load(PART2/'part2-judgments.json');delivery=load(PART2/'part2-delivery.json')
assert sha(PART2/'part2-judgments.json')=='01733a90879e30aa268b24d12aab75cd703fe36385baf958d3bc662716d8e5cc'
assert sha(PART2/'part2-traces.json')=='55730b827e03905ee60c889c52d029c07fcf55939a851f400dab5f14d0288903'
assert sha(PART2/'part2-delivery.json')=='a90410f80fc1ca06953e2dfcc7c1f52d50dc6d74e4c3b36b9bafc049e954b99b'
for name,h in delivery['artifacts'].items():assert sha(PART2/name)==h,name
for name,h in p2['source_file_bindings'].items():assert sha(ROOT/name)==h,name
assert p1['independent_from_implementation'] and p2['independent_from_implementation'] and p2['bindings']=={}
assert [r['task_id'] for r in p1['rows']]==[f'BD{i:03}' for i in range(1,37)]
assert [r['task_id'] for r in p2['rows']]==[f'BD{i:03}' for i in range(37,73)]
manifest=load(RUN/'run-input-manifest.json');fm={r['path']:r for r in manifest['files']}
ic=load(OUT/'input-comparison.json')
assert ic['count']==43 and ic['all_same']
for entry in ic['files']:
    p=Path(entry['path']);name=p.relative_to(ROOT).as_posix()
    assert sha(p)==entry['sha256']==fm[name]['sha256'] and p.stat().st_size==fm[name]['bytes']
raw=lines(RUN/'paired-results.jsonl');formal={r['task_id']:r for r in raw};saved={r['id']:r for r in load(ROOT/'reports/implementation-23/recovery-dev.json')}
tasks={r['task_id']:r for r in load(ROOT/'recovery-dev/bundle/tasks.json')};focus={r['task_id']:r for r in load(ROOT/'recovery-dev/annotations/task-focus.json')['rows']}
assert len(formal)==72 and formal.keys()==saved.keys()==tasks.keys()
for tid,t in tasks.items():
    assert all(formal[tid][k]==v for k,v in t.items())
    assert formal[tid]['improved']['response']['data']==saved[tid]['data']
pub={tid:r['improved']['response']['data']['results'] for tid,r in formal.items()};conf={tid:r['improved']['response']['data'].get('conflicts',[]) for tid,r in formal.items()}
rows=p1['rows']+p2['rows'];bindings={n:sha(RUN/n) for n in ('run-input-manifest.json','paired-results.jsonl')}
diagnostics=load(PART2/'manual-query-constraint-findings.json')
semantic={'schema_version':1,'dataset':'recovery-dev','reviewer':'closure_spec_19 (BD001-BD036, integration) + fresh_qa_1902 (BD037-BD072)','independent_from_implementation':True,'bindings':bindings,
 'method':{'approach':'Independent direct source/evidence review in two non-overlapping36-task partitions; original source/annotations remain unchanged. Formal data was compared exactly with reviewed stage23 data before binding.','partitions':[{'reviewer':'closure_spec_19','tasks':'BD001-BD036','judgments':ref(OUT/'part1-judgments.json'),'traces':ref(OUT/'part1-traces.json'),'public_documents':63,'direct_citations':68,'nested_citations':38},{'reviewer':'fresh_qa_1902','tasks':'BD037-BD072','judgments':ref(PART2/'part2-judgments.json'),'traces':ref(PART2/'part2-traces.json'),'public_documents':53,'direct_citations':65,'nested_citations':49}],
 'input_identity':ref(OUT/'input-comparison.json'),'stage23_formal_identity':ref(OUT/'stage23-formal-link.json'),'direct_citations':133,'nested_citations':87,'conflict_citations':0,'support_standard':'Exact offsets and gold-document membership are only integrity checks. Each support decision uses the source assertion, requested roles, same work, scope, dates, modality and nested context.','scope_standard':'Question scope semantics and public facts are reviewed separately from retrieval. BD021 preserves part4/unknown-total/paint receipt scope but misses the answer; BD028 omits lexical 서식 from expression while all scope fields agree.','auxiliary_diagnostics':ref(PART2/'manual-query-constraint-findings.json'),'limitations':['One complete answerable miss remains: BD021; source answer exists and must not be relabeled uncertain or unanswerable.','Six separately stored candidate-explanation query-interpretation limitations remain. They are not fields in public response.data; observed public facts/evidence are supported. This does not prove causal irrelevance of those diagnostics to every possible future input.','Some additional valid answer documents are absent although the question has a correct public answer; this document-pair coverage is separate from task hit rates.','This is formal semantic evidence, not final specification/quality approval or completion of the user task.']},'rows':rows}
validation=review_semantics('recovery-dev',semantic,bindings,tasks,focus,pub,conf)
assert validation['covered_tasks']==72 and validation['covered_evidence']==133 and validation['covered_conflict_evidence']==0
assert validation['scope_correct']==validation['scope_total']==22
assert validation['explicit_filter_correct']==validation['explicit_filter_total']==12
assert validation['critical_state_correct']==35 and validation['critical_state_total']==36 and validation['unsupported_evidence_count']==0
dest=ROOT/'reports/semantic-recovery-01.json';save(dest,semantic)

legacy=load(PARENT/'reports/spec-holdout-01/positive-misses.json');oldsem=load(PARENT/'reports/semantic-holdout-01.json')
assert legacy['count']==50
recovery=[]
for old in legacy['rows']:
    tid=old['task_id'];now=pub[tid];recovery.append({'task_id':tid,'query':tasks[tid]['query'],'prior_category':old['category'],'source_answer_kind_unchanged':old['source_answer_kind'],'source_answer':old['source_answer'],'previous_analysis':{'file':str((PARENT/'reports/spec-holdout-01/positive-misses.json').resolve()),'task_id':tid},'current_public_docs':[r['doc_id'] for r in now],'recovered_question':bool(now),'current_source_support':'See exact task/doc/evidence-index independent judgments in semantic-recovery-01.json','remaining_miss_reason':'BC035 performed11/12 is explicit; separate11/13 report delivery-day linkage remains unrecovered. Source answerability unchanged.' if tid=='BD021' else None})
assert sum(r['recovered_question'] for r in recovery)==49 and [r['task_id'] for r in recovery if not r['recovered_question']]==['BD021']
oldbad=[]
for r in oldsem['rows']:
    for lane in ('results','conflicts'):
        for d in r.get(lane,[]):
            for e in d['evidence']:
                if not e['supported']:oldbad.append({'task_id':r['task_id'],'prior_lane':lane,'prior_doc':d['doc_id'],'prior_evidence_index':e['index'],'current_public_docs':[d['doc_id'] for d in pub[r['task_id']]],'current_conflicts':conf[r['task_id']],'current_support_reviewed':True})
assert len(oldbad)==11
missing=[{'task_id':tid,'doc_id':doc,'has_other_correct_public_answer':bool(pub[tid])} for tid,t in tasks.items() if t['answerability']=='answerable' for doc in t['accepted_document_ids'] if doc not in {r['doc_id'] for r in pub[tid]}]
save(OUT/'legacy-recovery.json',{'parent_failure':ref(PARENT/'reports/spec-holdout-01/positive-misses.json'),'parent_semantic':ref(PARENT/'reports/semantic-holdout-01.json'),'old50_question_misses':recovery,'recovered_questions':49,'remaining_question_miss':['BD021'],'prior11_unsupported_citations':oldbad,'current_unsupported_direct_citations':0,'accepted_document_pairs_absent_from_public':missing,'absent_pair_count':len(missing),'absent_pairs_on_otherwise_answered_tasks':sum(r['has_other_correct_public_answer'] for r in missing),'note':'11 old bad citations occurred in9 questions;50 misses were question-level. Missing additional gold document pairs are a different denominator and are not collapsed into public unsupported errors.'})
save(OUT/'merged-verification.json',{'review':ref(dest),'bindings':bindings,'pure_schema_validation':validation,'service_calls':0,'actual_audit_calls':0,'source_files_current_exact':43,'formal_stage23_data_exact':72,'public_document_pairs':sum(len(x) for x in pub.values()),'direct_citations':133,'nested_citations':87,'conflict_direct_citations':0,'legacy_recovered_questions':49,'remaining_question_miss':'BD021','missing_accepted_document_pairs':len(missing),'auxiliary_query_findings':len(diagnostics),'reviewers':['closure_spec_19','fresh_qa_1902']})
md=f'''# BD 개발 의미 전수 준비 및 정식 결과 연결

72문항의 공개116문서·직접133인용·중첩87인용을 두 독립 검토자가 분담하여 원문과 대조했다. 충돌 인용0, 부적합 지원0이다. 명시 범위22/22, 조건형 상태 질문12/12, 답 있는 상태 질문 핵심사실35/36을 확인했다. 이 문서는 의미 검토 기록이며 최종 후보·품질·새 평가 승인이 아니다.

closure_spec_19는 BC001–036 원문과 BD001–036의 실제 공개 근거를 직접 읽었다(63문서,68직접,38중첩). fresh_qa_1902는 BD037–072를 독립 판독했다(53문서,65직접,49중첩). 각자의 직접 판독 범위와 원판정 SHA는 semantic-recovery-01.json method 및 두 partition 파일에 있다. 통합자가 나머지36문항을 직접 재판독했다고 표시하지 않았다.

recovery 입력43파일은 부모 BC/BD holdout의 bundle/annotations와 실제 SHA가 같다. 정식 recovery-01 manifest가 현재43파일을 포함하며 입력 bytes와 일치한다. 검토한 stage21→stage23→정식 결과의72개 전체 improved response.data도 같다. 정확한 정식 manifest·paired SHA에 연결한 결과는 reports/semantic-recovery-01.json이다. schema만 검사하는 review_semantics 함수를 사용했으며 실제 감사 CLI나 검색을 다시 실행하지 않았다.

BD021은 정답BC035가 있는 미회수다. 실제 도료 영수증4장 정산일11/12와 기록·전달 맥락11/13을 따로 연결하지 못했으며 후보1이다. 모든 formal 후보 설명은 요청 part4/총수미상/장/도료를 보존하므로 scope=true와 핵심 답 미회수를 구별했다. 원문 불확실·무정답으로 바꾸지 않았다.

부모의50개 질문 미회수 중49개는 지원되는 공개 답을 회수했고 BD021만 남는다. 부모11개 부적합 인용(7개 공개+4개 충돌,9문항)은 현재 올바른 근거 또는 무정답 빈 결과로 대체됐다. 추가 정답 문서가 목록에 없는 쌍은 총{len(missing)}개이며 이 중{sum(r['has_other_correct_public_answer'] for r in missing)}쌍의 질문에는 다른 정답 공개가 있다. 문항 적중·문서쌍 완전성·인용 지원을 다른 분모로 기록했다.

비공개 paired.improved.candidate_explanations.<doc>.query_constraints에 남은6개 진단 한계(BD042/051/057/058/067/072)는 별도 보존했다. 공개 response.data에는 query_constraints가 없고 현재 반환값·인용은 원문에 맞는다. 그러나 내부 결정경로의 인과적 무영향이나 다른 입력에 대한 일반 정확성까지 입증한 것은 아니다. 이 한계를 지원오류0 결론으로 숨기지 않는다.

원본·정답·주석·원응답·서비스는 수정하지 않았다. 부모19-01에 쓰지 않았고 새 BE/BF 의미 자료는 열람하지 않았다. 두 분담자의 기계적 동일성/오프셋 검사와 직접 의미 판독 근거를 구분해 보존한다. 정식 실제감사는 총괄이 별도 실행한다.
'''
with (OUT/'review.md').open('x',encoding='utf8') as f:f.write(md)
save(OUT/'held-files.json',{'status':'HOLD','scope':'BD preparation/partition1/manual readings and formal semantic merge; final specification remains separate','files':[ref(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='held-files.json'],'merged_semantic':ref(dest)})
print(json.dumps({'semantic':ref(dest),'validation':validation,'missing_accepted_document_pairs':len(missing),'preparation_hold':ref(OUT/'held-files.json')},ensure_ascii=False))
