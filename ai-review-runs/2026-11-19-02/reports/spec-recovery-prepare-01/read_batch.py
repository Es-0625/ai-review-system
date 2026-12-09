"""Display bounded saved response packets for manual semantic reading."""
from pathlib import Path
import json,sys
p=Path(__file__).resolve().parent/'prepared.json';x=json.loads(p.read_text('utf8'))
start=int(sys.argv[1]);end=int(sys.argv[2])
for row in x['rows'][start-1:end]:
    t=row['task'];r=row['response'];f=row['focus']
    print('\n'+t['task_id']+' '+t['query'])
    print('FORM',t['question_form'],'STATE',t['requested_state'],'SCOPE',f.get('requested_scope'),'ANSWERABLE',t['answerability'],'GOLD',t['accepted_document_ids'],'RANK',r['rank'])
    print('RATIONALE',t['gold_rationale'])
    for lane in ('results','conflicts'):
        for item in r['data'].get(lane,[]):
            print(lane,item['doc_id'])
            for i,e in enumerate(item['evidence']):print(i,json.dumps(e,ensure_ascii=False,separators=(',',':')))
