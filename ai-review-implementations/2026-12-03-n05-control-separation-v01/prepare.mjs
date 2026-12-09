import {readFileSync,writeFileSync,mkdirSync,existsSync,cpSync,readdirSync} from 'node:fs';
import {resolve,join,relative} from 'node:path';
import {createHash} from 'node:crypto';
const root=resolve(import.meta.dirname),main=resolve(root,'../..');
const sha=b=>createHash('sha256').update(b).digest('hex');
const source=join(main,'ai-review-evaluations/2026-12-03-n05-p3c-live-v01');
if(existsSync(join(root,'candidate'))||existsSync(join(root,'records/preparation.json')))throw new Error('Preparation already exists; do not overwrite');
mkdirSync(join(root,'records'),{recursive:true});
const sources=[
 {directory:source,manifest_sha256:'48c2791474ff131a453c64ba5480a25d01b74a2243ed4e7f5a68b752fd34644a',final_record:'records/final-audit.json'},
 {directory:join(main,'ai-review-implementations/2026-12-03-n05-p3c-v01'),manifest_sha256:'a17ba6b7ebc00a4521b94c43f7bd3fc77fe72dbf8029e1e181bb9153c16af78b',final_record:'records/final-check.json'}
];
for(const s of sources){const b=readFileSync(join(s.directory,'bundle-manifest.json'));if(sha(b)!==s.manifest_sha256)throw new Error('Source manifest changed');s.file_count=JSON.parse(b).files.length;
 if(!existsSync(join(s.directory,s.final_record))){const files=readdirSync(join(s.directory,'records')).filter(x=>/^final-.*\.json$/.test(x));if(files.length!==1)throw new Error('Ambiguous source final record');s.final_record='records/'+files[0];}
 s.final_record_sha256=sha(readFileSync(join(s.directory,s.final_record)));
}
for(const name of ['candidate','plan'])cpSync(join(source,name),join(root,name),{recursive:true,errorOnExist:true,force:false});
const record={created_at:new Date().toISOString(),user_date:'2026-12-03',timezone:'Asia/Seoul',source_directory:source,sources,scope:'Separate test controls from external user controls; local checks only',actual_model_calls:0,original_candidate_sha256:'977f2ace52a9c0742982982f32a8ec14d90f94d9b04451a73cc1b58a3919a8d9',plan_sha256:sha(readFileSync(join(root,'plan/bundle-manifest.json')))};
writeFileSync(join(root,'records/preparation.json'),JSON.stringify(record,null,2)+'\n',{flag:'wx'});
writeFileSync(join(root,'records/user-message.txt'),'권고대로 진행해. 별도 폴더에서 시험용 제어와 사용자 제어를 분리하고, 두 제어를 함께 연결하는 로컬 검사까지 보강해줘. 기존 원본과 실패 기록은 보존하고 결과와 남은 보완점은 새 MD에 정리해줘.\n',{flag:'wx'});
console.log(JSON.stringify({root,sources:sources.map(s=>({directory:s.directory,files:s.file_count})),actual_model_calls:0}));
