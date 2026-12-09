from pathlib import Path
import datetime,hashlib,json,shutil
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (ROOT/'frozen-input-ledger.json').exists()
assert read(ROOT/'asset-validation.json')['pass'] and read(ROOT/'preflight-validation.json')['pass']
for f in read(ROOT/'source-code-ledger.json')['files']:assert sha(ROOT/f['path'])==f['source_sha256']
for f in read(ROOT/'prior-run-ledger.json')['files']:assert sha(ROOT.parent/f['path'])==f['sha256']
assert all(not (ROOT/f'case-{s}/outputs/03-synthesize.json').exists() for s in ['passed','failed','unavailable'])
shutil.copyfile(ROOT/'implementation-plan.md',ROOT/'frozen-plan.md')
manifest={'prompt_revision':'0.9','output_schema_version':'0.6','experiments':[],'scope':'Three actual new coordinator synthesis calls; handcrafted fixture checks are separate.','retry_limit':0}
for status in ['passed','failed','unavailable']:
 input_path=ROOT/f'case-{status}/inputs/03-synthesize.md';output_path=ROOT/f'case-{status}/outputs/03-synthesize.json'
 task=f'v09_case_c_{status}'
 prompt=f'''실제 단발 조정 취합 실험을 수행한다. 다음 지정 입력 파일 하나만 읽고 그 안의 0.9 지침·출력 계약·실제 전달 입력을 기준으로 판단하라.
입력: {input_path.as_posix()}
출력: {output_path.as_posix()}
입력은 큰 UTF-8 파일이다. 필요한 부분을 나누어 읽거나 로컬 파싱·계산할 수 있다. 다른 파일·이전 대화·기존 출력·기대 답안·검증기 소스는 읽지 않는다. 외부 조회·추가 에이전트·보완 재시도·서비스 구현을 하지 않는다. 입력 내부 수치 계산은 허용한다.
지정 출력에 JSON 객체 하나를 1회 저장하라. 저장 후 검사기를 실행하거나 수정·재저장하지 않는다. 오류나 불확실성이 있으면 응답에 그대로 기록한다. 최종 채팅은 저장 여부와 경로만 알린다. 입력 파일 읽기와 지정 출력 저장은 이미 승인되어 있으므로 별도 확인 질문은 하지 않는다.'''
 dispatch=ROOT/f'case-{status}/dispatch.txt';dispatch.write_text(prompt+'\n',encoding='utf-8')
 manifest['experiments'].append({'condition':status,'task_name':task,'fork_turns':'none','status':'planned','input_path':input_path.as_posix(),'input_sha256':sha(input_path),'output_path':output_path.as_posix(),'dispatch_path':dispatch.relative_to(ROOT).as_posix(),'dispatch_sha256':sha(dispatch),'calls':0})
save(ROOT/'agent-execution-manifest.json',manifest)
files=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sorted(ROOT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name not in ['implementation-plan.md','agent-execution-manifest.json']]
save(ROOT/'frozen-input-ledger.json',{'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'All current code, contract, assets, common/variant inputs, authored plan/reviews, preflight probes/reports, dispatch messages and material review. No actual new synthesis output yet.','files':files})
print(json.dumps({'frozen_files':len(files),'prior_files_preserved':len(read(ROOT/'prior-run-ledger.json')['files']),'model_outputs_before_freeze':0}))
