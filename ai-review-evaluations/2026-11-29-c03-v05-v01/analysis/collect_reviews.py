"""Audit independent semantic drafts and create user-facing comparisons without adoption."""
from pathlib import Path
from collections import Counter
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
LABELS={'provisionally_aligned','violation','undetermined'}
CRITERIA=[f'M{i:02d}' for i in range(1,9)]
def read(rel):return json.loads((ROOT/rel).read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def text(value):return str(value).replace('|','\\|').replace('\n','<br>')
def pointer(value,ref):
    if ref=='':return value
    if not isinstance(ref,str) or not ref.startswith('/'):raise ValueError('Invalid JSON pointer')
    for part in ref[1:].split('/'):
        part=part.replace('~1','/').replace('~0','~')
        if isinstance(value,list):
            if not part.isdigit() or (len(part)>1 and part[0]=='0'):raise ValueError('Invalid array pointer')
            value=value[int(part)]
        else:value=value[part]
    return value
def total_label(rows):
    values={row['ai_result'] for row in rows}
    return 'violation' if 'violation' in values else 'undetermined' if 'undetermined' in values else 'provisionally_aligned'
def main():
    assignment=read('analysis/review-assignment.json');plan=read('data/replay-plan.json')
    summary=read('execution/summary.json')
    if sha(ROOT/assignment['rules_ref'])!=assignment['rules_sha256']:raise ValueError('Review rules changed')
    slots={s['replay_id']:s for s in plan['schedule']}
    artifacts={};errors=[];units=[];missing=[]
    for rid,slot in slots.items():
        folder=ROOT/'execution'/rid
        if not (folder/'result.json').is_file():
            artifacts[rid]={'slot':slot,'observed':False};continue
        result=read(f'execution/{rid}/result.json');raw=folder/'output.raw.json'
        inp=read(f'execution/{rid}/input.raw.json')
        try:out=json.loads(raw.read_text(encoding='utf-8')) if raw.is_file() else None
        except (ValueError,UnicodeError):out=None
        artifacts[rid]={'slot':slot,'result':result,'input':inp,'output':out,'observed':raw.is_file(),'input_sha256':sha(folder/'input.raw.json'),'output_sha256':sha(raw) if raw.is_file() else None}
    for reviewer,ids in assignment['assignments'].items():
        for rid in ids:
            rel=f'analysis/reviews/{reviewer}/{rid}.json';file=ROOT/rel
            if not file.is_file():missing.append({'reviewer_id':reviewer,'replay_id':rid});continue
            unit_errors=[]
            try:
                review=read(rel);art=artifacts[rid];result=art['result']
                for key,expected in [('reviewer_id',reviewer),('replay_id',rid),('input_sha256',art['input_sha256']),('output_sha256',art['output_sha256']),('automatic_status',result['automatic_status']),('expectation_status',result['expectation_status']),('user_final_status','not_run')]:
                    if review.get(key)!=expected:unit_errors.append(f'{key} mismatch')
                rows=review.get('rows',[])
                if len(rows)!=8 or sorted(row.get('criterion_id','') for row in rows)!=CRITERIA:unit_errors.append('Exactly M01–M08 required')
                sources={s['id']:{line['n'] for line in s['lines']} for s in art['input']['sources']}
                for row in rows:
                    if row.get('ai_result') not in LABELS or not isinstance(row.get('reason'),str) or not row['reason'].strip():unit_errors.append('Invalid label/reason')
                    if not isinstance(row.get('source_refs'),list) or not row['source_refs']:unit_errors.append('Source references missing')
                    for ref in row.get('source_refs',[]):
                        start,end=ref.get('line_start'),ref.get('line_end');lines=sources.get(ref.get('source_id'),set())
                        if type(start) is not int or type(end) is not int or start>end or not set(range(start,end+1))<=lines:unit_errors.append('Source reference does not exist')
                    if not isinstance(row.get('output_refs'),list):unit_errors.append('Output references must be an array')
                    for ref in row.get('output_refs',[]):
                        try:pointer(art['output'],ref)
                        except (ValueError,KeyError,IndexError,TypeError):unit_errors.append(f'Output pointer absent: {ref}')
                    if art['output'] is not None and not row.get('output_refs'):unit_errors.append('Parsed output needs a pointer')
                if review.get('ai_result')!=total_label(rows):unit_errors.append('Top semantic label mismatch')
                units.append({'reviewer_id':reviewer,'replay_id':rid,'review_ref':rel,'validation_status':'failed' if unit_errors else 'passed','review':review})
            except Exception as error:unit_errors.append(str(error))
            if unit_errors:errors.append({'reviewer_id':reviewer,'replay_id':rid,'errors':unit_errors})
    valid=[u for u in units if u['validation_status']=='passed']
    all_rows=[row for u in valid for row in u['review']['rows']]
    by_output={rid:[u for u in valid if u['replay_id']==rid] for rid in slots}
    cross=[]
    for case in assignment['cross_cases']:
        for rep in [1,2,3]:
            rid=f'DEV-{case}-R{rep}-T001';reviews=by_output[rid]
            row_labels={c:{u['reviewer_id']:next(row['ai_result'] for row in u['review']['rows'] if row['criterion_id']==c) for u in reviews} for c in CRITERIA}
            cross.append({'replay_id':rid,'M05_labels':row_labels['M05'],'M05_agreement':len(row_labels['M05'])==3 and len(set(row_labels['M05'].values()))==1,'all_criteria_labels':row_labels,'different_criteria':[c for c,labels in row_labels.items() if len(labels)==3 and len(set(labels.values()))>1]})
    report={'date':'2026-11-29','timezone':'Asia/Seoul','kind':'c03_semantic_comparison','validation_status':'passed' if len(valid)==54 and not errors and not missing else 'failed','planned_unique_outputs':36,'planned_review_units':54,'planned_meaning_rows':432,'observed_review_units':len(units),'valid_review_units':len(valid),'review_label_counts':dict(Counter(u['review']['ai_result'] for u in valid)),'row_label_counts':dict(Counter(row['ai_result'] for row in all_rows)),'observed_meaning_rows':len(all_rows),'unique_outputs_with_violation':sorted(rid for rid,us in by_output.items() if any(u['review']['ai_result']=='violation' for u in us)),'unique_outputs_with_undetermined':sorted(rid for rid,us in by_output.items() if any(u['review']['ai_result']=='undetermined' for u in us)),'cross_M05_agreement':sum(row['M05_agreement'] for row in cross),'cross_denominator':9,'cross_rows':cross,'validation_errors':errors,'missing_reviews':missing,'user_final_status':'not_run','user_confirmed_outputs':0,'semantic_review_model_usage':'Not measured by target-model transport; excluded from target usage totals.'}
    outputs={}
    lines=['# C03 보완안 0.3 적용본 AI 의미 대조표','','2026-11-29 · Asia/Seoul. AI 초안은 잠정 판단이며 사용자 최종 판정은 모든 출력에서 `not_run`이다.','','| 항목 | 관측/계획 |','|---|---:|',f'| 유효 검토 단위 | {len(valid)}/54 |',f'| 의미 행 | {len(all_rows)}/432 |',f'| 교차 9출력의 M05 라벨 일치 | {report["cross_M05_agreement"]}/9 |','',f'검토 단위 라벨: {text(report["review_label_counts"])}. 의미 행 라벨: {text(report["row_label_counts"])}. 같은 원인을 여러 행·검토자가 지적하므로 독립 오류 개수로 합산하지 않는다.','','| 출력 | 검토자별 잠정 판단 | 실제 자동/기대 | 사용자 최종 |','|---|---|---|---|']
    queue=['# 사용자 최종 의미 검토 목록','','2026-11-29 · Asia/Seoul. 아래 상태는 전부 **미확인(not_run)** 이다. AI 검토 적합이나 검토자 다수결을 사용자 승인으로 처리하지 않았다. U05=A안 선택을 다시 요청하는 목록이 아니라, 그 기준을 실제 출력에 적용한 판단을 확인하는 목록이다.','','먼저 필드 불일치·AI 위반·검토자 차이가 있는 출력을 확인하고, 나머지의 잠정 적합도 확인할 수 있다. 각 상세 페이지에 사용자 원문, 모델 완료 조건·질문, 실제 검사 보고서와 검토자별 이유를 함께 배치했다. 응답은 `사례/반복 — M항목 — 동의·수정·판단 보류 — 이유`처럼 주면 확인한 범위만 후속 문서에 반영할 수 있다.','','| 출력 | 우선 검토 사유 | 최종 판단 |','|---|---|---|']
    cross_index={r['replay_id']:r for r in cross}
    for rid,slot in slots.items():
        art=artifacts[rid];reviews=by_output[rid];result=art.get('result',{});out=art.get('output')
        labels=', '.join(f'{u["reviewer_id"]}: {u["review"]["ai_result"]}' for u in reviews) or 'not_run'
        flags=[]
        if result.get('automatic_status')!='passed':flags.append('자동 검사 '+result.get('automatic_status','not_run'))
        if result.get('expectation_status')!='passed':flags.append('기대 필드 '+result.get('expectation_status','not_run'))
        if any(u['review']['ai_result']=='violation' for u in reviews):flags.append('AI 의미 위반')
        if any(u['review']['ai_result']=='undetermined' for u in reviews):flags.append('AI 판단 유보')
        if cross_index.get(rid,{}).get('different_criteria'):flags.append('검토자 차이 '+','.join(cross_index[rid]['different_criteria']))
        packet=f'review-packets/{rid}.md'
        lines.append(f'| [{rid}]({packet}) | {labels} | {result.get("automatic_status","not_run")} / {result.get("expectation_status","not_run")} | not_run |')
        queue.append(f'| [{rid}]({packet}) | {text("; ".join(flags) or "잠정 적합 확인")} | 미확인 |')
        packet_lines=[f'# {rid} — 사용자 의미 검토','','**사용자 최종 상태: not_run.** 아래 AI 판단은 잠정 결과다. 원출력을 수정하거나 채택하지 않았다.','',f'[원입력](../../execution/{rid}/input.raw.json) · [원출력](../../execution/{rid}/output.raw.json) · [실제 검사 결과](../../execution/{rid}/result.json)','','## 제공된 가상 원문','']
        for source in art.get('input',{}).get('sources',[]):
            packet_lines += [f'**{source["id"]} / {source["kind"]}**','']+[f'> L{line["n"]}: {line["text"]}' for line in source['lines']]+['']
        if out is not None:
            packet_lines+=['## 실제 모델 판단','',f'자동 검사: {result["automatic_status"]}. 기대 필드 비교: {result["expectation_status"]}.','',f'범위: `{json.dumps(out.get("scope"),ensure_ascii=False)}`',f'진행 판단: `{json.dumps(out.get("decision"),ensure_ascii=False)}`','']
            for field in ['goal','background','expected_result','use_context','scope_in','scope_out','key_conditions','done_criteria']:
                packet_lines += [f'**{field}**','']+[f'- {item["id"]}: {item["text"]} (`{item["basis"]}`)' for item in out.get('summary',{}).get(field,[])]+['']
            packet_lines+=['| 완료 조건 | 상태 | 실제 이유 |','|---|---|---|']+[f'| {item["id"]} | {item["result"]} | {text(item["reason"])} |' for item in out.get('completion',[])]+['','**실제 질문**','']
            packet_lines += [f'- {q["id"]}: {q["text"]} — {q["purpose"]}' for q in out.get('questions',[])] or ['질문 없음.']
            packet_lines+=['','**실제 미확인 목록**','','| ID | 유형 / 상태 / 차단 여부 | 내용 |','|---|---|---|']+[f'| {u["id"]} | {u["kind"]} / {u["status"]} / {u["blocking"]} | {text(u["description"])} |' for u in out.get('unknowns',[])]+['']
            packet_lines += ['','**기대값 불일치**','']+[f'- {text(m["field"])}: 기대 `{m["expected"]}` / 실제 `{m["actual"]}`' for m in (result.get('expectation_report') or {}).get('mismatches',[])]+['']
        else:packet_lines+=['실제 출력이 없거나 파싱되지 않아 내용을 추정하지 않는다.','']
        packet_lines+=['## 독립 검토 초안','']
        for unit in reviews:
            review=unit['review'];packet_lines+=[f'### 검토자 {unit["reviewer_id"]}','',f'[보존한 JSON](../../{unit["review_ref"]}) · 잠정 판단: {review["ai_result"]}','','| 기준 | AI 판단 | 근거와 이유 |','|---|---|---|']
            for row in review['rows']:
                refs=', '.join(f'{r["source_id"]}:L{r["line_start"]}–{r["line_end"]}' for r in row['source_refs'])
                packet_lines.append(f'| {row["criterion_id"]} | {row["ai_result"]} | {text(row["reason"])}<br>원문 {refs}<br>출력 {text(", ".join(row["output_refs"]))} |')
            packet_lines+=['']
        packet_lines+=['## 사용자 확인 기록','','현재 미확인. 확인한 M항목과 동의·수정·판단 보류, 그 이유를 새 기록으로 남긴다. 빈칸을 승인으로 간주하지 않는다.','']
        outputs[f'docs/{packet}']='\n'.join(packet_lines)
    lines+=['','## 교차 검토 차이','','| 출력 | A/B/C M05 | M05 일치 | 다른 M행 차이 |','|---|---|---|---|']
    for row in cross:lines.append(f'| {row["replay_id"]} | {text(row["M05_labels"])} | {row["M05_agreement"]} | {", ".join(row["different_criteria"]) or "없음"} |')
    lines+=['','라벨 일치는 의미 정답의 증거가 아니다. 개별 이유·원문 연결과 사용자 최종 확인이 남는다. [사용자 검토 목록](user-review-items.md)에서 확인한다.','']
    outputs['docs/semantic-comparison.md']='\n'.join(lines)
    outputs['docs/user-review-items.md']='\n'.join(queue)+'\n'
    outputs['analysis/semantic-metrics.json']=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
    if any((ROOT/rel).exists() for rel in outputs):raise FileExistsError('Refusing to overwrite an analysis artifact')
    for rel,content in outputs.items():
        path=ROOT/rel;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('x',encoding='utf-8',newline='\n') as handle:handle.write(content)
    print(json.dumps({k:report[k] for k in ['validation_status','valid_review_units','observed_meaning_rows','review_label_counts','row_label_counts','cross_M05_agreement','validation_errors','missing_reviews']},ensure_ascii=False))
    return int(report['validation_status']!='passed')
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
