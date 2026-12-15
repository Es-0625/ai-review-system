import assert from 'node:assert/strict';
const ids=['M07-DEC-01','M07-DEC-02','M07-DEC-03'];
// Only valid rows reach this function. Expected IDs come from the pinned plan.
export function inspectCollectedScope(row,expected){
 assert.ok(Array.isArray(expected)&&expected.every(id=>ids.includes(id)));
 assert.deepEqual(row.scoped_decisions?.applied_decision_ids??[],expected);
 if(expected.length){
  assert.ok(row.scoped_decisions);
  for(const key of ['whole_output_user_final','whole_m07_user_final','other_checks_user_final','new_model_evaluation'])assert.equal(row.scoped_decisions[key],'not_run');
 }else assert.equal(row.scoped_decisions,null,'Unapproved source must not acquire a scoped approval object');
 return {applied_decisions:expected.slice(),approval_status:expected.length?'scoped_prior_approval':'no_applicable_prior_approval',whole_output_user_final:'not_run'};
}
