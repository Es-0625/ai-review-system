"""Preserve scoped preflight and saved-only semantic review explanations."""
from datetime import datetime,timezone
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PARENT=ROOT.parent/'2026-11-18-09'
sys.path.insert(0,str(ROOT))
from closure_artifacts import load,rows,sha,write

def md(path,value):
    with path.open('x',encoding='utf8') as f:f.write(value)

def walk(value):
    if isinstance(value,dict):
        yield value
        for sub in value.values():yield from walk(sub)
    elif isinstance(value,list):
        for sub in value:yield from walk(sub)

def main():
    now=datetime.now(timezone.utc).isoformat()
    oldheld={r['path']:r['sha256'] for r in load(ROOT/'reports/implementation-19/held-files.json')}
    held=load(ROOT/'reports/implementation-22/held-files.json')
    changes=[{'path':r['path'],'before_sha256':oldheld[r['path']],'after_sha256':r['sha256']} for r in held if oldheld[r['path']]!=r['sha256']]
    assert len(changes)==2
    assert all(sha(ROOT/r['path'])==r['sha256'] for r in held)
    preflight=ROOT/'reports/spec-service-preflight-03'
    recheck=load(preflight/'recheck-result.json')
    assert recheck['passed'] and recheck['source_unchanged'] and len(recheck['rows'])==6
    pre={'created_utc':now,'reviewer':'closure_spec_19','independent_from_implementation':True,'passed':True,
         'known_blockers':[],'scope':'Stage22 S4b/direct-operation/date binding preflight only; not final whole-source approval.',
         'changed_source_hashes':changes,'held_files':held,
         'actual_check':{'path':'reports/spec-service-preflight-03/recheck-result.json','sha256':sha(preflight/'recheck-result.json'),
                         'normal_dispatch_searches':6,'passed':6,'failed':0},
         'resolved_original_case':'suboperation_not_parent_completion',
         'source_cause_resolution':'Fact.operation records the actually completed operation; select_state, foreign_evidence and date-role selection reject a requested parent operation mismatch.',
         'old_failure_preserved':'reports/spec-service-preflight-02/recheck-result.json',
         'limits':['Six changed-boundary controls, not an exhaustive new language benchmark.',
                   'Normal service search dispatch and production index rebuild on synthetic ready documents; PDF ingestion not retested here.',
                   'Earlier 15 controls retained from independent stage19 recheck; they were not broadly rerun without a changed boundary.',
                   'Fresh holdout authoring/bundle semantics not read; service and tests not modified.']}
    write(preflight/'review.json',pre)
    md(preflight/'review.md',f'''# Stage22 독립 서비스 사전 재검토

passed: true. known_blockers: []. 이번 판정은 S4b와 변경된 동작·날짜 연결의 사전 검토이며, 전체 소스 최종 명세 승인이 아니다.

원문 `가람 정원 안내판 교체의 안내판 부착을 마쳤다.`는 같은 업무 안의 부착만 완료했다고 말한다. 교체 전체 완료를 추론할 근거가 없다. stage19의 원 실패와 부모09 대조는 기존 보고서에 보존되어 있다.

stage22는 원문 완료 동작을 Fact.operation으로 보존하고 상태·기존 근거 재사용·수행 날짜 선택에서 요청 동작과 대조한다. 부착의 정상 완료/날짜는 회수하고, 교체 완료/날짜로 전이하는 출력은 보류했다. 교체 자체의 직접 완료 양성 및 부착 미완료의 부모 전이 음성도 통과했다. 실제 Service.dispatch 6/6, 소스 변경 없음. 원응답과 코드 해시는 recheck-result.json(sha256 {sha(preflight/'recheck-result.json')})에 있다.

변경은 stage19 대비 source_facts.py와 test_request_facts.py 두 파일이다. 각 전후 해시는 review.json에 보존했다. 이전 독립 15대조의 해결 판정은 spec-service-preflight-02에 유지하며, 관련 없는 통과 영역을 반복 실행하지 않았다. 합성 ready 문서의 실제 검색 경로 검사로 PDF 추출·모든 한국어 동작 관계의 정확성을 주장하지 않는다. 새 holdout 의미 자료는 읽지 않았다.
''')
    formal={r['task_id']:r for r in rows(ROOT/'reports/expanded-01/paired-results.jsonl')}
    old={r['task_id']:r for r in rows(PARENT/'reports/holdout-01/paired-results.jsonl')}
    docs={r['doc_id']:r for r in load(ROOT/'expanded-dev/bundle/assets/documents.json')}
    corrections={
      'BB025':'원문에 명시된 북문 줄4개/전체8개 부분 범위를 이전 unspecified/all-null에서 part/4/8/개/북문 줄로 보존한다. 실제 수행일9월8일과 일지9월9일을 구별한다.',
      'BB041':'이날의 선행 사건9월6일을 date_context로 연결하여 결정일9/6을 반환한다. 이전 memo9/7을 결정일로 쓴 값을 수정했으며 최초 허가9/2와 재허가도 구별한다.',
      'BB063':'최초 허가를 묻는 요청에 이전 BA028 재허가를 제거하고 BA026의10월2일 최초 교체 허가만 공개한다. 별도 야간 조명 불허와도 구별한다.'}
    proof=[]
    for tid,note in corrections.items():
        before=old[tid]['improved']['response']['data']['results']
        after=formal[tid]['improved']['response']['data']['results']
        proof.append({'task_id':tid,'passed':True,'reason':note,'parent_public_results':before,'formal_public_results':after,
                      'unchanged_source_texts':{r['doc_id']:docs[r['doc_id']]['expected_text'] for r in before+after}})
    write(HERE/'bb-three-original-errors.json',{'created_utc':now,'passed':True,'known_blockers':[],
        'parent_paired_sha256':sha(PARENT/'reports/holdout-01/paired-results.jsonl'),
        'formal_paired_sha256':sha(ROOT/'reports/expanded-01/paired-results.jsonl'),'rows':proof})
    path=ROOT/'reports/saved-diagnostics-expanded-dev-01.json'
    diagnostic=load(path)
    ref=next(r for r in diagnostic['state_reference_recall']['details'] if r['task_id']=='BB037')
    detail=next(x for x in walk(diagnostic['evidence_diagnostics']) if x.get('task_id')=='BB037' and 'used_evidence' in x)
    match=next(x for x in detail['used_evidence'] if 'EC058' in x.get('matched_evidence_ids',[]))
    explanation=formal['BB037']['improved']['candidate_explanations']['BA021']
    catalog=next(r for r in load(ROOT/'expanded-dev/annotations/evidence-catalog.json')['entries'] if r['evidence_id']=='EC058')
    e=formal['BB037']['improved']['response']['data']['results'][0]['evidence'][0]
    assert e['state']==catalog['state']=='not_approved' and e['disposition']=='revoked'
    assert match['polarity']['status']=='mismatched'
    mismatch={'task_id':'BB037','passed_public_semantics':True,'reference':catalog,
        'public_evidence':e,'source_text':docs['BA021']['expected_text'],
        'original_diagnostic_path':str(path),'original_diagnostic_sha256':sha(path),
        'original_reference_summary':{k:v for k,v in diagnostic['state_reference_recall'].items() if k!='details'},
        'original_task_summary':ref,'original_matched_clause_diagnostic':match,
        'actual_candidate_explanation':explanation,
        'reason':'The original legacy observation labels the same asserted revocation uncertain/no_asserted_state_predicate, while source-event ranking and requirement_fit report not_approved/supported. The limited diagnostic merges these declarations and therefore retains 25 recalled/24 state-matched. Public evidence itself is correct, not source uncertainty.',
        'limits':'Diagnostic counts and annotations are not changed. Public unsupported count0 does not imply complete or internally consistent legacy observations.'}
    write(HERE/'bb037-diagnostic-boundary.json',mismatch)
    misses=[]
    for dataset,run in [('current-dev','development-01'),('promoted-dev','promoted-01')]:
        tasks={r['task_id']:r for r in load(ROOT/dataset/'bundle/tasks.json')}
        d={r['doc_id']:r for r in load(ROOT/dataset/'bundle/assets/documents.json')}
        for pair in rows(ROOT/'reports'/run/'paired-results.jsonl'):
            tid=pair['task_id'];task=tasks[tid]
            if task['answerability']=='answerable' and not pair['improved']['response']['data']['results']:
                misses.append({'dataset':dataset,'task_id':tid,'query':task['query'],'status':'answerable_but_not_publicly_recovered',
                    'public_data':pair['improved']['response']['data'],
                    'gold_source_texts':{did:d[did]['expected_text'] for did in task['accepted_document_ids']},
                    'interpretation':'원문에 요구 사실이 있지만 공개 회수가 없다. 원문 자체 불확실이나 무정답 성공으로 재분류하지 않는다.'})
    assert [r['task_id'] for r in misses]==['AX048','AZ005','AZ058']
    write(HERE/'remaining-recovery-misses.json',{'created_utc':now,'count':3,'rows':misses,
        'source_supported_facts':{'AX048':'골판 표지16장 합계14,400원','AZ005':'모종판 거두기/모종틀 회수 장부의9월28일 문맥','AZ058':'봉투 봉인 재승인을 기록한9월30일 문맥'},
        'classification':'Known retained development recall limitations; no unsupported public answer, and not source uncertainty.'})
    semantic=load(HERE/'semantic-files.json')
    prepared=load(HERE/'prepared.json')
    counts=[{'dataset':r['dataset'],'tasks':r['tasks'],'public_task_document_pairs':r['public_documents'],
             'direct_evidence':r['public_evidence'],'nested_spans':r['nested_and_direct_body_spans']-r['public_evidence'],
             'all_source_spans':r['nested_and_direct_body_spans'],'conflict_documents':r['conflict_documents']} for r in prepared['datasets']]
    review={'created_utc':now,'reviewer':'closure_spec_19','independent_from_implementation':True,
        'passed':True,'known_blockers':[],'scope':'Official three-development semantic review only; final full-source spec approval remains separate.',
        'semantic_files':semantic['files'],'counts':counts,'changed_source_hashes':changes,
        'actual_checks':['Whole saved data canonical-byte comparison:216/216 equals stage19 and stage22.',
          'AX/AZ144/144 whole saved data and43+43 input files equal parent09 final runs; prior independent review bindings and exhaustive coverage validated.',
          'BB36 source texts and72 questions directly reviewed;104 public task/document pairs,133 direct evidence and83 nested spans reviewed; conflict lane empty.',
          'All returned metadata equals immutable input, owner/version and finite scores checked. Candidate rows remain distinguished from supported answers.',
          'Every direct/nested body span equals the exact source slice: AX140, AZ112, BB216. These are integrity counts, not semantic accuracy denominators.',
          'Saved new semantic JSON passes review_semantics72 rows per dataset and exact manifest/paired SHA bindings.',
          'All44 prior BB no-public-answer positives now have first correct public result, after43 exact input-file-byte equivalence checks against exposed parent09 holdout.',
          'BB025/041/063 original defects rechecked against original and current public outputs without annotation changes.'],
        'retained_limitations':['AX048,AZ005,AZ058 remain answerable public recall misses; no fact-uncertainty reclassification.',
          'Legacy saved diagnostics retain AX30/34,AZ24/57,BB25/60 recalled and BB24/60 state-matched. Public semantic success does not erase this limited internal incompleteness.',
          'AX/AZ judgments are inherited by exact evidence/input equivalence; they are not represented as a new manual reading of every source.',
          'No fresh holdout content read or service calls made in this formal semantic review; allBB is exposed development material.',
          'No claim of all-Korean-language correctness or production readiness; final source/tests/audits/preservation approval is still separate.'],
        'review_artifact_hashes':{p.name:sha(p) for p in [HERE/'bb-44-recovery.json',HERE/'bb-three-original-errors.json',HERE/'bb037-diagnostic-boundary.json',HERE/'remaining-recovery-misses.json',HERE/'bb-scopes-and-no-answers.json']}}
    write(HERE/'review.json',review)
    md(HERE/'review.md','''# 공식 3개 개발 묶음의 독립 의미 검토

passed: true. known_blockers: []. 이는 공식 3개 개발의 의미 판정이며, 전체 소스·시험·원본 보존의 최종 명세 승인은 별도다. 서비스·기존 시험·입력·정답·원 실패는 수정하지 않았다.

| 묶음 | 질문 | 공개 task/doc 쌍 | 직접 evidence | 중첩 원문 span | 전체 원문 span | 충돌 evidence |
|---|---:|---:|---:|---:|---:|---:|
| AX |72|67|83|57|140|0|
| AZ |72|69|74|38|112|0|
| BB |72|104|133|83|216|0|

직접 evidence 83/74/133은 review_semantics의 분모다. 중첩 span을 더해 정확도 분모를 부풀리지 않는다. 원문 오프셋 검사는 의미 정확성을 대신하지 않는다. 실제 직접·중첩 인용, 대상/동작, 원문 확정/조건/미정, 구조화된 날짜·시각·역할·값·범위 및 공개 충돌 경로를 검토했다. 세 묶음의 공개 부적합 지원은0개다. 범위는15/15·15/15·12/12, 명시 상태 조건은각12/12, 핵심 상태 사실은각24/24다.

AX/AZ는 부모09의 최종 development-09/promoted-09 독립 판정을 유지했다. 두 묶음 각각43개 입력 파일의 inventory가 같고, 전체 response.data144개가 정렬 키/동일 숫자 표현을 보존한 canonical UTF-8 직렬화에서 같다. results뿐 아니라 candidates, metadata, 중첩 근거, 상태 및 충돌 필드까지 비교했다. 이전 판정의 manifest/paired 해시와 전수 스키마를 검증한 뒤 새 실행의 해시에 연결했다. 이번에 모든 AX/AZ 원문을 새로 읽었다는 주장은 하지 않는다. 새 상세 근거는 각 binding-evidence 및 final-verification JSON에 있다.

BB는 BA36 원문과 BB72 질문을 새로 직접 읽고, 실제 공개104개 task/doc 쌍의133개 직접 근거와83개 중첩 span을 수동 판정했다. bb_judgments.py에 근거별 이유와12개 무정답 이유를 보존했다. 복수 요구의 모든 역할, 수행/작성/수신/서명 날짜, 보고 장소/작업 장소, 예산 상한/실제 지출, 최초/재허가, 부분/전체와 같은 업무의 별도 안건을 대조했다. BB061은 전체 조립 완료 보고가 실제로 접수되지 않고 조건으로 적혔다는 사실이 질문에 답한다. 이를 조립 상태 자체의 미완료로 재작성하지 않는다.

부모09에서 공개되지 않았던 BB44 양성은 모두 공식 첫 정답으로 회수됐다. 이전 후보에도 모두 상위3개 안에 정답이 있었으며, 원문 답을 상태 미정으로 분류하지 않았다. exposed holdout에서 expanded-dev로 이름만 바뀐43개 파일의 바이트 해시를 대조했다. bb-44-recovery.json에44행을 보존했다. BB025의 북문 줄4/8 부분 범위, BB041의 결정일9/6과 메모일9/7, BB063의 최초 승인과 재허가도 원 실패와 비교해 해결을 확인했다. bb-three-original-errors.json에 전후 원응답을 연결했다.

AX048(14,400원 합계), AZ005(9월28일 장부 맥락), AZ058(9월30일 재승인 맥락)은 원문에 답이 있으나 여전히 공개 회수가 없다. remaining-recovery-misses.json에 원문과 빈 결과를 보존했다. 이를 무정답 성공이나 사실 자체의 불확실로 처리하지 않는다.

저장 진단의 분모는 공개 의미 정답률과 다르다. AX30/34, AZ24/57, BB25/60 회수와 BB24/60 상태 일치 숫자를 그대로 둔다. BB037의 공개 not_approved/revoked는 원문 ‘승인을 거둬들였다’ 및 EC058과 맞다. legacy target_observation은 같은 절을 uncertain/no_asserted_state_predicate로 남기지만 source-event 경로와 requirement_fit은 not_approved/supported이다. 진단은 이 내부 선언을 합쳐 충돌로 기록한다. bb037-diagnostic-boundary.json에 원 진단·원문·실제 설명·공개 근거를 보존했으며, 주석이나 진단 수치를 보정하지 않았다. 공개 부적합 지원0개를 내부 관찰 완전성 또는 모든 파서 경로의 정확성으로 확대하지 않는다.

세 semantic JSON은 각각72행이고 새 manifest/paired 해시에 결합된다. 저장된 파일을 review_semantics로 다시 읽어 검증했다. semantic-files.json에 경로·SHA·집계가 있다. 새 holdout 의미 자료는 읽지 않았고, 이 단계에서 서비스를 재실행하지 않았다. 로컬 노출 개발 표본의 통과를 새 평가 성능, 모든 한국어 또는 운영 준비 완료로 일반화하지 않는다.
''')
    print(json.dumps({'passed':True,'semantic_review_sha256':sha(HERE/'review.json'),
        'stage22_preflight_review_sha256':sha(preflight/'review.json'),'retained_recall_misses':[r['task_id'] for r in misses]}))

if __name__=='__main__':main()
