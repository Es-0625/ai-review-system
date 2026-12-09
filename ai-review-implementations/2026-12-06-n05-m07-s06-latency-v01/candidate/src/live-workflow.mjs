import {runReviewCore} from './workflow-core.mjs';

export function runLiveReview(options){
 if(!['live','simulation'].includes(options.executionMode))throw new TypeError('Explicit live or simulation executionMode required');
 return runReviewCore(options);
}
