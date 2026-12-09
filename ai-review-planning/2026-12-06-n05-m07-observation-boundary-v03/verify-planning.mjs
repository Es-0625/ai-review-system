import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {isDeepStrictEqual as equal} from 'node:util';
const HERE=import.meta.dirname,ROOT=path.resolve(HERE,'../../ai-review-implementations/2026-12-06-n05-m07-live-connection-v01'),RUN=path.join(ROOT,'records/live-connection-v01/run-20261206-01');
const parse=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const ref=p=>{const b=fs.readFileSync(p);return {record_ref:p,bytes:b.length,sha256:hash(b)};};
const save=(n,v)=>fs.writeFileSync(path.join(HERE,n),JSON.stringify(v,null,2)+'\n',{flag:'wx'});
const assert=(ok,message)=>{if(!ok)throw Error(message);};
try{
 const before=parse(path.join(HERE,'sources-before.json'));
 for(const r of before.files)assert(equal(ref(r.record_ref),r),'Protected original changed: '+r.record_ref);
 const source=parse(path.join(HERE,'source-evidence.json'));
 let total=0,existing=0,excluded=0,mentions=0,groups=0,future=0;
 for(const s of source.subjects){
  assert(equal(ref(s.catalog.record_ref),s.catalog)&&equal(ref(s.expected.record_ref),s.expected)&&equal(ref(s.derivation.record_ref),s.derivation),'Copied source descriptors changed');
  const catalog=parse(s.catalog.record_ref),expected=parse(s.expected.record_ref),audit=parse(s.derivation.record_ref);
  assert(equal(s.items,expected.items),'Collected expected groups differ');
  assert(equal(s.candidates.map(({expected,derivation,...c})=>c),catalog.candidates),'Collected candidates differ');
  for(const c of s.candidates){assert(equal(c.expected,expected.decisions.find(d=>d.candidate_id===c.candidate_id))&&equal(c.derivation,audit.decisions.find(d=>d.candidate_id===c.candidate_id)),'Collected comparison differs');total++;if(c.expected.route==='existing')existing++;if(c.expected.route==='excluded')excluded++;}
  mentions+=s.items.reduce((n,i)=>n+i.candidate_ids.length,0);groups+=s.items.length;future+=s.items.filter(i=>i.relation==='explicit_future_dependency').length;
 }
 assert(total===204&&existing===99&&excluded===81&&mentions===24&&groups===21&&future===0,'Document inventory counts differ');
 const prior=parse(path.join(RUN,'cli/EP01-batch-stdout.json'));
 assert(prior.actual_model_calls===2&&prior.rows[0].validity==='passed'&&prior.rows[1].validity==='failed'&&prior.rows.slice(2).every(r=>r.status==='not_run'),'Prior actual result changed');
 assert(equal(source.focus.diagnostics,prior.rows[1].diagnostics),'Copied failure diagnostics differ');
 assert(equal(source.focus.diagnostics.map(d=>d.candidate_id),['OC-0025','OC-0026']),'Failure candidate count differs');
 const raw=parse(prior.rows[1].evidence.raw_response.record_ref);
 assert(equal(source.focus.actual_other_review,raw.other_review)&&equal(source.focus.actual_uncertainties,raw.uncertainties),'Collected raw response differs');
 const focus=source.subjects.find(s=>s.source_id==='D11-R1-C');
 for(const id of ['OC-0025','OC-0026']){const c=focus.candidates.find(c=>c.candidate_id===id);assert(c.expected.route==='existing'&&c.expected.target==='actual_execution'&&c.expected.exclusion_code===null,'Expected boundary changed');assert(raw.other_review.decisions.find(c=>c.candidate_id===id).route==='other','Historical failure overwritten');}
 const r3=parse(path.join(ROOT,'controller-plan-v06/plan.json')).r3_b;
 assert(equal(r3,{explicit_future_comparison_proposal:'undetermined',future_comparison_intent:'recognized',transformation:'preparation_only',identity_status:'open',identity_blocking:false}),'R3-B contract differs');
 assert(prior.rows.every(r=>['user_final','m07_user_final','other_checks_status','C','new_other','U01','U02'].every(k=>r[k]==='not_run')),'Prior scope flags changed');
 assert(equal(prior.rows[0].scoped_decisions.applied_decision_ids,['M07-DEC-01','M07-DEC-03']),'Prior B approval widened');
 const latency=parse(path.join(HERE,'latency-results.json')),experiment=parse(path.join(HERE,'latency-experiment-plan.json'));
 assert(latency.candidate_unchanged&&latency.model_calls===0&&latency.runtime_spawns===0&&latency.auth_reads===0&&latency.production_changes===0,'Diagnostic scope differs');
 assert(latency.rows.length===6&&equal(latency.rows.map(r=>r.arm),experiment.order),'Experiment order differs');
 for(const [i,r] of latency.rows.entries()){
  assert(equal(r,parse(path.join(HERE,'latency-arm-'+(i+1)+'.json'))),'Individual timing record differs');
  assert(r.status==='observed'&&!r.error&&!r.timeout_fired&&r.fixture_matches&&r.fixture_bytes===4194304&&r.fixture_sha256===latency.fixture_sha256&&r.async_fs_requests===10,'Diagnostic incomplete or fixture differs');
 }
 assert(ref(path.join(HERE,'synthetic-read-fixture.bin')).sha256===latency.fixture_sha256,'Synthetic fixture changed');
 assert(equal(latency.components,parse(path.join(HERE,'latency-components.json')).components),'Component measurements differ');
 const controls=latency.rows.filter(r=>r.arm!=='current_monitor'),current=latency.rows.filter(r=>r.arm==='current_monitor');
 assert(current.every(r=>r.read_elapsed_ms>10000&&r.sync_read_calls===47124)&&controls.every(r=>r.read_elapsed_ms<10),'Measured conclusion differs');
 const documents=['m07-observation-boundary-plan-v03.md','latency-investigation-v01.md'];
 const bodies=documents.map(d=>fs.readFileSync(path.join(HERE,d),'utf8'));
 assert((bodies[0].match(/^\| B\d{2} \|/gm)??[]).length===14&&(bodies[0].match(/^\| E\d{2} \|/gm)??[]).length===12&&(bodies[1].match(/^\| L\d{2} \|/gm)??[]).length===7,'Document planned-case count differs');
 for(const text of bodies){assert(!/\b(?:TODO|TBD|FIXME)\b/.test(text),'Unfilled placeholder');assert((text.match(/^```/gm)??[]).length%2===0,'Unclosed fence');}
 const policy=bodies[0].match(/```text\n([\s\S]*?)\n```/)[1];
 assert(policy.includes('RB07')&&policy.includes('RB08')&&!/OC-\d|D11-R|DEC-\d|private\/expected/.test(policy),'Public proposed policy leaks fixed answer identifiers');
 const links=[];
 for(let i=0;i<documents.length;i++)for(const m of bodies[i].matchAll(/\[[^\]\n]*\]\((<[^>]*>|[^)\s]+)\)/g)){
  const r=m[1].replace(/^<|>$/g,'');if(/^(https?:|mailto:|#)/.test(r))continue;
  const target=path.resolve(HERE,decodeURIComponent(r.split('#')[0]));assert(fs.existsSync(target)||target===path.join(HERE,'document-check-v03.md'),'Missing link '+target);links.push({document:documents[i],target});
 }
 const result={schema_version:'M07-BOUNDARY-PLAN-VERIFICATION-0.3',client_date:'2026-12-06',timezone:'Asia/Seoul',status:'passed',scope:'Document/source consistency, exact preservation and local diagnostic artifact validation; not product or model validation',protected_file_count:before.files.length,protected_before:ref(path.join(HERE,'sources-before.json')),protected_files_unchanged:true,source_evidence:ref(path.join(HERE,'source-evidence.json')),prior_actual:{planned:18,executed:2,valid:1,failed:1,not_run:16},new_actual_model_calls:0,new_environment_probes:0,product_changes:0,product_regression_tests:'not_run',expected_semantic_changes_proposed:0,candidate_inventory:{total,existing,excluded,other_mentions:mentions,other_groups:groups,explicit_future_dependency_groups:future},planned_cases:{examples:12,boundary_topics:14,latency_topics:7},diagnostic:{arms:3,observations:6,completed:6,candidate_unchanged:true,raw:ref(path.join(HERE,'latency-results.json')),historical_entire_preparation_causal_share:'not_measured'},R3B:r3,R3B_actual:'not_run',approval_scope:'unchanged_limited_B',C_new_other_U01_U02_whole_user_final:'not_run',documents:documents.map(n=>ref(path.join(HERE,n))),links,AI_spec_review:{status:'reviewed',scope:'Direct assertion vs independent requirement, reverse boundaries, current vs future blocking, unknown vs false, version axes, diagnostic vs evaluation counts and limits. Not user final semantic approval.'}};
 save('planning-verification.json',result);
 const md=`# 보완안 0.3 문서 점검과 보존 기록\n\n**M1 → N05-P3 진행 중 · 이번 근거 대조·기획·지연 조사·기록 점검 완료 · 제품 적용·실제 재평가 미실행**\n\n2026-12-06 · Asia/Seoul. [주 보완안](m07-observation-boundary-plan-v03.md), [지연 조사](latency-investigation-v01.md).\n\n| 점검 | 실제 결과 |\n|---|---|\n| 기존 선정 원본·실패 기록 | ${before.files.length.toLocaleString('en-US')}개 파일의 바이트 크기·SHA-256 일치 |\n| 직전 실제 결과 | 계획18·실행2·유효1·실패1·미실행16 유지. 실패 재채점·재시도 없음 |\n| 고정 자료 수치 | 204후보: existing99·excluded81·other24언급/21묶음. 미래 의존 기대 항목0 |\n| 두 후보 원출력/기대 대조 | 실제 other와 기존 existing/actual_execution 차이를 그대로 보존 |\n| R3-B·승인 | undetermined/recognized/preparation_only·동일성 open/비차단, 한정 B와 미승인 범위 유지 |\n| 로컬 지연 조사 | 3조건×2회 관측 완료. 모델0·환경 프로브0·설치 런타임 실행0·인증 읽기0 |\n| 문서 구조 | 기획 예시12·분류 검사 주제14·지연 검사 주제7, 코드블록 닫힘·빈칸 표식 없음 |\n| 문서 링크 | 주 문서 2개의 ${links.length}개 로컬 링크 확인 |\n\n자동 점검은 기록 수치·바이트·경로·스키마 관련 주장과 문서의 연결을 확인했다. 직접 진술과 독립 조건의 의미, 예시의 해석, 제안 설계의 충분성은 AI 문서 검토이며 자동 의미 증명이나 사용자 최종 승인이 아니다. 공개 문안에 고정 후보 ID·개별 정답을 넣지 않았는지도 확인했다.\n\n이번에 실행한 것은 별도 가상 파일의 로컬 원인 진단과 이 문서 점검이다. B01~B14·L01~L07 제품 회귀 시험은 **계획**이며 통과했다고 표시하지 않는다. 과거 지연 전체의 원인별 비중·제품 수정 효과·3회 모델 판단 일관성은 아직 미확인이다.\n\n[기계 판독 점검 결과](planning-verification.json), [원본 확인 목록](sources-before.json), [새 근거 묶음](source-evidence.json), [로컬 원시 측정](latency-results.json). 새 파일의 해시는 artifact-manifest.json에 보존한다. 이 폴더는 기존 동결본을 외부 참조하므로 단독 이동 가능한 적용본이 아니다.\n`;
 fs.writeFileSync(path.join(HERE,'document-check-v03.md'),md,{flag:'wx'});
 for(const link of links)assert(fs.existsSync(link.target),'Final document link missing');
 const files=fs.readdirSync(HERE,{withFileTypes:true}).filter(e=>e.isFile()&&e.name!=='artifact-manifest.json').map(e=>({path:e.name,...ref(path.join(HERE,e.name))})).sort((a,b)=>a.path.localeCompare(b.path));
 save('artifact-manifest.json',{scope:'New planning/diagnostic artifacts only; protected original files separately verified',files});
 console.log(JSON.stringify({status:'passed',protected_files:before.files.length,new_artifacts:files.length,document_links:links.length,candidates:total,diagnostic_observations:6,new_model_calls:0,product_tests:'not_run',original_result:'2 executed / 1 valid / 1 failed / 16 not_run',verification:ref(path.join(HERE,'planning-verification.json'))},null,2));
}catch(error){save('verification-failure-'+Date.now()+'.json',{status:'failed',message:error.message,new_model_calls:0});console.error(error.stack);process.exitCode=1;}
