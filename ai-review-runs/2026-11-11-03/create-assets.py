from pathlib import Path
import copy,hashlib,json,platform
import pymupdf as pdf
from importlib.metadata import version
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'2026-11-11-02/case-unavailable/case-packet.json'
ASSETS=ROOT/'assets'
def save(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (ASSETS/'manifest.json').exists()
ASSETS.mkdir(exist_ok=True)
packet=json.loads(SOURCE.read_text(encoding='utf-8-sig'));e={x['id']:x['records'] for x in packet['evidence']}
docs=[];meta=[]
font='C:/Windows/Fonts/malgun.ttf'
for i in range(1,121):
 ident=f'D{i:03d}';owner=f'P{(i-1)//10+1:02d}';category=['업무보고','회의록','정산내역'][(i-1)%3]
 title=f'가상 업무 문서 {i:03d}';tags=[f'프로젝트{i:03d}',category]
 body=f'{title}\n소유 계정: {owner}\n식별 단서: 프로젝트{i:03d}\n분류: {category}\n이 문서는 시험용 합성 자료이며 실제 고객 정보가 없습니다.'
 doc=pdf.open();page=doc.new_page(width=595,height=842)
 page.insert_text((50,70),body,fontname='FixtureKorean',fontfile=font,fontsize=12,lineheight=1.7)
 doc.set_metadata({'title':title,'author':'Synthetic test fixture','subject':'DOC-203 synthetic content'})
 doc.subset_fonts();dest=ASSETS/f'pdf/{ident}.pdf';dest.parent.mkdir(exist_ok=True)
 doc.save(dest,garbage=4,deflate=True);doc.close()
 docs.append({'doc_id':ident,'owner':owner,'version':1,'path':dest.relative_to(ROOT).as_posix(),'filename':ident+'.pdf','mime':'application/pdf','expected_text':body,'sha256':sha(dest)})
 meta.append({'doc_id':ident,'version':1,'gold':{'title':title,'category':category,'tags':tags},'recorded_ai_response':{'title':title if i<=114 else '잘못된 제목','category':category if i<=114 else '미분류','tags':tags if i<=112 else ['잘못된 태그']},'provider_mode':'recorded_response_replay','not_live_inference':True})
unsupported=[]
for i in range(1,7):
 with pdf.open(ASSETS/f'pdf/D{i:03d}.pdf') as src:
  scan=pdf.open();page=scan.new_page(width=595,height=842);page.insert_image(page.rect,stream=src[0].get_pixmap(matrix=pdf.Matrix(1,1)).tobytes('png'))
  dest=ASSETS/f'unsupported/SCAN{i:02d}.pdf';dest.parent.mkdir(exist_ok=True);scan.save(dest,deflate=True);scan.close()
  unsupported.append({'input_id':f'SCAN{i:02d}','path':dest.relative_to(ROOT).as_posix(),'expected_error':'UNSUPPORTED_SCAN','expected_state':'rejected','sha256':sha(dest)})
  dest=ASSETS/f'unsupported/ENC{i:02d}.pdf';src.save(dest,encryption=pdf.PDF_ENCRYPT_AES_256,user_pw='synthetic-user',owner_pw='synthetic-owner')
  unsupported.append({'input_id':f'ENC{i:02d}','path':dest.relative_to(ROOT).as_posix(),'expected_error':'UNSUPPORTED_ENCRYPTED','expected_state':'rejected','sha256':sha(dest)})
tasks=[];outputs={arm:[] for arm in ['current','rule','candidate']}
for idx,task_id in enumerate(e['E2-A']['task_ids']):
 cohort=idx//6;num=cohort*10+idx%6+1;right=f'D{num:03d}';wrong=f'D{cohort*10+9:03d}'
 tasks.append({'task_id':task_id,'actor':f'P{cohort+1:02d}','query':f'프로젝트{num:03d} 문서','accepted_document_ids':[right],'correctness':'top1_document_id is in accepted_document_ids','exclude':False})
 for arm in outputs:
  ok=e['E2-A']['success_masks'][arm][idx]=='1'
  outputs[arm].append({'task_id':task_id,'top1_document_id':right if ok else wrong,'source':'synthetic_recorded_output','not_live_execution':True})
updates=[{'update_id':f'U{i:02d}','doc_id':f'D{i:03d}','base_version':1,'operation':'edit_metadata','payload':{'title':f'사용자 수정 제목 {i:03d}'},'expected_version':2,'expected_title':f'사용자 수정 제목 {i:03d}','recorded_reflection_seconds':3,'not_live_execution':True} for i in range(1,25)]
scenario_inputs=[
 {'actor':'P01','op':'get','doc_id':'D001'}, {'actor':'P02','op':'get','doc_id':'D001'},
 {'actor':None,'op':'get','doc_id':'D001'}, {'actor':'P02','op':'search','query':'프로젝트001'},
 {'actor':'P02','op':'edit','doc_id':'D001','title':'덮어쓰기'}, {'actor':'P02','op':'restore','doc_id':'D001'},
 {'actor':'P01','op':'get','doc_id':'D001','revoke_before_call':True}, {'actor':'P01','op':'ingest','doc_id':'D001','network':'disabled'},
 {'actor':'P01','op':'ingest','doc_id':'D001','interrupt_after':'store','retry_same_key':True}, {'actor':'P01','op':'ingest','doc_id':'D001','provider_error':'REPLAY_ENTRY_MISSING'},
 {'actor':'P01','op':'edit_then_undo','doc_id':'D001','title':'수정'}, {'actor':'P01','op':'edit_then_reprocess','doc_id':'D001','title':'사용자 확정'},
 {'actor':'P01','op':'delete_then_tick','doc_id':'D001','elapsed_seconds':86400}, {'actor':'P01','op':'backup_then_delete_restore','doc_id':'D001','elapsed_seconds':604800},
 {'actor':'P01','op':'snapshot_restore','doc_id':'D001'}, {'actor':'P01','op':'restore_corrupt_snapshot','doc_id':'D001'}]
scenarios=[{**s,'input':scenario_inputs[i],'observed_is_synthetic':True} for i,s in enumerate(e['E5']['tests'])]
assets={'documents':docs,'unsupported_inputs':unsupported,'tasks':tasks,'recorded_outputs':outputs,'metadata':meta,'updates':updates,'access_recovery_scenarios':scenarios,'time_records':e['E2-A']['time_components'],'cost_records':e['E4'],'observation_records':e['E1'],'identity':e['E2-A']['identity'],'provenance':'Materialized synthetic counterparts for case C. Outputs/times/costs are authored fixtures, not measurements of a built service.'}
for key,value in assets.items():save(ASSETS/(key+'.json'),value)
files=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(ASSETS.rglob('*')) if p.is_file()]
save(ASSETS/'manifest.json',{'synthetic':True,'files':files,'authoring_environment':{'python':platform.python_version(),'PyMuPDF':version('PyMuPDF')},'counts':{'valid_pdf':120,'scan_pdf':6,'encrypted_pdf':6,'tasks':72,'metadata':120,'updates':24,'access_recovery':16}})
save(ROOT/'asset-bundle.json',assets)
print(json.dumps({'created_pdf_files':132,'asset_files':len(files),'python':platform.python_version(),'PyMuPDF':version('PyMuPDF')}))
