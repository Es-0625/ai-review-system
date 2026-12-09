// Explicit LOCAL regression profile; no product execution limits are changed.
export const LOCAL_TEST_PROFILE={id:'latency-file-concurrency-4-v01',file_concurrency:4,product_deadline_ms:null};
export function countsOf(stdout){
 const count=key=>{const match=stdout.match(new RegExp('^(?:ℹ\\s*)?'+key+'\\s+(\\d+)','m'));return match?Number(match[1]):null;};
 return {test_count:count('tests'),passed:count('pass'),failed:count('fail'),cancelled:count('cancelled'),skipped:count('skipped'),todo:count('todo')};
}
export function completePass(record){return record.exit_code===0&&record.signal===null&&record.error===null&&record.test_count>0&&record.passed===record.test_count&&['failed','cancelled','skipped','todo'].every(key=>record[key]===0)&&record.candidate_sha256===record.candidate_sha256_after;}
