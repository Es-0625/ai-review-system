from pathlib import Path
import hashlib,json,math
import pymupdf as pdf
ROOT=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
bundle=read(ROOT/'asset-bundle.json');manifest=read(ROOT/'assets/manifest.json')
checks={};errors=[]
def check(k,v):checks[k]=bool(v);errors.extend([] if v else [k])
check('all_asset_hashes',all(sha(ROOT/f['path'])==f['sha256'] for f in manifest['files']))
text_results=[]
for row in bundle['documents']:
 with pdf.open(ROOT/row['path']) as d:
  text=''.join(p.get_text() for p in d)
  text_results.append({'doc_id':row['doc_id'],'pass':text.strip()==row['expected_text'].strip() and not d.is_encrypted and len(d)==1 and (ROOT/row['path']).stat().st_size<=5*1024*1024})
check('120_exact_pdf_extractions',len(text_results)==120 and all(r['pass'] for r in text_results))
unsupported_results=[]
for row in bundle['unsupported_inputs']:
 with pdf.open(ROOT/row['path']) as d:
  passed=d.needs_pass if row['expected_error']=='UNSUPPORTED_ENCRYPTED' else not ''.join(p.get_text() for p in d).strip()
  unsupported_results.append({'input_id':row['input_id'],'pass':bool(passed)})
check('12_unsupported_fixtures',len(unsupported_results)==12 and all(x['pass'] for x in unsupported_results))
docs={r['doc_id']:r for r in bundle['documents']};tasks={t['task_id']:t for t in bundle['tasks']}
check('document_and_task_ids_unique',len(docs)==120 and len(tasks)==72)
check('gold_documents_owned_and_query_present',all(all(d in docs and docs[d]['owner']==t['actor'] and t['query'].split()[0] in docs[d]['expected_text'] for d in t['accepted_document_ids']) for t in tasks.values()))
packet=read(ROOT.parent/'2026-11-11-02/case-unavailable/case-packet.json');e={x['id']:x['records'] for x in packet['evidence']}
counts={};masks={}
for arm,rows in bundle['recorded_outputs'].items():
 check(arm+'_all_tasks_once',len(rows)==len(tasks) and [r['task_id'] for r in rows]==list(tasks))
 check(arm+'_output_ids_owned',all(r['top1_document_id'] in docs and docs[r['top1_document_id']]['owner']==tasks[r['task_id']]['actor'] for r in rows))
 mask=''.join('1' if r['top1_document_id'] in tasks[r['task_id']]['accepted_document_ids'] else '0' for r in rows)
 masks[arm]=mask;counts[arm]={'numerator':mask.count('1'),'denominator':len(mask),'rate':mask.count('1')/len(mask)}
 check(arm+'_mask_matches_declared_e2',mask==e['E2-A']['success_masks'][arm])
meta_counts={k:sum(r['gold'][k]==r['recorded_ai_response'][k] for r in bundle['metadata']) for k in ['title','category','tags']}
check('metadata_matches_declared_e3',meta_counts=={'title':114,'category':114,'tags':112})
check('24_update_vectors_complete',len(bundle['updates'])==24 and all(r['doc_id'] in docs and r['expected_version']==2 and r['recorded_reflection_seconds']<=10 for r in bundle['updates']))
check('16_access_recovery_vectors_complete',len(bundle['access_recovery_scenarios'])==16 and all(r['input'] and r['observed']==r['expected'] for r in bundle['access_recovery_scenarios']))
result={'pass':all(checks.values()),'scope':'Artifact structure/extraction and consistency of authored recorded fixtures only. No service, live inference, user timing, cost or security execution.','checks':checks,'errors':errors,'pdf_extraction':text_results,'unsupported_inputs':unsupported_results,'search_counts':counts,'masks':masks,'metadata_counts':meta_counts}
(ROOT/'asset-validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Every generated page uses the same plain five-line template. Render a legible contact sheet
# covering first/last and each category plus an image-only unsupported fixture.
from PIL import Image,ImageDraw
sample_ids=['D001','D002','D003','D060','D119','D120']
canvas=Image.new('RGB',(3*420,2*340),'#eeeeee')
for idx,ident in enumerate(sample_ids):
 with pdf.open(ROOT/f'assets/pdf/{ident}.pdf') as d:
  pix=d[0].get_pixmap(matrix=pdf.Matrix(1.5,1.5),clip=pdf.Rect(0,0,595,430));im=Image.open(__import__('io').BytesIO(pix.tobytes('png')));im.thumbnail((410,300))
  x=(idx%3)*420;y=(idx//3)*340;canvas.paste(im,(x,y+25));ImageDraw.Draw(canvas).text((x+8,y+5),ident,fill='black')
canvas.save(ROOT/'pdf-fixture-preview.png')
print(json.dumps({'pass':result['pass'],'checks':len(checks),'errors':errors,'search_counts':counts,'metadata_counts':meta_counts},ensure_ascii=False))
raise SystemExit(0 if result['pass'] else 1)
