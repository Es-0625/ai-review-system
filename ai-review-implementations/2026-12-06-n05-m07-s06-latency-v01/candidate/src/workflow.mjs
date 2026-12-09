import {runReviewCore} from './workflow-core.mjs';
export {checkPreparedInput} from './workflow-core.mjs';
export function runLocalReview(options){return runReviewCore({...options,executionMode:'local_replay'});}
