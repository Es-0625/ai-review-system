/** Read-only audit of actual stored display/handoff artifacts; never changes model or AI judgments. */
import {readFile,readdir,writeFile} from 'node:fs/promises';
import {isDeepStrictEqual} from 'node:util';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {sha256} from '../candidate/src/artifacts.mjs';
import {inspectReviewEvidence} from '../candidate/src/review-status.mjs';
const root=fileURLToPath(new URL('../',import.meta.url)),rows=[];
const label=process.argv[2];if(!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(label??''))throw new Error('Unique audit label required');
const read=async file=>JSON.parse(await readFile(file));
const escape=v=>String(v).replaceAll('\r','\\r').replaceAll('\n','\\n').replaceAll('\u2028','\\u2028').replaceAll('\u2029','\\u2029');
for(const slot of (await readdir(path.join(root,'execution/slots'))).sort()){
  const folder=path.join(root,'execution/slots',slot);
  for(const name of (await readdir(folder)).filter(n=>/^E\d+\.result\.json$/.test(n)).sort()){
    const result=await read(path.join(folder,name));const report=result.modelReport??result.report;const packet=result.handoff_packet;const issues=[];
    const test=(ok,why)=>{if(!ok)issues.push(why);};
    const row={slot,event:name.slice(0,4),kind:result.kind,raw_task_ids:(result.output?.unknowns??[]).filter(u=>u.status==='open'&&!u.blocking).map(u=>u.id),status:'unavailable'};
    try{
      test(!!result.artifacts.display,'Persisted display missing');
      const display=await readFile(result.artifacts.display.record_ref,'utf8');test(display===result.display,'Display artifact differs from result');
      test(sha256(display)===result.artifacts.display.sha256,'Display artifact hash mismatch');
      test(result.presentation_check?.status==='passed','Actual presentation check missing/failed');
      const storedPacket=await read(result.artifacts.handoffPacket.record_ref);test(isDeepStrictEqual(storedPacket,packet),'Packet artifact differs from result');
      test(sha256(await readFile(result.artifacts.handoffPacket.record_ref))===result.artifacts.handoffPacket.sha256,'Packet artifact hash mismatch');
      const reviewed=report?.profile==='model_output'?await inspectReviewEvidence({report}):null;
      if(reviewed){test(isDeepStrictEqual(reviewed,report.review_status),'Reported AI state differs from bound record');test(reviewed.user_final.status==='not_run','User confirmation falsely completed');row.ai_state=reviewed.ai.status;}
      const visible=result.report?.profile==='model_output'?result.report.review_status:result.report?.last_model_review_status??(result.report?result.state?.accepted_review_status:null);
      const expectedAI={not_run:'미실시',provisionally_aligned:'잠정 일치',violation:'위반 발견',undetermined:'판단 유보',unavailable:'기록 확인 불가'}[visible?.ai?.status??'not_run'];
      test(display.split('\n').filter(l=>l.startsWith('AI 잠정 대조:')).join('\n')===`AI 잠정 대조: ${expectedAI}`,'AI display label mismatch or duplicate');
      test(display.split('\n').filter(l=>l.startsWith('사용자 최종 확인:')).join('\n')==='사용자 최종 확인: 미실시','Human display label mismatch or duplicate');
      if(result.report?.profile==='control_notice')test(display.includes(`상태 안내 형식 검사: ${result.report.automatic.status}`),'Notice check mixed with model check');
      const accepted=result.state?.accepted_output;
      const tasks=(accepted?.unknowns??[]).filter(u=>u.status==='open'&&!u.blocking);
      row.accepted_task_ids=tasks.map(t=>t.id);row.handed_off_task_ids=packet.verification_tasks.map(t=>t.id);row.handoff_eligible=packet.eligible;
      for(const t of tasks){
        for(const value of [`확인 과제 ${t.id} (비차단·미확인):`,escape(t.description),escape(t.impact),escape(t.resolution.detail),t.resolution.method])test(display.includes(value),`Task ${t.id} display missing: ${value}`);
        for(const ref of t.refs)test(display.includes(`${escape(ref.source_id)}:${ref.line_start}-${ref.line_end}`),`Task ${t.id} Ref not displayed`);
      }
      if(accepted&&!tasks.length)test(display.includes('현재 등록된 비차단 확인 과제: 없음'),'Empty-task state omitted');
      if(packet.eligible){
        test(result.kind!=='control_notice'&&result.state.control==='none'&&!result.state.pending_block&&!result.state.pending_change,'Blocked state permits handoff');
        test(report?.handoff?.eligible===true&&report?.automatic?.status==='passed'&&report?.adoption?.accepted===true,'Handoff report gate mismatch');
        test(reviewed?.ai?.status==='provisionally_aligned','Live evaluation handoff lacks completed AI comparison');
        test(accepted?.decision.status==='ready_for_review','Nonready handoff');
        test(isDeepStrictEqual(packet.verification_tasks,tasks),'Packet tasks omitted/changed/added');test(isDeepStrictEqual(packet.summary,accepted.summary),'Packet summary changed');
        test(isDeepStrictEqual(packet.review_status,report.review_status),'Packet review state differs');
        const source=packet.source,acceptance=await read(source.acceptance_record_ref);
        for(const key of ['request_id','turn_id','revision','input_sha256','output_sha256'])test(acceptance[key]===source[key],`Acceptance ${key} mismatch`);
        test(sha256(await readFile(acceptance.input_ref))===source.input_sha256,'Handoff input hash mismatch');test(sha256(await readFile(acceptance.output_ref))===source.output_sha256,'Handoff output hash mismatch');
        test(display.includes('인계 자료를 준비했습니다. 실제 전달·후속 실행은 아직 하지 않았습니다.'),'Prepared handoff display missing');
      }else{
        test(packet.source===null&&packet.summary===null&&packet.review_status===null&&packet.verification_tasks.length===0,'Blocked packet carries executable content');
        test(!display.includes('인계 자료를 준비했습니다'),'Blocked packet shown ready');
      }
      test(packet.actual_downstream_execution===false,'Packet claims real downstream execution');
      row.status=issues.length?'failed':'passed';
    }catch(error){issues.push(error.message);row.status='unavailable';}
    row.issues=issues;rows.push(row);
  }
}
const result={date:'2026-11-30',kind:'actual_display_handoff_audit',events:rows.length,passed:rows.filter(r=>r.status==='passed').length,failed:rows.filter(r=>r.status==='failed').length,unavailable:rows.filter(r=>r.status==='unavailable').length,
  events_with_accepted_tasks:rows.filter(r=>r.accepted_task_ids?.length).length,prepared_packets:rows.filter(r=>r.handoff_eligible).length,prepared_packets_with_tasks:rows.filter(r=>r.handoff_eligible&&r.handed_off_task_ids.length).length,
  semantic_completeness:'not_proven_by_automatic_projection_check',user_final_status:'not_run',rows};
await writeFile(path.join(root,'records',`presentation-handoff-audit-${label}.json`),JSON.stringify(result,null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({...result,rows:rows.filter(r=>r.status!=='passed')}));
