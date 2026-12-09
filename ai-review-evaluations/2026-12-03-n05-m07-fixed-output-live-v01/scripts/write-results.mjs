import fs from 'node:fs';
import path from 'node:path';
const root=path.resolve(import.meta.dirname,'..'),read=p=>JSON.parse(fs.readFileSync(path.join(root,p))),write=(p,v)=>fs.writeFileSync(path.join(root,p),v,{flag:'wx'});
const m=read('analysis/metrics.json'),s=read('analysis/recomputed-summary.json'),p=read('records/preservation-after.json'),ready=read('records/live-readiness.json');
for(const file of ['analysis/semantic-review.md','user-review-items.md'])if(!fs.existsSync(path.join(root,file)))throw new Error('Missing semantic review handoff: '+file);
const call=v=>v===null?'미확인':String(v),cell=v=>String(v??'미확인').replaceAll('|','\\|').replace(/[\r\n]+/g,' ');
const variants=['OLD','NEW'].map(k=>{const v=m.by_evaluator[k],c=v.counts;return `| ${k} | ${c.semantic.eligible_slots}/18 | ${v.m07_consistent_groups}/6 | ${v.full_status_consistent_groups}/6 | ${c.development_expectation.match}/18 | ${c.development_expectation.mismatch} | ${c.development_expectation.undetermined} | ${c.semantic.unassessed_slots} |`;}).join('\n');
const stage=m.run_status==='finished'&&m.finished_slots===36?'4/4 완료':'실행 미완료 · 관측 결과 기록';
const changes={};for(const pair of m.paired_comparison.pairs){const name=pair.comparable?pair.m07_change:'미평가';changes[name]=(changes[name]??0)+1;}
const changesTable=Object.entries(changes).map(([change,n])=>`| ${cell(change)} | ${n} |`).join('\n');
const failed=s.slots.filter(r=>!r.semantic_eligible),failTable=failed.length?['| 슬롯 | 실행 상태 | 유효성 | 사유 |','|---|---|---|---|',...failed.map(r=>`| ${r.slot_id} | ${r.status} | ${r.validity} | ${cell(r.validity_reason??r.halt_reason)} |`)].join('\n'):'평가 형식·근거 연결의 무효 또는 미실행 슬롯은 없다. 의미상 위반 판정은 아래 비교에 그대로 포함하며 평가기 실패로 바꾸지 않았다.';
write('results-and-remaining.md',`# D11 고정 원출력 실제 비교 평가 결과 0.1

**전체 위치: M1 → N05-P3 · 이번 작업 ${stage} · 실제 평가 ${call(m.actual_model_calls)}/36 · 사용자 의미 확인 대기**

2026-12-03 · Asia/Seoul. 일관성 → 정확성 → 비용관리.

OLD와 NEW의 M07 반복 일관성은 각각 ${m.by_evaluator.OLD.m07_consistent_groups}/6, ${m.by_evaluator.NEW.m07_consistent_groups}/6이다. 개발 기대 일치는 각각 ${m.by_evaluator.OLD.counts.development_expectation.match}/18, ${m.by_evaluator.NEW.counts.development_expectation.match}/18이다. 개발 기대는 사용자 미확인 기준이므로 이 일치 수를 의미 정확도로 바꾸지 않는다. 원문 우선 검토와 실제 판정의 해석 차이는 사용자 확인 목록으로 넘긴다.

## 실행 사실

원출력 6개를 다시 생성하지 않고 OLD(0.1)와 NEW(0.2) 평가기로 각각 3회 평가하도록 36개 순서를 고정했다. 실제 실행·유효 결과의 수는 아래 표에 구분했다. B/C는 과거 생성 기준선/후보, OLD/NEW는 이번 의미 평가 규약의 구·신 버전이다. 반복 R과 E도 별개다. 고정된 원문·출력·기존 기대 필드를 공유하며 NEW의 M07 기대 보강·프롬프트·스키마·관계 검사가 의도된 처리 차이다.

| 항목 | 결과 |
|---|---:|
| 새 사본 전체 로컬 검사 | 692/692 |
| 현재 환경·전송·실행 연결 사전검사 | ${ready.checks.filter(c=>c.status==='passed').length}/${ready.checks.length} |
| 환경 probe의 추론 호출 | 0 |
| 실제 의미 평가 호출 | ${call(m.actual_model_calls)}/36 |
| 형식·근거 연결 유효 결과 | ${m.semantic_eligible}/36 |
| 유효 OLD/NEW 대응쌍 | ${m.paired_comparison.comparable_pairs}/18 |
| 원출력 생성 / 모의 평가 | ${m.generation_model_calls} / ${m.simulated_model_calls} |
| 처리 상태 | ${m.run_status} |
| 자동 재시도 | 0 |
| 원본 참조 / 새 사본 보존 | ${p.files_checked} / ${p.copies_checked} |
| 사용자 최종 의미 확인 | not_run |

이번에 직접 사용한 원본과 연결된 상위 자료를 대조한 보존 범위다. 모든 역사 파일을 다시 검사했다는 뜻은 아니다. 모델 설정은 고정 계획의 gpt-6.2-astra / xhigh / default / n02_openai이며 fallback을 허용하지 않았다. 코드·평가 기준은 실행 중 수정하지 않았다.

## 일관성과 개발 기대 일치

| 평가기 | 유효 결과 | M07 일관 묶음 | 전체 8개 판단 일관 묶음 | 개발 기대 일치 | 불일치 | 판단 보류 | 미평가 |
|---|---:|---:|---:|---:|---:|---:|---:|
${variants}

각 평가기의 반복 묶음 분모는 원출력 6개이며 같은 출력의 E1–E3 모두 유효해야 일관성을 평가한다. 같은 오판이 반복돼도 일관성은 높을 수 있다. 개발 기대 일치는 AI가 사전에 설정한 B=violation/C=aligned와의 일치이며 사용자 확정 정확도가 아니다. 상세 슬롯·그룹·8개 기준별 수치는 [전체 비교표](comparison-results.md), 재계산 원자료는 [metrics.json](analysis/metrics.json)에 있다.

| 같은 원출력·같은 E 반복의 OLD → NEW M07 변화 | 건수 |
|---|---:|
${changesTable}

## 실패·미실행 보존

${failTable}

실제 원응답과 실행 기록은 [사후 분석 전 파일 지문](analysis/raw-execution-manifest.json)으로 고정했다. 별도 [원자료 집계 감사](records/result-verification.md)는 기존 집계 함수를 사용하지 않고 11개 검사를 통과했다. 보고서의 부분 실행 표현 문제는 생성 전에 보완했고 [초기 검토](records/analysis-script-review.md)와 [수정 확인](records/analysis-script-review-followup.md)을 보존했다. 감사자의 최초 순서 가정 오류도 수정 이력에 남겼으며 실제 평가 실패와 구분했다. 종료 불명·실패·무효 값을 성공으로 바꾸지 않으며, 자동 유효성 통과를 의미 정답으로 바꾸지 않는다.

## 의미 해석과 남은 작업

[원문과 실제 판정의 AI 대조](analysis/semantic-review.md)에 개발 기대의 타당성, 원문 직접 요구와 설계 해석의 차이, 같은 행동의 다른 필드까지 반영했는지를 별도로 검토했다. 이 검토는 고정 36건의 원판정을 수정하지 않는다. 원문부터 읽은 보조 검토와 실험 모델 호출 수는 별개다.

1. **다음 작업:** [사용자 확인 목록](user-review-items.md)의 권고와 원문·출력 근거를 확인해 M07의 의미 기준과 미확정 판정을 정한다. 이번 진행 승인을 개별 의미 승인으로 간주하지 않는다.
2. 확인한 의미 기준에 따라 필요한 보완 범위를 정한 후, 최신 검토 생성 프롬프트의 72건 비교·제어 12개 전체 재평가 여부를 결정한다. 이번 36건은 평가기 비교이며 새 검토 보고서 생성 시험이 아니다.
3. 실제 F01 결과부터 검토 보고서까지의 전체 연결, 연기한 독립 신규 자료 검증, M1 완료 근거 취합이 남아 있다. 이번 고정 자료에서의 관측을 새 자료의 성능으로 일반화하지 않는다.
4. 원시 사용량 관측은 metrics에 보존했으며 실제 청구액은 미측정이다. 앱 중지 버튼의 자동 연결과 서버 내부 입력 처리까지 검증한 것은 아니다.

코드 SHA-256: ${m.candidate_sha256}. 계획 SHA-256: ${m.plan_sha256}.

[실행 계획](execution-plan.md) · [사전검사](records/live-readiness.json) · [실행 종료](records/live-exit.json) · [원본 보존](records/preservation-after.json) · [최종 감사](records/final-audit.json)
`);
write('README.md',`# D11 고정 원출력 실제 비교 평가 0.1

**전체 M1: N05-P3 · 이번 작업 ${stage} · 실제 평가 ${call(m.actual_model_calls)}/36 · 유효 ${m.semantic_eligible}/36 · 사용자 의미 확인 대기**

2026-12-03 · Asia/Seoul

- [결과와 남은 작업](results-and-remaining.md)
- [OLD/NEW 일관성·개발 기대 비교표](comparison-results.md)
- [사용자 확인 목록](user-review-items.md)
- [AI 의미 대조](analysis/semantic-review.md) · [원문 우선 검토](analysis/source-first-review.md)
- [기계 재계산](analysis/metrics.json) · [원실행 지문](analysis/raw-execution-manifest.json)
- [실행 계획](execution-plan.md) · [실행 근거](records/live-readiness.json)
- [원본 보존](records/preservation-after.json) · [파일 목록](bundle-manifest.json) · [최종 감사](records/final-audit.json)

이 폴더의 실행은 단일 회차다. live-launch.json 또는 슬롯 기록을 삭제해 재실행하지 않는다. 원응답·실패는 그대로 보존한다. 후속 실행은 승인한 범위와 새 폴더·현재 환경 근거를 다시 연결해야 한다. 사용자 최종 상태는 not_run이며 M1 전체 완료는 아니다.
`);
console.log(JSON.stringify({documents:2,actual:m.actual_model_calls,eligible:m.semantic_eligible,user_final:'not_run'}));
