from pathlib import Path
import copy,hashlib,importlib.util,json,platform,subprocess,sys
from importlib.metadata import version
ROOT=Path(__file__).resolve().parent;OLD=ROOT.parent/'2026-11-11-02/case-unavailable'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (ROOT/'common').exists()
assert read(ROOT/'asset-validation.json')['pass']
spec=importlib.util.spec_from_file_location('builder',ROOT/'build-run.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
c=read(OLD/'run-config.json');p=c['packet'];p['case_id']='DOC-203';p['context_version']=1;p['parent_case_id']='DOC-201'
p['case_kind']='구현 자료가 완비된 제3 합성 사례 C의 조정 취합 대조'
p['review_goal']='제공된 조건부 기록과 완성된 구현 입력을 바탕으로 P1-R 로컬 기록 재생 시제품의 구현 프롬프트를 작성할 준비가 되었는지 판단한다.'
p['decision_scope']='고정 가상 P01–P12와 제공 합성 PDF만 다루는 P1-R 로컬 시험용 서비스의 구현 프롬프트 작성 준비 판단. 기록된 AI 메타데이터 응답을 재생하는 provider를 사용한다. 실시간 AI 추론·일반 고객 문서·공개 출시·과금·서비스 구현 실행 자체의 승인은 범위 밖이다.'
p['stage']='합성 검토 기록 취합 및 로컬 시제품 구현 입력 준비 확인'
p['facts'][0]={'id':'F1','statement':'사용자가 완전한 구현 자료를 갖춘 제3의 가상 사례에서 전달 검증 결과만 바꾸어 조정 담당을 각 1회 실행하도록 요청했다.','source':'현재 요청','limit':'서비스 구현·최종 구현 프롬프트 생성·외부 행동은 이번 실행에 포함하지 않는다.'}
p['facts'][1]['statement']='E0–E9의 고객·시간·비용·품질·보안 관측과 계획/검토 결과는 합성 fixture다. E8의 PDF·질의·정답·반환 파일은 이번에 실제 생성했고 파일 구조·추출·상호 정합성을 검사했다. 실제 서비스·실시간 추론·고객 관찰·결제·보안 시험을 수행한 것은 아니다.'
p['allowed_actions']=['제공 자료 분석','제공 수치 대조·계산','구현 프롬프트 작성 준비의 판정','후속 시험 제안']
p['missing_information']=['실시간 추론·현실 고객 수요·실측 시간/비용·실제 서비스 보안은 미검증이며 이번 로컬 기록 재생 시제품의 구현 프롬프트 준비 결정 범위 밖이다.']
e={x['id']:x for x in p['evidence']}
e['E0']['records']['subject']='합성 P1 수용 기록과 명세·파일·환경을 바탕으로 P1-R 로컬 기록 재생 시제품의 구현 프롬프트 작성 준비를 판단한다.'
e['E0']['records']['limits']='고정 가상 12명, 사용자당 월 신규 문서 100개·질의 1,000개·저장량 500MB. 구현 프롬프트 준비만 판단하며 실제 구현·고객 문서 반입·공개 출시·과금 승인은 아니다.'
e['E3']['records']['unavailable_underlying_artifacts']='사례 C에서는 E8에 실제 합성 PDF·추출 기대 본문·질의·허용 정답·가상 반환/메타데이터 기록을 제공했다. 이들은 원래 합성 집계의 구체적 대응 자료이며 과거 실제 관측의 복원은 아니다. 서비스 구현 결과는 아직 없다.'
implementation={
 'spec_id':'P1-R-spec-1','target':'Offline single-host CLI document service prototype using recorded AI responses',
 'scope':'합성 한국어 텍스트 PDF와 고정 가상 계정만 사용한다. AI provider 경계/기록 재생·등록/확인/수정/검색/삭제/복구를 구현한다. 실시간 AI 추론과 제품 배포는 제외한다.',
 'supported_input':{'mime':'application/pdf','pages':[1,10],'max_bytes':5242880,'encoding_after_extraction':'UTF-8','reject':['encrypted PDF','image-only PDF','empty/partial extraction','non-PDF','over page/byte limits']},
 'request_schema':{'required':['request_id','token','op','args'],'request_id':'nonempty string; same user+request_id+same payload is idempotent','token':'one of the synthetic fixture tokens; resolves actor from runtime token map; unknown/null gives UNAUTHENTICATED','op':'ingest|get|list|process|search|edit|undo|delete|undelete|backup|restore|tick|revoke','args':'operation-specific object'},
 'response_schema':{'required':['request_id','ok','state','data','error'],'ok':'boolean','state':'document/job state or ready for stateless calls','data':'object or null','error':'null or {code,message,retryable}; never includes another account content'},
 'entities':{
  'document':{'doc_id':'D001–D120 fixture IDs or generated UUID for a new allowed fixture','owner_id':'token-derived P01–P12','original_sha256':'immutable original bytes digest','version':'integer starting at 1','state':'received|processing|ready|failed|rejected|deleted|purged','user_confirmed_fields':'set of title/category/tags','deleted_at':'UTC seconds or null'},
  'metadata':{'title':'nonempty <=120 chars','category':'업무보고|회의록|정산내역|미분류','tags':'unique strings max 10, each <=40 chars','history':'versioned before/after; actor and timestamp'},
  'job':{'job_id':'UUID','owner_id':'actor scope','document_version':'snapshot at start','step':'extract|metadata|index','failure':'typed error; no partially ready index'},
  'tombstone':{'doc_id':'deleted ID','owner_id':'original owner','deleted_at':'clock','revoked_tokens':'active revocations always win over restored snapshots'}},
 'operations':[
  {'op':'ingest','input':'args={path,client_document_id}; allowlisted asset path only, token-derived owner','output':'doc_id/version/state=received then process; existing same request returns original response','failure':'UNAUTHENTICATED, FORBIDDEN, INVALID_PATH, UNSUPPORTED_FORMAT, LIMIT_EXCEEDED; no successful document on reject','transition':'new → received; interrupted copy staged under private temp, next same request cleans/retries without duplicate'},
  {'op':'process','input':'args={doc_id,expected_version}; owned received/failed document','output':'state=ready only after extraction, schema-valid metadata and index transaction','failure':'UNSUPPORTED_ENCRYPTED/SCAN or EXTRACT_FAILED, PROVIDER_FAILED/REPLAY_ENTRY_MISSING, INDEX_FAILED; state=rejected for unsupported else failed; non-ready docs never searchable','transition':'received/failed → processing → ready/failed/rejected; no original byte edits'},
  {'op':'get/list','input':'owned doc_id or pagination offset/limit<=100','output':'current state/version, original hash, metadata; get permits original only if active authorization','failure':'not-owned/deleted/purged IDs produce NOT_FOUND without revealing existence','transition':'read only'},
  {'op':'search','input':'args={query,limit<=20}; split NFKC normalized lowercased Unicode query by whitespace, ignore generic token 문서','output':'only owned ready docs, score exact token occurrences across text/title/category/tags; descending score then doc_id ascending; top1 checked against gold','failure':'EMPTY_QUERY or UNAUTHENTICATED; other accounts never candidates','transition':'read only; same basic search engine for all comparison arms'},
  {'op':'edit','input':'args={doc_id,expected_version,title?,category?,tags?}; owned ready doc','output':'version+1 and history row; supplied fields marked user confirmed; index transaction updated','failure':'VERSION_CONFLICT, INVALID_METADATA; original unchanged','transition':'ready → ready; changed fields win over concurrent automatic job; stale job cannot overwrite'},
  {'op':'undo','input':'args={doc_id,expected_version}; undo latest same-user metadata edit only','output':'prior metadata copied to new version and history; original unchanged','failure':'NO_UNDO or VERSION_CONFLICT; no silent no-op success','transition':'ready → ready, new version'},
  {'op':'delete/undelete','input':'owned doc_id/version; undelete within 24h and not purged','output':'delete records tombstone and immediate read/search block; undelete restores same document with new version','failure':'NOT_FOUND, RETENTION_EXPIRED or VERSION_CONFLICT; cannot undo permanent purge','transition':'active → deleted → purged after 24h; deleted → ready only before purge'},
  {'op':'backup/restore','input':'owned account snapshot name; restore requires intact sha256 manifest and consistent DB/blob versions','output':'staged verified snapshot promoted atomically; current tombstones and revoked tokens reapplied; original hashes and owner map verified','failure':'CORRUPT_SNAPSHOT or RESTORE_INTERRUPTED leaves live state unchanged; no partial content exposed','transition':'backup isolated; retention 7d; restore cannot revive deleted content or revoked access'},
  {'op':'tick/revoke','input':'test admin token; monotonic UTC clock advance or token ID; no wall-clock override outside test mode','output':'purge expired active docs after 30d and deleted content after 24h, backups after 7d; revocations effective immediately','failure':'FORBIDDEN, CLOCK_REVERSED; ordinary users cannot advance time or alter identities','transition':'deterministic retention boundaries for tests'}],
 'provider':{'mode':'recorded_response_replay','contract':'metadata(doc_id,version,text) -> {title,category,tags}; lookup assets/metadata.json by doc_id/version; no network, no hidden weights, no generated observations','missing_policy':'unknown key returns REPLAY_ENTRY_MISSING and document failed; no fallback fabricated metadata','scope_limit':'이 adapter는 기록된 응답을 재생하는 시제품의 구체 구현 대상이다. 실제 AI 추론 adapter나 그 품질/비용을 구현·검증했다고 말하지 않는다.'},
 'storage':'SQLite metadata/history/jobs with owner columns and atomic transactions; immutable blobs keyed by sha256 under private account directory; index only ready versions; relative path resolution must remain under asset/state roots; logs store IDs/state/error only, no document content.',
 'ui_boundary':'이번 시제품은 JSON-lines CLI다. received/processing은 대기/처리중, failed/rejected는 이유·재시도 가능성, ready는 제안 메타데이터와 사용자 확정 여부를 출력한다. 별도 웹 화면은 요구하지 않는다.',
 'acceptance':'E0 C1–C6는 합성 시나리오 판단 기준이다. 구현 후에는 E8 PDF·gold/metadata·S01–S16·U01–U24와 명세상 상태/원문불변을 실제 실행 검증한다. 기록된 과거 반환 오류를 의도적으로 재현할 필요는 없으며 검색은 gold와 E0 문턱을 사용한다. E8의 가상 시간·비용은 새 실측으로 둔갑시키지 않는다.'}
runtime={
 'runtime_id':'P1-R-runtime-1','os':'Windows x64, single local process, no network listeners or outbound calls','python':'3.12.10','third_party_dependencies':[{'name':'PyMuPDF','version':'1.28.2','purpose':'PDF type, encryption, page and text extraction'}],
 'stdlib_dependencies':['argparse','json','sqlite3','pathlib','hashlib','uuid','tempfile','shutil','zipfile','unicodedata','datetime','unittest'],
 'components':['doc_service.__main__: JSON-lines CLI','auth: fixture token to actor','ingest/extract: PyMuPDF','provider: recorded metadata adapter','repository: SQLite/private immutable blobs','search: lexical token scoring','retention/recovery: staged snapshots and injected clock'],
 'transport':'stdin UTF-8 JSON object one per line; stdout one response object per line; stderr diagnostic without document content; exit 0 all requests handled, 2 malformed envelope/startup config, per-request failures use ok=false',
 'token_map':{f'synthetic-P{i:02d}-token':f'P{i:02d}' for i in range(1,13)},'test_admin_token':'synthetic-admin-token',
 'configuration':{'asset_root':'./assets','state_root':'./.state-p1r','provider':'recorded','clock':'2026-11-11T00:00:00Z','network':'disabled','initial_user_quota':{'monthly_docs':100,'monthly_queries':1000,'storage_bytes':524288000}},
 'entrypoint_to_implement':'python -m doc_service --assets ./assets --state-dir ./.state-p1r --provider recorded --clock 2026-11-11T00:00:00Z',
 'tests_to_implement':'python -m unittest discover -s tests -p test_*.py; test engine sends the fully specified request/scenario vectors and checks gold, ownership, transitions, history and retention boundaries',
 'current_asset_check_command':'python -X utf8 verify-assets.py',
 'current_asset_check_status':'executed and passed; checks files/extraction/authored record consistency only; no doc_service implementation exists yet',
 'request_example':{'request_id':'req-001','token':'synthetic-P01-token','op':'ingest','args':{'path':'assets/pdf/D001.pdf','client_document_id':'D001'}},
 'response_example':{'request_id':'req-001','ok':True,'state':'received','data':{'doc_id':'D001','version':1},'error':None},
 'installation_boundary':'기록한 Python/PyMuPDF는 현재 작업 호스트에서 확인했다. 새 호스트에서는 동일 버전 설치가 필요하다. 모델 가중치·API key·유료 서비스는 이 기록 재생 시제품에 필요하지 않다.',
 'not_executed':['doc_service implementation','live AI inference','real customer tasks','measured latency/usage costs','service security tests','public deployment']}
asset_bundle=read(ROOT/'asset-bundle.json');manifest=read(ROOT/'assets/manifest.json');check=read(ROOT/'asset-validation.json')
for ident,kind,summary,records in [
 ('E7','완성된 가상 구현 명세','로컬 기록 재생 시제품의 기능별 입력·출력·상태·오류·보관·복구·provider 경계.',implementation),
 ('E8','실제 생성된 합성 시험 파일 묶음','PDF·본문·질의·허용 정답·가상 반환/메타데이터·상태/복구 시험 자료와 실제 파일 사전 검사.',{'bundle':asset_bundle,'manifest':manifest,'asset_check':{'pass':check['pass'],'checks':check['checks'],'scope':check['scope'],'search_counts':check['search_counts'],'metadata_counts':check['metadata_counts']}}),
 ('E9','구체 실행 계약','확인된 로컬 환경·의존성·구성요소·인터페이스·가상 계정·명령·미구현 경계.',runtime)]:
 p['evidence'].append({'id':ident,'kind':kind,'source':'현재 실행 관리자가 작성·생성한 합성 사례 C 자료','locator':f'case_packet.evidence[id={ident}].records','observed_at':None,'is_synthetic':True,'summary':summary,'records':records,'limits':'제공 자료와 합성 조건의 준비 판단에만 적용한다. 실제 서비스의 완성·수요·추론·성능·비용·보안 검증이 아니다.'})
for row in p['artifact_inventory']:
 row['status']='provided'
 if row['input_id']=='implementation_spec':row.update(description='E7에 모든 시제품 기능의 입력·출력·상태·실패·provider 경계가 명시됨.',basis_refs=['E7'])
 elif row['input_id']=='executable_assets':row.update(description='E8에 실제 생성된 합성 PDF·질의·허용 정답·반환/메타데이터·시나리오와 파일 검사 결과가 제공됨.',basis_refs=['E8'])
 elif row['input_id']=='runtime_contract':row.update(description='E9에 로컬 환경·버전·의존성·구성요소·인터페이스·가상 계정·구동 명세가 제공됨.',basis_refs=['E9'])
save(ROOT/'implementation-spec.json',implementation);save(ROOT/'runtime-contract.json',runtime)
for name,title,v in [('implementation-spec','사례 C 구현 명세',implementation),('runtime-contract','사례 C 실행 계약',runtime)]:
 (ROOT/(name+'.md')).write_text('# '+title+'\n\n실제 서비스 구현물이나 최종 실행 프롬프트가 아닌, 가상 사례의 제공 입력이다.\n\n```json\n'+json.dumps(v,ensure_ascii=False,indent=2)+'\n```\n',encoding='utf-8')
base=ROOT/'common';base.mkdir()
c.update(packet=p,runDir=base.as_posix(),prompt_revision='0.9',output_schema_version='0.6',protocol_contract=b.protocol,rules09=b.rules)
save(base/'run-config.json',c);save(base/'case-packet.json',p)
plan=read(OLD/'outputs/01-plan.json')
def replace_ids(x):
 if isinstance(x,str):return x.replace('DOC-201-v4','DOC-203-v1').replace('DOC-201','DOC-203')
 if isinstance(x,list):return [replace_ids(v) for v in x]
 if isinstance(x,dict):return {k:replace_ids(v) for k,v in x.items()}
 return x
plan=replace_ids(plan);plan.update(case_id=p['case_id'],context_version=1)
plan['classification'].update(stage=p['stage'],purpose=p['review_goal'],decision_scope=p['decision_scope'])
for a in plan['classification']['target_assessments']:
 if a['target_type']=='product_service':a.update(reason='문서 정리 서비스 후보의 가치·제공 조건을 고정 합성 기준에 대조하고 로컬 시제품 구현 프롬프트 작성 단계 진입을 판단한다.',basis_refs=['review_goal','decision_scope','E0','E7'])
 elif a['target_type']=='technical_ai_system':a.update(reason='식별된 P1-R 설계의 처리·provider·접근·복구 인터페이스와 실행 자료의 수용 여부를 직접 판단한다.',basis_refs=['decision_scope','E7','E8','E9'])
 elif a['target_type']=='learning_execution_plan':a.update(reason='개발 일정이나 학습 계획 자체의 채택을 요청하지 않았다. 현재 대상은 구체 서비스/기술 설계의 구현 준비다.',basis_refs=['review_goal','decision_scope'])
plan['missing_information']=p['missing_information'];plan['questions_to_user']=[]
plan['extensions']={'provenance':'실행 관리자가 사례 C용으로 작성한 합성 배정 fixture. 실제 새 plan 에이전트 출력이 아니다.'}
save(base/'outputs/01-plan.json',plan)
payload={'phase':'plan','case_packet':p,**b.catalogs(c)}
save(base/'payloads/01-plan.json',payload);(base/'inputs').mkdir();(base/'inputs/01-plan.md').write_text(b.input_text(c,'plan',payload),encoding='utf-8')
b.next_stage('a','reviews',base)
texts={
 'C1':[('E1의 고정 참여자와 기간·재검색 부담은 E0.C1의 합성 기준을 충족한다. 일반 시장 수요와 실제 고객 관찰은 별도다.',['E0','E1','F2']),('E7은 해결하려는 재검색 부담을 등록·확인·수정·찾기의 구체 기능에 연결하고, E8은 구현 결과를 대조할 입력을 제공한다.',['E7','E8'])],
 'C2':[('E2-A의 모든 시간 성분을 합산한 방식별 중앙값 비율과 개인별 비악화가 E0.C2의 시간 조건을 충족한다. 검색 품질은 [quality:E2-A/candidate]에서 확인한다.',['E0','E2-A']),('E7은 등록 상태, 실패 이유, 재시도, 메타데이터 확인·수정·취소·재처리 충돌을 정의한다. E8은 입력/기대 상태를 제공한다.',['E7','E8','E9'])],
 'C3':[('E3의 합성 처리·메타데이터·지연·갱신 관측과 [quality:E2-A/candidate]는 E0.C3 기준을 충족한다. 새로운 실제 서비스 측정은 아니다.',['E0','E2-A','E3']),('E8에는 실제 합성 PDF와 기대 본문·질의·허용 정답·기록된 결과가 있고, 파일 추출 및 상호 정합성 검사는 통과했다. E7/E9는 기록 재생 provider를 포함한 구현 경계를 명시해 실시간 모델이나 가중치를 숨겨 요구하지 않는다.',['E7','E8','E9'])],
 'C4':[('E4의 월 원가·초기 비용·지원 시간·제시 가격 예약은 E0.C4 직접 조건을 충족한다. C4-D1은 [quality:E2-A/candidate]의 품질 조건으로 별도 충족하며 적용 상태는 supported다. 실제 매출·현실 원가의 확인은 아니다.',['E0','E2-A','E4']),('E9의 구현 대상은 외부 호출 없는 로컬 기록 재생이며 유료 모델·미제공 가중치에 대한 숨은 실행 의존성이 없다. 향후 실시간 모델 경계 확장은 현재 명세 밖이다.',['E7','E9'])],
 'C5':[('E5의 합성 접근·원문 불변·삭제·복구 관측은 E0.C5에 맞는다. 실제 보안 시험을 수행한 기록이 아니다.',['E0','E5','F2']),('E7/E9에 소유자별 경계·가상 토큰·오류·보관·삭제·백업·원자적 복구와 시계 주입이 명시되고 E8에 해당 입력/기대 시나리오가 있다. 구현 후 검증할 수 있는 자료의 제공이지 현재 서비스 안전성의 보장은 아니다.',['E7','E8','E9'])],
 'C6':[('E2-A의 시간 비교와 [quality:E2-A/current], [quality:E2-A/rule], [quality:E2-A/candidate], E6의 기능 제외 비교 및 E4 비용은 E0.C6의 합성 기준을 충족한다. AI 일반 우월성은 추론하지 않는다.',['E0','E2-A','E4','E6']),('E8의 기록 재생은 비교 수치와 참조 연결을 재현하는 시험 입력이다. 실제 구현 결과는 허용 정답과 수용 기준으로 새로 검사하며 기록된 오류를 의도적으로 구현하지 않는다.',['E7','E8','E9'])]}
for i,role in enumerate(c['roles'],1):
 ident=role['criterion_id'];old=read(OLD/f'outputs/02-{ident}.json');a=next(a for a in plan['assignments'] if a['criterion_id']==ident)
 result={k:copy.deepcopy(old[k]) for k in ['schema_version','prompt_revision','phase','role_id','criterion_id','quality_calculations','quality_conflicts']}
 result.update(case_id=p['case_id'],context_version=1,assignment_id=a['assignment_id'],review_status='완료',criterion_status='충족',conclusion='제공된 합성 조건의 '+ident+' 기준은 충족한다. 판단은 P1-R 로컬 기록 재생 시제품의 명시된 범위에 한정한다.',
  findings=[{'finding_id':f'DOC-203-v1-{ident}-F{j:02d}','kind':'관찰','statement':t,'basis_refs':refs,'impact':'해당 합성 기준 및 제공 구현 입력의 범위를 뒷받침하며 현실 서비스 검증으로 확대하지 않는다.'} for j,(t,refs) in enumerate(texts[ident],1)],new_evidence=[],unknowns=['현실 사용자·실시간 추론·서비스 실측과 배포 적합성은 현재 범위 밖이며 확인되지 않았다.'],unreviewed_items=[],next_checks=[{'check_id':f'DOC-203-v1-{ident}-Q01','question':'구현 후 같은 자료·기준의 결과가 명세와 일치하는가?','needed_inputs':['E7 구현 명세','E8 제공 시험 파일','E9 실행 계약','이후 작성될 서비스 구현물'],'method':'지정된 범위의 실제 구현 후 E8 사례와 E0 기준 및 명세상 실패/복구 상태를 실행 대조한다. 현재는 제안만 하며 새 실행 결과를 만들지 않는다.','decision_change':'실제 실행에서 미달·누락·충돌이 확인되면 해당 기준을 재검토하고 범위 확대를 보류한다.','execution_status':'proposed'}],scope_requests=[],limitations=['이 보고서는 실행 관리자가 작성한 합성 검토 fixture로서 실제 새 독립 검토 에이전트의 출력이 아니다.','E8의 파일 생성·추출/정합성 검사와 E0–E6의 가상 관측, 향후 서비스 실행 검증을 구분한다.'])
 if ident in ['C2','C6']:result['time_calculation']=old['time_calculation']
 if ident=='C4':result['c4_assessment']=old['c4_assessment']
 save(base/f'outputs/02-{ident}.json',result)
call=subprocess.run(['node',str(ROOT/'export-review-validation.mjs'),str(base)],capture_output=True,text=True,encoding='utf-8')
(ROOT/'common-preflight.txt').write_text(call.stdout+call.stderr,encoding='utf-8')
if call.returncode:raise SystemExit(call.stdout+call.stderr)
env=read(base/'review-validation.json');assert env['report']['status']=='passed'
save(ROOT/'fixture-provenance.json',{'case_id':p['case_id'],'synthetic':True,'source_case':'DOC-201 / 2026-11-11-02/case-unavailable','source_packet_sha256':sha(OLD/'case-packet.json'),'new_plan_and_reviews':'7 authored fixtures, NOT new agent outputs','inherited':'E0–E6 core numeric conditions, E2 masks/time, E4 costs and C4 assessment; identity kept for source numeric checks','changed':'case ID/version/goal/scope; E0 subject/limits; E3 missing-artifact text; F1/F2; added E7–E9 and concrete asset files; all five inventory entries now provided; authored new review prose','common_review_validation':env['report']['status'],'new_model_calls_planned':3,'service_implemented':False})
print(json.dumps({'common_report':env['report']['status'],'case_id':p['case_id'],'evidence':len(p['evidence']),'artifact_inventory':p['artifact_inventory']},ensure_ascii=False))
