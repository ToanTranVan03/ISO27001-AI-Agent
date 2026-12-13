import assert from 'node:assert/strict';
import test from 'node:test';
import {approvalBlockers,recordBlockers} from '../frontend-react/src/remediationGuards.js';

const ready=()=>({busy:false,record:{document:{},revision_status:{rubric_changed:false,context_changed:false,baseline_changed:false}},assignee:'operator',due:'2026-12-16',note:'Rà soát phạm vi cập nhật riêng một gói'});

test('current successor is approvable with all three inputs, even with a predecessor',()=>{
 const input=ready();input.record.document.predecessor_id='old-finding';
 assert.deepEqual(approvalBlockers(input),[]);
});
test('approval explains each missing input independently and trims the note',()=>{
 for(const [field,value,pattern] of [['assignee','',/người thực hiện/],['due','',/hạn hoàn thành/],['note','   ngắn   ',/10 ký tự/]]){
  const reasons=approvalBlockers({...ready(),[field]:value});assert.equal(reasons.length,1);assert.match(reasons[0],pattern);
 }
 assert.equal(approvalBlockers({...ready(),assignee:'',due:'',note:''}).length,3);
});
test('pending request, changed rubric/context and a predecessor with a successor remain blocked',()=>{
 assert.match(approvalBlockers({...ready(),busy:true})[0],/Đang xử lý/);
 for(const key of ['rubric_changed','context_changed']){
  const input=ready();input.record.revision_status[key]=true;
  assert.equal(approvalBlockers(input).length,1);
 }
 const input=ready();input.record.document.successor_id='new-finding';
 assert.match(recordBlockers(input.record)[0],/tiền nhiệm/);
});
test('approval explanations preserve the existing guard for all combinations',()=>{
 for(let mask=0;mask<128;mask++){
  const input=ready();input.busy=!!(mask&1);input.record.document.successor_id=mask&2?'new':null;
  input.record.revision_status.rubric_changed=!!(mask&4);input.record.revision_status.context_changed=!!(mask&8);
  if(mask&16)input.assignee='';if(mask&32)input.due='';if(mask&64)input.note=' short ';
  const existing=!!(input.busy||input.record.document.successor_id||input.record.revision_status.rubric_changed||input.record.revision_status.context_changed||!input.assignee||!input.due||input.note.trim().length<10);
  assert.equal(approvalBlockers(input).length>0,existing,`combination ${mask}`);
 }
});
