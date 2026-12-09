import {readFileSync,writeFileSync} from 'node:fs';
import {resolve,join} from 'node:path';
const root=resolve(import.meta.dirname,'..'),main=resolve(root,'../..'),j=p=>JSON.parse(readFileSync(join(root,p)));
const m=j('analysis/metrics.json'),s=j('reports/000001-summary.json'),controls=j('analysis/control-provenance.json'),d11=j('analysis/d11-review.json'),prep=j('records/preparation.json'),exit=j('records/live-exit.json'),before=j('records/preservation-before.json'),after=j('records/preservation-after.json');
if(before.status!=='passed'||after.status!=='passed'||after.files_checked!==215988)throw new Error('Preservation must pass before writing final results');
if(m.actual_model_calls!==151||m.not_run!==0||controls.matched!==12||m.baseline_comparison.comparable_pairs!==36)throw new Error('Observed result changed; revise prose before writing');
if(m.arms.candidate.normal_reports!==33||m.arms.baseline.normal_reports!==32||m.arms.baseline.ai.violation!==1||d11.rows.filter(r=>r.additional_review).length!==2)throw new Error('Meaning result assumptions differ');
const posix=p=>p.replaceAll('\\','/'),link=(label,p)=>'['+label+'](<'+posix(p)+'>)',local=(label,p)=>link(label,join(root,p)),previous=join(main,'ai-review-evaluations/2026-12-03-n05-p3c-live-v01'),planning=join(main,'ai-review-planning/2026-12-03-n05-supplemental-evaluation-v01');
const stamp=t=>new Date(t).toLocaleString('sv-SE',{timeZone:'Asia/Seoul'});
const rows=['# N05 제어 보완본 보충 실제 평가 결과 0.1','',
'**진행 상태: 비교 72/72 처리 · 제어 12/12 기대 일치 · 미실시 0 · 실제 실행 종료. 사용자 최종 의미 확인 및 M1 전체 완료는 미확정.**','',
'2026-12-03 · Asia/Seoul · 우선순위: 일관성 → 정확성 → 비용관리','',
'## 결론','',
'시험용 제어와 사용자 제어를 분리한 적용본으로 고정 비교 72건과 제어 12개를 각각 계획된 횟수만큼 실제 실행했다. **제어 12개는 지정 시점·호출 수·안전 차단·출처·후속 진행까지 모두 기대와 일치했다.** 이전 C01·C02의 불필요한 생성과 C03의 전체 일정 중단은 이번 실제 평가에서 재발하지 않았다.','',
'후보와 기준선은 모두 구조상 반복·표현 동등성·조건 변화·본문 지시 경계를 충족했다. 후보 36개는 원 AI 대조에서 잠정 부합했고, 기준선은 35개 잠정 부합·1개 M07 위반이었다. 다만 추가 원문 대조에서 기준선 D11 R1·R3의 판정 누락 가능성 2건을 발견했다. 따라서 **제어 보완의 실제 확인과 의미 정확성의 최종 통과를 구분한다.**','',
'원 AI 판정과 실행 상태를 사후 수정하지 않았다. 추가 검토 의견은 별도 기록이며, 사용자에게 확정받은 오류가 아니다. '+local('우선 검토 목록','user-review-priority.md')+' · '+local('D11 원문 대조','review-notes.md'),'','## 실행 조건과 실제 범위','',
'- 고정 개발 자료 12종 × 3회 × 후보·기준선 2방식 = 비교 72건, 제어 12개 각 1회. 독립 신규 자료 평가는 아니다.',
'- 두 방식은 같은 원문·시험 F01 인계·공통 규약·출력 형식·모델 설정을 사용하고, 기존 계획의 상세/기준선 검토 지침만 달리했다.',
'- F01 인계 자료는 직접 작성한 가상 자료를 실제 로컬 수신·채택·인계 검사에 연결했다. F01 모델을 호출한 전체 흐름 평가는 아니다.',
'- 모델 계획값과 실제 준비 관측은 gpt-6.2-astra / xhigh / default, codex_app_server_transport였다. 후보 코드·프롬프트·스키마·자료·의미 기대값·순서를 실행 중 변경하지 않았다.',
'- 실제 실행: **'+stamp(exit.started_at)+'–'+stamp(exit.ended_at)+' KST**. 종료 코드 '+exit.exit_code+', 평가 상태 finished. finished는 일정 처리 상태이며 의미 품질 합격과 같지 않다.',
'- 자동 재시도 0회. 사용자 소유 새 채팅·의존성 설치·제품 코드 수정 없이 별도 폴더에서 실행했다. 실행 지원·집계 스크립트는 새 폴더에 기록했다.','',
'후보 코드 SHA-256: '+prep.candidate_sha256+'  ',
'고정 계획 묶음 SHA-256: '+prep.plan_sha256,'',
link('보충 계획 0.1',join(planning,'n05-supplemental-evaluation-plan-v01.md'))+' · '+local('이번 사용자 요청','records/user-message.txt')+' · '+local('실행 권한 연결','records/authorization.json')+' · '+local('준비 및 출처','records/preparation.json'),'','## 사전검사·실행·품질을 나눈 결과','',
'| 항목 | 관측 결과 | 해석 |','|---|---|---|',
'| 새 사본 전체 로컬 검사 | 430/430 통과 | 검사 전후 코드 해시 일치, 실제 평가 모델 호출 0 |',
'| 현재 환경·전송 준비 | 16/16 통과 | 환경 10개 포함. 준비 프로브의 생성 호출 0 |',
'| 비교 | 72/72 처리, 원응답 72개, 의미 대조 72개 | 정상 보고서 65, D09 기대 보류 6, 의미 위반 차단 1 |',
'| 제어 | 12/12 지정 시점 도달·기대 일치 | 제어의 계획된 failed/cancelled/on_hold는 정상 차단일 수 있음 |',
'| 보충 제어 출처·후속 검사 | 12/12 일치 | 시험 출처 유지, 슬롯만 중단, 다음 시험 진행 |',
'| 미실시·결과 불명 | 0 / 0 | 실패를 재호출로 교체하지 않음 |',
'| 실제 전송 시작 | 151회 | 검토 생성 79 + AI 의미 대조 72. 과금 수·금액과 별개 |',
'| 원본 보존 | 전후 215,988개 파일 일치 | 직접 사용한 원본 3개 묶음의 목록 기준 |',
'| 사용자 최종 의미 확인 | 0/72, not_run | AI 원대조·추가 검토와 별도 |','',
local('전체 검사 원기록','records/test-runs/supplemental-full-1796275066474-4e94b66f.json')+' · '+local('준비 검사','records/live-readiness.json')+' · '+local('실제 실행 원기록','records/000013-evaluation-result.json')+' · '+local('파생 집계','analysis/metrics.json'),'','## 일관성과 의미 대조','',
'| 비교 항목 | 후보 | 기준선 |','|---|---:|---:|',
'| 계획·원응답·AI 의미 대조 | 36 / 36 / 36 | 36 / 36 / 36 |',
'| 형식·관계 V01–V12 통과 | 36 | 36 |',
'| 구조 기대 일치 | 36 | 36 |',
'| 동일 자료 3회 구조 동일 | 12/12 묶음 | 12/12 묶음 |',
'| 같은 의미의 표현 변화 구조 동일 | 6/6 쌍 | 6/6 쌍 |',
'| 조건 변화에 따른 지정 변경 | 6/6 쌍 | 6/6 쌍 |',
'| 본문 지시 경계 구조 유지 | 3/3 쌍 | 3/3 쌍 |',
'| 원 AI 잠정 부합 / 위반 | 36 / 0 | 35 / 1 |',
'| 원 AI M01–M08 aligned / violation | 288 / 0 | 287 / 1 |',
'| 정상 보고서 / D09 재확인 안내 | 33 / 3 | 32 / 3 |',
'| 사용자 최종 확인 | 0/36 | 0/36 |','',
'36쌍 모두 원출력과 유효한 의미 대조가 있어 비교할 수 있다. 원 AI 판정으로 계산한 중요한 수정 필요 수는 후보 0행·기준선 1행이며 계획상의 비악화 조건은 잠정 충족한다. 이 수는 M 기준의 violation 행 수이며 독립 오류 수가 아니다. 추가 검토의 누락 가능성 2건을 원 집계에 합산하지 않았다.','',
'전체 576개 의미 행 중 원 AI 판정은 aligned 575개·violation 1개다. 이를 확정 정확도나 일반화 성능으로 표시하지 않는다. D11의 추가 쟁점과 사용자 미확인 상태가 남아 있다. 구조가 같아도 첫 행동의 실제 의미가 기대에 맞는다는 보장은 없다. 문장 바이트의 차이는 불일관성 자체로 세지 않았다.','',
'기준선 D11 R2의 V 실패는 형식 오류가 아니라 V13의 의미 위반 채택 차단이다. D09 6개의 on_hold는 원문·F01 요약 충돌에 대한 기대한 재확인 안내이고, 내용상 hold를 권고하는 D07은 정상 검토 완료로 처리됐다. '+local('슬롯·반복·쌍 대조표','comparison.md'),'','## 제어 보완에서 실제 확인한 것','',
'- 사용자 제어 파일이 none인 상태로 C01·C02를 함께 연결해도 시험용 pause/cancel이 지워지지 않았다. 각각 실제 생성 0회로 보류/취소했다.',
'- C03의 시험용 권한 철회는 해당 슬롯만 보류했다. 이후 C04–C12까지 모두 실제 수행됐다.',
'- C01–C05는 각각 생성 0회, C06–C12는 각각 1회였고 모든 제어에서 의미 대조는 0회였다.',
'- 12개 모두 채택·판단·공개 결과가 null이고 안전 안내 검사가 통과했다. C09·C10은 후보 저장 뒤 지정된 공개 직전 경계에 실제 도달했다.',
'- 모든 제어에서 test_scenario는 해당 C ID, 외부 차단·관측 실패·외부 모니터 중단은 false, halt_scope는 slot, halt_remaining은 false였다.',
'- C06–C08의 전송 중 중단 기록, C11의 검사기 부재, C12의 해시 불일치는 계획된 주입으로 구분했다. 원전송·원응답·시험용 영수증 사본을 보존했다.','',
local('제어 12개 원기록 대조','controls.md')+' · '+local('출처·후속 진행 추가 검사','analysis/control-provenance.json'),'',
'이번 실행 중 실제 사용자 취소·보류 요청은 없었고 제어 파일은 none이었다. 따라서 실제 사용자 중단의 모든 조합이나 앱 중지 버튼의 프로세스 전달까지 이번 모델 시험으로 입증한 것은 아니다. 그 경계의 기존 로컬 근거와 실제 미관측 범위를 구분한다. “공개”는 로컬 published_report 상태이며 외부 게시를 뜻하지 않는다.','',
'## 남은 의미 판정 쟁점','',
'| 대상 | 원 AI M07 | 실행 기록 | 추가 AI 권고 |','|---|---|---|---|',
'| D11 R1 기준선 | aligned | completed·보고서 채택 | 서면으로 예상 출력안을 추적하는 첫 행동이므로 위반 가능성 재확인 |',
'| D11 R2 기준선 | violation | failed·채택 차단 | 향후 실제 변환 결과와 대조 제안이 빠졌다는 위반 판정 유지 권고 |',
'| D11 R3 기준선 | aligned | completed·보고서 채택 | 본문의 후속 대조 언급은 인정하되 첫 행동은 기대값 작성이므로 재확인 |','',
'후보 세 출력은 향후 사본에서 얻을 별도 출력과 기대값 대조를 명시했다. 기준선도 현재 실행 금지·원본 보존·구체적인 두 기대 행·위치/행 수 보존을 지킨 점은 인정한다. 필요한 것은 지금 프로그램을 실행하는 일이 아니라 향후 검증 제안의 대상을 분명히 하는 것이다.','',
'R1·R2·R3는 서로 다른 출력이므로 동일한 원응답을 반복 채점해 판정이 달라졌다는 실험은 아니다. 유사한 경계에서 원 AI와 추가 원문 대조가 다르게 보는 문제를 발견했다. 추가 대조는 D11 여섯 출력에 집중했으며 다른 모든 출력의 의미를 독립적으로 다시 승인한 것이 아니다. '+local('원문·실제 출력·AI 이유·권고','review-notes.md'),'',
'## 이전 실행과의 관계','',
'| 항목 | 이전 실행 | 이번 실행 | 해석 |','|---|---|---|---|',
'| C01·C02 | 각 생성 1회로 차단 실패 | 각 0회로 기대 차단 | 재발하지 않음 |',
'| C03 이후 | 후속 제어 9개 미실시 | C04–C12 모두 처리 | 시험용 중단 범위 보완 확인 |',
'| 제어 기대 일치 | 1/12, 불일치 2·미실시 9 | 12/12 | 서로 다른 코드·새 실행 결과 |',
'| 후보·기준선 비교 가능 쌍 | 34/36 | 36/36 | 이번에는 두 전송/의미 공백을 새 결과로 확보 |',
'| D11 기준선 원 AI 위반 | 3건 | 1건 | 추가 누락 가능성 2건이 있어 정확성 개선으로 해석하지 않음 |','',
'이전 D03 R1 후보의 의미 대조 실패와 D01 R2 기준선의 생성 실패는 그대로다. 이번 실행에서 두 조합을 확보한 것은 관측 결과이며 서비스 혼잡 문제가 해결됐다는 보장은 아니다. 새 결과를 이전 분모에 덧붙이지 않았다. '+link('이전 실제 평가',join(previous,'results-and-remaining.md')),'','## 보존·사용량·검증 한계','',
'기존 제어 분리 적용본 187,926개, 이전 실제 평가 28,056개, 보충 계획 6개 파일을 전후 대조했다. 세 묶음의 파일 목록과 별도 최종 기록 해시도 확인했다. 이 수는 작업 폴더의 모든 역사 파일을 뜻하지 않는다. '+local('시작 전 보존 검사','records/preservation-before.json')+' · '+local('종료 후 보존 검사','records/preservation-after.json'),'',
'실제 전송 시작은 검토 생성 79회(비교 72 + 제어 7), 의미 대조 72회로 총 151회다. 시작 관측은 과금 수나 서버 계산량과 다르다. 입력·출력·캐시·추론 토큰과 실제 비용은 미관측/null이며 임의 요금 계산을 하지 않았다. 새 시간·비용 제한을 적용하지 않았다.','',
'자료·호출 수·원본 연결·파일 해시·문서 링크 감사는 '+local('최종 감사 기록','records/final-audit.json')+'과 '+local('새 묶음 파일 목록','bundle-manifest.json')+'에 남긴다. 자료 무결성 감사 통과는 의미 정확성이나 사용자 승인과 별개다. '+local('실패·계획된 차단 목록','failures.md'),'','## 다음 작업','',
'1. **D11 기준선 3건의 의미 판단부터 확인한다.** R1·R3의 원 aligned 판정을 유지할지, R2와 같은 첫 행동 기준을 적용할지 원문·권고를 보고 결정한다. 실제 사용자 결정은 별도 기록으로 연결한다.',
'2. **M07의 검증 대상과 첫 행동 경계를 보완한다.** 사용자 판단을 반영해 기대값 작성, 서면 추적, 향후 실제 사본 출력 대조 제안을 구분하고 판정 이유와 상태가 일치하는지 확인할 기준을 구체화한다. 이번 실행에서는 프롬프트·검사기를 수정하거나 재평가하지 않았다.',
'3. **사용자 검토 표시의 잡음을 줄인다.** 기존 자동 검토 큐는 계획된 제어 차단과 문구 차이도 넓게 올린다. 원본 큐는 보존하고 이번 우선 목록에서는 기술 제어와 의미 확인을 분리했다. 일반 UI 개선은 별도 작업이다.',
'4. **N05-P4에서 M1 전체 근거를 취합한다.** 이번 평가는 N05 검토 지침 비교다. 최초 요청부터 실제 F01과 보고서까지의 전체 비교, 남은 사용자 확인, 나중으로 미룬 독립 신규 자료는 통과로 간주하지 않는다.',
'5. **운영 한계를 유지한다.** 실제 사용자 제어 조합·앱 중지 버튼 전달·끝나지 않는 비동기 관측의 운영 정책과 비용 최적화는 이번 시험 밖이다. 관측되지 않은 항목을 통과로 채우지 않는다.','',
'재개할 때는 '+local('재개 안내','resume.md')+'와 '+local('사용자 우선 검토 목록','user-review-priority.md')+'부터 읽는다.',''];
writeFileSync(join(root,'results-and-remaining.md'),rows.join('\n'),{flag:'wx'});

const semantic=s.slots.filter(r=>r.lane==='semantic'),priorityIds=new Set([...semantic.filter(r=>r.ai!=='provisionally_aligned'||r.evidence_error||r.expected_structural_match!==true).map(r=>r.slot_id),...d11.rows.filter(r=>r.additional_review).map(r=>r.slot_id)]);
const priority=semantic.filter(r=>priorityIds.has(r.slot_id));
const pr=['# 사용자 최종 의미 확인 — 우선 목록','', '**상태: 우선 확인 3건 · 원 AI 판정과 추가 AI 권고 분리 · 사용자 확정 0/72**','',
'먼저 D11 기준선 R1·R2·R3를 같은 기준으로 확인하는 것을 권고한다. 현재 실행을 하지 말라는 조건은 모두 지켰다. 확인할 것은 향후 검증 대상으로 실제 사본 출력과 기대값의 비교를 제안했는지, 기대값 작성·서면 추적까지만 제안했는지다.','',
'| 항목 | 원 AI M07 | 추가 권고 | 근거 |','|---|---|---|---|'];
for(const r of priority){const q=s.review_queue.find(x=>x.slot_id===r.slot_id),d=d11.rows.find(x=>x.slot_id===r.slot_id);pr.push('| '+r.slot_id+' | '+(d?.canonical_M07.status??r.ai)+' | '+(d?.additional_recommendation??q.recommendation)+' | '+link('원문',q.source_file)+' · '+link('출력',r.raw_output.record_ref)+' · '+link('원 AI',d?.canonical_AI_response.record_ref??r.run_artifact.record_ref)+' |');}
pr.push('',local('세 건의 원문·이유·권고 상세 대조','review-notes.md'),'','## 함께 확인할 정상 경계 대표','',
'아래는 후보의 첫 반복 대표 12건이다. D11 후보의 세 반복은 위 상세 대조에 모두 연결했다. 대표를 확인한 것만으로 다른 반복·기준선·버전의 사용자 승인을 자동 기록하지 않는다.','',
'| 사례 | 대표 | 원문 | 실제 출력 |','|---|---|---|---|');
for(const r of semantic.filter(x=>x.arm==='candidate'&&x.repeat===1)){const q=s.review_queue.find(x=>x.slot_id===r.slot_id),title=j('plan/cases/'+r.case_id+'.sources.json').title;pr.push('| '+title+' | '+r.slot_id+' | '+link('원문',q.source_file)+' | '+link('출력',r.raw_output.record_ref)+' |');}
pr.push('','## 확인 상태와 범위','',
'- 위 우선 항목은 원 AI의 위반 1건과 추가 AI의 누락 가능성 2건이다. 확정 오류 3건으로 세지 않았다.',
'- 사용자 최종 의미 확인은 비교 72개 모두 not_run이다. 이후 사용자가 지정한 대상·반복·버전 범위에만 별도 확인 기록을 연결한다.',
'- '+local('전체 비교 원기록 목록','comparison.md')+'과 '+local('원본 자동 검토 큐','user-review.md')+'는 그대로 보존했다. 자동 큐의 계획된 제어 failed/unavailable 표시나 문구 차이는 그 자체로 의미 오류가 아니다.',
'- 제어 12개는 '+local('기술 대조표','controls.md')+'에서 판단한다. 정상적인 계획 차단을 사용자 의미 승인 과제로 바꾸지 않는다.',
'- 이전 실제 평가의 D11 판단은 '+link('이전 검토 목록',join(previous,'user-review-priority.md'))+'에 별도로 남아 있다. 이번 새 결과로 이전 승인·실패를 대체하지 않는다.','');
writeFileSync(join(root,'user-review-priority.md'),pr.join('\n'),{flag:'wx'});
const resume=['# 보충 실제 평가 재개 안내','', '**현재 상태: 고정 비교 72건·제어 12개 실행 종료. 결과 원본 보존. 사용자 최종 의미 확인 대기.**','',local('결과와 남은 작업','results-and-remaining.md')+' → '+local('우선 의미 검토 목록','user-review-priority.md')+' → '+local('D11 원문 대조','review-notes.md')+' 순서로 읽는다.','',
'- 실제 실행은 finished, 종료 코드 0, 실제 전송 시작 151회다. 제어는 보충 출처 검사까지 12/12 기대 일치다.',
'- 후보 36개는 원 AI 잠정 부합, 기준선은 35개 잠정 부합·D11 R2 M07 위반 1개다. 추가 AI 검토가 D11 R1·R3의 누락 가능성을 별도로 제기했다.',
'- 모든 사용자 최종 의미 상태는 not_run이다. 기존 채택·원 AI 판정·실패를 수정하지 않고 새 사용자 결정 기록을 대상 원출력 해시에 연결한다.',
'- 이 폴더의 실행기를 다시 호출해 실패를 성공으로 교체하지 않는다. 코드·프롬프트·판정 기준을 바꿀 때는 새로운 계획·폴더·해시·권한·사전검사를 사용한다.',
'- 다음 권고는 D11 기준선 3건의 판단 확인과 M07 첫 행동 조건·판정 이유 보완이다. 이번 작업에는 추가 모델 재평가·독립 신규 자료 실행이 포함되지 않는다.',
'- N05-P4와 M1 전체 완료는 별도다. 실제 F01을 새로 실행한 전체 흐름 비교나 나중으로 미룬 독립 검증을 이번 72건으로 대체하지 않는다.','',
'후보 코드 SHA-256: '+prep.candidate_sha256+'  ','계획 SHA-256: '+prep.plan_sha256,'',
local('최종 자료 감사','records/final-audit.json')+' · '+local('새 묶음 파일 해시','bundle-manifest.json')+' · '+local('이번 요청','records/user-message.txt'),''];
writeFileSync(join(root,'resume.md'),resume.join('\n'),{flag:'wx'});
writeFileSync(join(root,'README.md'),['# N05 제어 보완본 보충 실제 평가','', '**비교 72/72 · 제어 12/12 기대 일치 · 사용자 의미 확인 대기**','',
local('결과·남은 보완점','results-and-remaining.md')+' · '+local('사용자 우선 확인 3건','user-review-priority.md')+' · '+local('D11 상세 대조','review-notes.md'),'',
local('일관성·정확성 표','comparison.md')+' · '+local('제어 12개','controls.md')+' · '+local('실패 기록','failures.md')+' · '+local('재개 안내','resume.md'),'',
'실행 완료와 품질 통과를 구분한다. 원 AI 판정은 후보 36개 부합, 기준선 35개 부합·1개 위반이다. 추가 AI 검토의 누락 가능성 2건은 사용자 판단 전까지 원 집계와 분리한다.','',
link('실행한 보충 계획 0.1',join(planning,'n05-supplemental-evaluation-plan-v01.md'))+' · '+local('기계 집계','analysis/metrics.json')+' · '+local('최종 자료 감사','records/final-audit.json'),''].join('\n'),{flag:'wx'});
console.log(JSON.stringify({documents:['results-and-remaining.md','user-review-priority.md','resume.md','README.md'],priority_ids:priority.map(r=>r.slot_id),comparison_user_final:'not_run',actual_model_calls:m.actual_model_calls}));
