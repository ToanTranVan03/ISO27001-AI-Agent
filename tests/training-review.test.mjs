import test from 'node:test';
import assert from 'node:assert/strict';
import {interviewReviewRows} from '../frontend-react/src/trainingReview.js';

test('legacy omissions do not become absent labels',()=>{
  const rows=interviewReviewRows('Tôi không mở trang đó.',{raw:{evidence:[{criterion:'safe_response',quote:'Tôi không mở trang đó.'}]}});
  assert.equal(rows[2].status,'NOT_CITED');assert.equal(rows[2].raw_proposed_label,null);
  assert.equal(rows[1].status,'UNVERIFIED_MEANING');
});
test('legacy fabricated quote is visible despite a stored flag',()=>{
  const rows=interviewReviewRows('Địa chỉ gửi lạ.',{citations_valid:true,raw:{evidence:[{criterion:'report',quote:'Tôi báo SOC.'}]}});
  assert.equal(rows[2].status,'INVALID_CITATION');assert.equal(rows[2].literal_valid,false);
});
test('new meaning audit retains raw suggestion separately from contradiction',()=>{
  const inspected={criterion:'safe_response',raw_proposed_label:'present',status:'CONTRADICTED',quotes:['Câu trích đã lưu.']};
  const rows=interviewReviewRows('Câu trích đã lưu.',{criterion_reviews:[inspected]});
  assert.equal(rows[1].raw_proposed_label,'present');assert.equal(rows[1].status,'CONTRADICTED');
});
test('old report without model fields remains readable',()=>{
  assert.equal(interviewReviewRows('Câu trả lời tổng hợp.',{}).filter(r=>r.status==='NOT_CITED').length,3);
});
