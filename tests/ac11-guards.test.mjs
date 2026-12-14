import test from 'node:test';
import assert from 'node:assert/strict';
import {ac11Reason,ac11NextStep} from '../frontend-react/src/ac11Guards.js';

const doc={state:'WAITING_APPROVAL',plan:{requested_by:'proposer',operator:'operator',expires_at:'2099-01-01T00:00:00Z'}};
test('VM lab requires a confirmed measurement before checkpoint restore',()=>{
 const saved={...doc,transport:'HYPERV_DIRECT',state:'REWORK',approval:{actor:'reviewer'}};
 const board={state:'HYPERV_DIRECT',role:'consultant',user_id:'reviewer'};
 assert.match(ac11Reason('recover',saved,board,'',false),/phép đo mới/);
 assert.match(ac11NextStep(saved),/toàn bộ VM/);
 assert.equal(ac11Reason('recover',{...saved,state:'VERIFIED',measurement:{met:true}},board,'',false),'');
});
test('AC11 abnormal outcomes explain next steps without claiming real execution',()=>{
 assert.match(ac11NextStep({state:'UNKNOWN_OUTCOME'}),/Không thực thi lặp/);
 assert.match(ac11NextStep({state:'BLOCKED'}),/SID\/profile/);
 assert.match(ac11NextStep({state:'REWORK'}),/Không xác minh đạt/);
 assert.match(ac11NextStep({state:'RECOVERY_FAILED'}),/Không tự chạy lặp/);
 assert.match(ac11Reason('execute',doc,{state:'BLOCKED'},'',false),/chỉ đọc hồ sơ cũ/);
 assert.match(ac11Reason('execute',{...doc,transport_id:'WINDOWS_PORT_TEST'},{transport_id:'MOCK_TEST_ONLY'},'',false),/Transport đã đổi/);
 assert.match(ac11Reason('execute',{...doc,state:'BLOCKED',execution:{status:'PRECONDITION_FAILED'}},{user_id:'operator',role:'operator'},'',false),/Đã có biên nhận Bị chặn/);
});
test('AC11 requires separate approver and an explanatory note',()=>{
 assert.match(ac11Reason('approve',doc,{user_id:'proposer',role:'consultant'},'Đủ nhận xét rồi',false),/khác người/);
 assert.match(ac11Reason('approve',doc,{user_id:'approver',role:'consultant'},'',false),/10 ký tự/);
 assert.equal(ac11Reason('approve',doc,{user_id:'approver',role:'consultant'},'Đã đọc đúng nguồn',false),'');
});
test('AC11 execution and verification remain separate gates',()=>{
 assert.match(ac11Reason('execute',doc,{user_id:'operator',role:'operator'},'',false),/phê duyệt/);
 assert.match(ac11Reason('verify',{...doc,state:'WAITING_VERIFICATION'},{user_id:'reviewer',role:'verifier'},'Đã đọc đúng nguồn',false),/phép đo mới/);
 assert.equal(ac11Reason('measure',{...doc,state:'WAITING_VERIFICATION'},{user_id:'operator',role:'operator'},'',false),'');
});
test('AC11 expiry, busy, wrong operator and recovery explain disabled controls',()=>{
 assert.match(ac11Reason('execute',doc,{},'',true),/Đang lưu/);
 assert.match(ac11Reason('execute',{...doc,plan:{...doc.plan,expires_at:'2020-01-01T00:00:00Z'}},{},'',false),/hết hạn/);
 assert.match(ac11Reason('execute',doc,{user_id:'other',role:'operator'},'',false),/người thực hiện/);
 assert.match(ac11Reason('recover',doc,{user_id:'other'},'',false),/người duyệt/);
});
