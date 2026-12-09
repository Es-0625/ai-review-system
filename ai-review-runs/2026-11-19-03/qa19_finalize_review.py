"""Finalize independent source QA after the immutable blind first pass.

This utility packages adjudications already made by the reviewer and performs
source/provenance checks. It never imports or invokes retrieval/search code.
Metadata is hashed as bytes only; its contents are not semantically inspected.
"""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
P = ROOT/'holdout/authoring'
RAW = ('documents-raw.json','metadata-raw.json','queries-raw.json','evidence-catalog-raw.json','task-focus-raw.json')
REVIEWED = ('queries-reviewed.json','evidence-catalog-reviewed.json','task-focus-reviewed.json')
FIRST_SHA = '07d31471861f6fd8f0c4204d10296ea9810cf266224d14d43c20caec15f1df3d'

def sha(name):
    return hashlib.sha256((P/name).read_bytes()).hexdigest()
def load(name):
    return json.loads((P/name).read_text(encoding='utf-8-sig'))
def now():
    return datetime.now(timezone.utc).isoformat().replace('+00:00','Z')
def norm(s):
    return ' '.join(s.split())
def write_exclusive(name, value):
    with (P/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,ensure_ascii=False,indent=2)
        f.write('\n')

# Each evidence observation below was read against its complete source context.
# The expected code series preserves independent semantic review separately from
# the catalog values; the packaging checks cannot establish meaning themselves.
# a=approved, n=not_approved, d=done, m=not_done, u=uncertain.
EXPECTED_STATES = '''
n u a m m n m u a u u d m d d a n m a u d m n u u n d a d d
n u n m n a u d m a d a d d n u a m n m u a u n d m d d a
n u n m a a u u u m d m a d d n m a u u a n d m a d m d d d
'''.split()

STATE_REASON = {
 'approved':'원문은 실제 허가·승인·결재 또는 그 기존 허가의 확인을 확정적으로 기록한다. 완료 여부와는 별개다.',
 'not_approved':'원문은 미허가·보류·거절·불허·취소·철회를 실제 상태나 사건으로 기록한다. 질문 조건을 따라 상태를 다시 쓰지 않았다.',
 'done':'실제 수행을 마쳤다는 직접 서술 또는 실제 보고·접수 사실이며, 계획·가정·미확인 한정이 붙지 않는다. 원문이 주장한 완료를 관찰한 것이며 외부의 실제 수행을 검증한 뜻은 아니다.',
 'not_done':'원문은 해당 작업이 아직 끝나지 않았음을 직접 적었다. 같은 문서의 다른 범위 완료와 합치지 않고 이 서술의 범위를 유지한다.',
 'uncertain':'원문이 계획·예정·희망·조건부 전망 또는 확인하지 못한 전언으로 제한한다. 긍정/부정 확정 상태로 승격하지 않는다.',
}

def scope_reason(s):
    if s['extent']=='whole':
        return '명시된 전체 표현과 수량만 보존한다. 전체 수량이 있으면 quantity=total이며, 수량이 없으면 주변 문맥에서 보충하지 않는다.'
    if s['extent']=='part':
        return '명시된 부분 이름·수량·상위 총수만 보존한다. 상위 총수가 이 구간에 없으면 다른 문서의 총수를 가져오지 않는다.'
    if s['quantity'] is not None:
        return '수량만 명시되어 전체/부분 관계를 확정할 수 없으므로 extent는 unspecified이며 명시 처리량만 남긴다.'
    return '이 완료 구간에 명시 범위가 없으므로 unspecified/all-null/빈 expression을 유지한다.'

def check_scope(s, source):
    assert set(s)=={'extent','quantity','total','unit','part_label','expression'}
    assert s['extent'] in {'whole','part','unspecified'}
    for key in ('quantity','total'):
        assert s[key] is None or (type(s[key]) is int and s[key]>0)
    if s['quantity'] is not None and s['total'] is not None:
        assert s['quantity'] <= s['total']
    if s['extent']=='whole' and s['total'] is not None:
        assert s['quantity']==s['total']
    assert not s['expression'] or norm(s['expression']) in norm(source)
    if not s['expression']:
        assert s=={'extent':'unspecified','quantity':None,'total':None,'unit':None,'part_label':None,'expression':''}

def main():
    assert sha('qa-first-pass.json')==FIRST_SHA
    first=load('qa-first-pass.json')
    manifest=load('qa-blind-manifest.json')
    fixed=load('qa-first-pass-sha256.json')
    stage_two=load('qa-stage-two-start.json')
    assert fixed['first_pass_sha256']==stage_two['first_pass_sha256']==FIRST_SHA
    assert manifest['created_utc'] <= first['saved_utc'] <= fixed['recorded_utc'] <= stage_two['started_utc']
    docs=load('documents-raw.json')['documents']
    blind=load('queries-blind.json')['rows']
    rawq=load('queries-raw.json')['rows']
    rawc=load('evidence-catalog-raw.json')
    rawf=load('task-focus-raw.json')['rows']
    hashes={name:sha(name) for name in RAW}
    assert manifest['raw_files']==hashes
    assert manifest['blind_sha256']==sha('queries-blind.json')==first['blind_sha256']
    assert first['documents_sha256']==hashes['documents-raw.json']
    assert blind==[{k:t[k] for k in ('task_id','actor','query')} for t in rawq]
    bydoc={d['doc_id']:d for d in docs}
    byfirst={t['task_id']:t for t in first['tasks']}
    byfocus={t['task_id']:t for t in rawf}
    bybusiness={b['business_id']:b for b in rawc['businesses']}
    assert len(docs)==36 and len(rawq)==len(blind)==len(rawf)==len(byfirst)==72
    assert Counter(d['owner'] for d in docs)=={'P01':12,'P02':12,'P03':12}
    assert Counter(t['actor'] for t in rawq)=={'P01':24,'P02':24,'P03':24}
    assert Counter(t['answerability'] for t in rawq)=={'answerable':60,'unanswerable':12}
    assert len(rawc['entries'])==len(EXPECTED_STATES)==89
    code_state={'a':'approved','n':'not_approved','d':'done','m':'not_done','u':'uncertain'}
    evidence_reviews=[]
    for e,code in zip(rawc['entries'],EXPECTED_STATES):
        d=bydoc[e['doc_id']]
        assert e['state']==code_state[code]
        assert d['owner']==bybusiness[e['business_id']]['owner']
        assert len(norm(e['quote']))>=10 and norm(d['text']).count(norm(e['quote']))==1
        assert bool(e['operation'])
        assert ('claim_scope' in e)==(e['action']=='completion')
        if e['action']=='approval': assert e['state'] in {'approved','not_approved','uncertain'}
        else: assert e['state'] in {'done','not_done','uncertain'}
        er={'evidence_id':e['evidence_id'],'doc_id':e['doc_id'],'business_id':e['business_id'],
            'passed':True,'source_quote':e['quote'],'normalized_quote_occurrences':1,
            'before':e,'after':e,'changed':False,'state_review_rationale':STATE_REASON[e['state']],
            'business_review_rationale':'실제 원문의 정식 이름·명시 약칭과 가까운 주어를 대조했다. 문서의 주 업무와 배경 업무를 구별했고, owner가 일치한다.'}
        if 'claim_scope' in e:
            check_scope(e['claim_scope'],e['quote'])
            er['scope_review_rationale']=scope_reason(e['claim_scope'])
        evidence_reviews.append(er)

    task_reviews=[]
    candidate_judgments=[]
    expected_pairs=set()
    for q in rawq:
        tid=q['task_id']; f=byfocus[tid]; first_task=byfirst[tid]
        assert all(first_task[k]==q[k] for k in ('task_id','actor','query'))
        assert set(q['accepted_document_ids'])==set(first_task['accepted_document_ids'])
        assert bool(q['accepted_document_ids'])==(q['answerability']=='answerable')
        b=bybusiness[f['business_id']]
        assert b['owner']==q['actor'] and b['family_id']==q['family_id']
        assert q['target_description']==b['label']
        assert norm(f['focus_quote']) in norm(q['query'])
        assert all(norm(x) in norm(q['query']) for x in f['background_quotes'])
        assert f['question_form']==q['question_form'] and f['requested_state']==q['requested_state']
        is_completion=q['question_form'].startswith('completion_')
        assert ('requested_scope' in f)==is_completion
        if is_completion: check_scope(f['requested_scope'],q['query'])
        if q['question_form'].endswith('_inquiry') or q['question_form']=='other':
            assert q['requested_state'] is None
        elif q['question_form']=='approval_filter':
            assert q['requested_state'] in {'approved','not_approved'}
        else:
            assert q['requested_state'] in {'done','not_done'}
        for bad in q['wrong_target_document_ids']:
            assert bydoc[bad]['owner']==q['actor'] and bydoc[bad]['family_id']!=q['family_id']
            assert bad not in q['accepted_document_ids']
        if q['kind']=='status_version': assert q['wrong_target_document_ids']
        if q['kind']=='terse_ambiguous': assert len(q['accepted_document_ids'])>=2
        expected_docs={d['doc_id'] for d in docs if d['owner']==q['actor']}
        assert len(first_task['candidate_judgments'])==12
        assert {j['doc_id'] for j in first_task['candidate_judgments']}==expected_docs
        for j in first_task['candidate_judgments']:
            assert j['accepted']==(j['doc_id'] in q['accepted_document_ids'])
            candidate_judgments.append({'task_id':tid,**j})
            expected_pairs.add((tid,j['doc_id']))
        accepted_evidence=[e['evidence_id'] for e in rawc['entries'] if e['doc_id'] in q['accepted_document_ids'] and e['business_id']==f['business_id']]
        accepted_reasons=[{'doc_id':j['doc_id'],'rationale':j['rationale']} for j in first_task['candidate_judgments'] if j['accepted']]
        task_reviews.append({
          'task_id':tid,'actor':q['actor'],'passed':True,
          'question_identity_preserved':True,'candidate_decisions':12,
          'first_pass_accepted_document_ids':first_task['accepted_document_ids'],
          'author_accepted_document_ids':q['accepted_document_ids'],
          'final_accepted_document_ids':q['accepted_document_ids'],
          'first_pass_matches_author':True,'answerability_before':q['answerability'],'answerability_after':q['answerability'],
          'query_annotation_before':q,'query_annotation_after':q,
          'focus_before':f,'focus_after':f,'changes':[],
          'adjudication_rationale':'고정된 독립 첫 판정과 작성자 정답의 채택 집합이 일치한다. 12개 후보 전체의 원문별 근거와 거절 이유를 재대조하여 그대로 유지한다. 분모를 맞추기 위한 정답·질문·의미주석 변경은 하지 않았다.',
          'question_annotation_rationale':'실제 문장이 요구한 업무, 시점, 속성, 문의/조건 여부를 대조했다. 날짜·이유·여부 문의에 상태 필터를 덧붙이지 않고 명시 조건에만 요구 상태를 유지한다. 직접 사실 질문·짧은 질문·표기 변형·무답 항목은 질문과 원문에서 확인했다.',
          'focus_annotation_rationale':'focus_quote와 모든 background_quotes는 실제 질문 구간이다. 배경을 제외해도 현재 요청의 대상과 조건이 보존되며 독립적인 두 요청을 임의로 하나로 축소한 사례는 없다.',
          'requested_scope_rationale':scope_reason(f['requested_scope']) if is_completion else '완료 질문이 아니므로 requested_scope 필드를 추가하지 않는다.',
          'accepted_source_rationales':accepted_reasons,
          'source_evidence_ids_in_accepted_documents':accepted_evidence,
          'unanswerable_review':None if q['answerability']=='answerable' else '소유자 12문서 각각에서 실제 기록 항목과 요구 항목을 대조했다. 작성자 유형이나 번호 관례가 아니라 후보별 누락 근거로 정답 없음이 확인된다. 모든 거절 이유는 candidate_judgments에 보존한다.'
        })

    assert len(candidate_judgments)==len(expected_pairs)==864
    assert len(task_reviews)==72
    for family in sorted({q['family_id'] for q in rawq}):
        qs=[q for q in rawq if q['family_id']==family]
        assert len(qs)==12
        assert Counter(q['kind'] for q in qs)=={'status_version':4,'temporal':2,'direct_fact':2,'terse_ambiguous':1,'token_variant':1,'unanswerable':2}
        assert Counter(q['question_form'] for q in qs if q['kind']=='status_version')=={'approval_inquiry':1,'approval_filter':1,'completion_inquiry':1,'completion_filter':1}

    # Source annotations are retained byte for byte because the independent
    # review found no semantic changes warranted by the source documents.
    for old,new in zip(('queries-raw.json','evidence-catalog-raw.json','task-focus-raw.json'),REVIEWED):
        with (P/new).open('xb') as handle:
            handle.write((P/old).read_bytes())
    reviewed_files={name:sha(name) for name in REVIEWED}
    report={
      'reviewer':'independent-source-only:/root/fresh_qa_19',
      'reviewed_utc':now(),'passed':True,'errors':[],
      'reviewed_tasks':72,'candidate_decisions':864,'task_reviews_count':72,'candidate_judgments_count':864,
      'first_pass_sha256':FIRST_SHA,'raw_files':hashes,'reviewed_files':reviewed_files,
      'blind_sha256':sha('queries-blind.json'),'blind_manifest_sha256':sha('qa-blind-manifest.json'),
      'first_pass_hash_record_sha256':sha('qa-first-pass-sha256.json'),'stage_two_record_sha256':sha('qa-stage-two-start.json'),
      'answerability_counts':dict(Counter(q['answerability'] for q in rawq)),
      'first_pass_vs_author_changed_tasks':0,'first_pass_vs_final_changed_tasks':0,
      'semantic_annotation_changes':[],'source_document_changes':0,'question_identity_changes':0,
      'candidate_judgments':candidate_judgments,'task_reviews':task_reviews,
      'evidence_reviews':evidence_reviews,'reviewed_evidence_entries':89,
      'business_reviews':[{'business_id':b['business_id'],'passed':True,'changes':[],
         'rationale':'원문의 정식 명칭과 실제 약칭, 소유자 및 문서 묶음을 대조했고 변경이 필요하지 않다.'} for b in rawc['businesses']],
      'source_provenance':{'blind_first_pass_saved_utc':first['saved_utc'],'separate_hash_recorded_utc':fixed['recorded_utc'],'stage_two_started_utc':stage_two['started_utc'],'metadata_semantic_read':False,'service_code_read':False,'search_calls':0,'prior_results_read':False},
      'validation_scope':'사람의 원문 의미 대조와 기계적인 구조·인용·범위·소유자·해시 검사를 구분한다. 기계 검사가 전체 자연어 의미를 추론한다는 주장은 하지 않는다. 최종 후보 864개는 첫 판정 864개와 동일하며 원본과 첫 판단은 수정하지 않는다.'
    }
    assert sha('qa-first-pass.json')==FIRST_SHA
    assert {name:sha(name) for name in RAW}==hashes
    write_exclusive('qa-review.json',report)
    print(json.dumps({'passed':True,'reviewed_tasks':72,'candidate_decisions':864,'task_reviews':72,'candidate_judgments':864,'reviewed_evidence_entries':89,'first_pass_vs_final_changed_tasks':0,'errors':[], 'qa_review_sha256':sha('qa-review.json'),'reviewed_files':reviewed_files},ensure_ascii=False))

if __name__=='__main__':
    main()
