import test from 'node:test';import assert from 'node:assert/strict';
import {summarizeControls,currentOutcome,filterControls} from '../frontend-react/src/overviewSummary.js';
test('unknown, unassessed and excluded remain different buckets',()=>{
 const rows=[{control_id:'A.6.1',latest_evaluation_id:1,conclusion:'Insufficient Evidence'},{control_id:'A.7.1'},{control_id:'A.8.1',latest_evaluation_id:2,conclusion:'Not Applicable'}];
 const s=summarizeControls(rows);assert.equal(s.total,3);assert.equal(Object.values(s.status_counts).reduce((a,b)=>a+b),3);assert.equal(s.status_counts['Insufficient Evidence'],1);assert.equal(s.status_counts.NOT_EVALUATED,1);assert.equal(s.status_counts['Not Applicable'],1);
});
test('stale or running results do not appear as current compliant',()=>{
 assert.equal(currentOutcome({latest_evaluation_id:1,conclusion:'Compliant',assessment_state:'stale'}),'STALE');assert.equal(currentOutcome({latest_evaluation_id:1,conclusion:'Compliant',workflow_status:'RUNNING'}),'RUNNING');
});
test('only current human review overrides the machine outcome',()=>{
 const c={latest_evaluation_id:1,conclusion:'Non-Compliant',human_review:{conclusion:'Compliant'}};assert.equal(currentOutcome(c),'Non-Compliant');assert.equal(currentOutcome({...c,human_review_current:true}),'Compliant');
});
test('group and accent insensitive filters preserve the original records',()=>{
 const rows=[{control_id:'A.6.3',name:'Đào tạo nhân sự'},{control_id:'A.8.19',name:'Phần mềm'}];assert.equal(filterControls(rows,{query:'dao tao',group:'6'}).length,1);assert.equal(rows.length,2);
});
