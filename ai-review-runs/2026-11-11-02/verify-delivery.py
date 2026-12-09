from pathlib import Path
import collections,datetime,difflib,hashlib,json,re
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parent;MAIN=ROOT.parent.parent/'ai-review-system-design.md';DEST=ROOT/'final-verification.json'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ledger(base,file):
 entries=read(ROOT/file)['files'];changed=[f['path'] for f in entries if not (base/f['path']).is_file() or sha(base/f['path'])!=f['sha256']]
 return {'pass':not changed,'count':len(entries),'changed':changed}
preservation={'prior_runs':ledger(ROOT.parent,'prior-run-ledger.json'),'frozen':ledger(ROOT,'frozen-input-ledger.json'),'actual_outputs':ledger(ROOT,'final-output-ledger.json')}
manifest=read(ROOT/'agent-execution-manifest.json');comparison=read(ROOT/'comparison-validation.json');dev=read(ROOT/'development-validation.json')
checks={'exactly_two_one_shot_completed_experiments':manifest['spawned_calls']==manifest['completed_calls']==len(manifest['calls'])==2 and collections.Counter(c['case'] for c in manifest['calls'])=={'failed':1,'unavailable':1},'completed_output_hashes_match':all(sha(ROOT/c['output'])==c['output_sha256'] for c in manifest['calls']),'development_877_passed':dev['tests']==dev['pass_count']==877 and dev['fail_count']==0 and dev['pass'] is True}
observations={}
for mode,data in comparison['cases'].items():
 base=ROOT/f'case-{mode}';response=read(base/'validation-response.json');whole=read(base/'validation-all.json')
 checks[mode+'_comparison_matches_raw_reports']=data['response_validation']==response and data['pipeline_validation']==whole.get('pipeline_validation')
 checks[mode+'_standalone_and_pipeline_response_agree']=data['standalone_and_pipeline_response_agree']
 checks[mode+'_all_declared_response_checks_executed']=data['complete_checks_executed']
 # These are observations, not assumptions that the model must pass.
 observations[mode]={'response_pass':response['pass'],'response_errors':response['errors'],'pipeline_pass':whole['pass'],'pipeline_errors':whole.get('pipeline_validation',{}).get('errors',whole.get('errors',[])),'decision':data['observed_summary']['decision'],'implementation_ready':data['observed_summary']['ready_for_implementation_prompt']}
before=(ROOT/'main-document-before.txt').read_text(encoding='utf-8');after=MAIN.read_text(encoding='utf-8')
checks['historical_rules_13_1_through_13_17_preserved']=before.split('### 13.1.',1)[1].split('## 14.',1)[0].rstrip()==after.split('### 13.1.',1)[1].split('### 13.18.',1)[0].rstrip()
checks['historical_results_14_through_23_preserved']=before.split('## 14.',1)[1].split('## 변경 이력',1)[0].rstrip()==after.split('## 14.',1)[1].split('## 24.',1)[0].rstrip()
checks['original_sections_1_through_10_preserved']=before.split('## 1.',1)[1].split('## 11.',1)[0]==after.split('## 1.',1)[1].split('## 11.',1)[0]
removed=[line.rstrip('\n') for tag,i,j,_,_ in difflib.SequenceMatcher(a=before.splitlines(True),b=after.splitlines(True),autojunk=False).get_opcodes() if tag in ('delete','replace') for line in before.splitlines(True)[i:j]]
checks['only_current_metadata_replaced']=len(removed)==3 and all(line.startswith(('- 버전: 프롬프트 개정 0.8','- 상태: C4 판단 편차','- 13.2·13.5·13.7·13.8')) for line in removed)
checks['current_contract_and_result_sections_present']='- 버전: 프롬프트 개정 0.9, 출력 schema_version은 문자열 "0.6"' in after and after.count('### 13.18.')==1 and after.count('## 24.')==1
(ROOT/'main-document-after.txt').write_bytes(MAIN.read_bytes())
(ROOT/'main-document-change.diff').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='main-document-before.txt',tofile='ai-review-system-design.md')),encoding='utf-8')
docs=[MAIN]+[ROOT/f for f in ['README.md','manual-review.md','runtime-notes.md','implementation-plan.md','test-migration.md','code-review.md']]
links,bad_links,json_blocks,bad_json=0,[],0,[]
for file in docs:
 text=file.read_text(encoding='utf-8')
 for target in re.findall(r'(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)',text):
  target=target.strip().strip('<>')
  if re.match(r'^[a-z]+://',target,re.I) or target.startswith('#'):continue
  target=unquote(target.split('#',1)[0]);p=(file.parent/target).resolve();links+=1
  if p!=DEST and not p.is_file():bad_links.append({'file':str(file),'target':target})
 for i,block in enumerate(re.findall(r'```json\s*\n([\s\S]*?)\n```',text)):
  json_blocks+=1
  try:json.loads(block)
  except Exception as e:bad_json.append({'file':str(file),'block':i,'error':str(e)})
checks['document_links_resolve']=not bad_links;checks['document_json_examples_parse']=not bad_json
checks['work_checklist_complete']='- [ ]' not in (ROOT/'implementation-plan.md').read_text(encoding='utf-8')
frozen=read(ROOT/'frozen-input-ledger.json');frozen_paths={f['path'] for f in frozen['files']}
checks['development_inputs_and_evidence_are_frozen']=all(p.relative_to(ROOT).as_posix() in frozen_paths for folder in ['development-fixture','case-a','case-b'] for p in (ROOT/folder).rglob('*') if p.is_file()) and all(p in frozen_paths for p in ['run-development-checks.py','development-validation.json','regression-tests.txt'])
result={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Delivery integrity, document preservation and accuracy of recorded observations; not equivalent to pipeline success.','delivery_checks_pass':all(checks.values()) and all(x['pass'] for x in preservation.values()),'checks':checks,'preservation':preservation,'observations':observations,'documents':{'local_links_checked':links,'bad_links':bad_links,'json_blocks_checked':json_blocks,'bad_json':bad_json,'main_before_sha256':sha(ROOT/'main-document-before.txt'),'main_after_sha256':sha(MAIN),'removed_original_lines':removed}}
DEST.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(0 if result['delivery_checks_pass'] else 1)
