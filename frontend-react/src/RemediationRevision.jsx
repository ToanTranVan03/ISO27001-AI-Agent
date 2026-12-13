import RemediationButton from './RemediationButton';
import {busyReason,noteReason} from './remediationGuards';
import {useState} from 'react';

const button='rounded border border-slate-500 px-3 py-2 text-sm disabled:opacity-40';
const input='w-full rounded border border-slate-600 bg-slate-950 p-2 text-sm';

export function RevisionPanel({record,control,role,busy,send,onOpen}){
 const [note,setNote]=useState(''),[criterion,setCriterion]=useState('');
 const status=record.revision_status,doc=record.document;
 if(!status)return <p>Hồ sơ cũ chưa có thông tin đối chiếu phiên bản.</p>;
 return <section className="space-y-2 rounded border border-amber-700 p-3 text-sm" aria-label="Phiên bản hồ sơ khắc phục">
  <strong>{status.stale?'Hồ sơ cần rà soát phiên bản':'Phiên bản hồ sơ hiện hành'}</strong>
  <p>Phạm vi phát hiện: {doc.criterion_index==null?'Toàn control':doc.baseline.criteria[doc.criterion_index]}. Xác minh một hành động không tự đổi kết luận control/SoA.</p>
  {status.reasons.map(reason=><p key={reason}>{reason}</p>)}
  <details><summary>Đối chiếu rubric và tiêu chí trước / sau</summary><p className="break-all">Rubric toàn danh mục cũ: {status.old_rubric} · Hiện hành: {status.current_rubric}</p><p className="break-all">Rubric control cũ: {status.old_control_rubric||'Hồ sơ cũ chưa lưu; đối chiếu bảo thủ theo hash toàn danh mục'} · Hiện hành: {status.current_control_rubric}</p><p>Trước: {status.old_criteria.join(' | ')}</p><p>Sau: {status.current_criteria.join(' | ')}</p></details>
  <details><summary>Bản chụp rubric chi tiết — giữ nguyên bản cũ</summary><p>{status.old_rubric_snapshot?'Có bản chụp quy tắc của hồ sơ này.':'Hồ sơ cũ chỉ lưu hash/tiêu chí; không đủ dữ liệu để suy ngược mọi quy tắc lịch sử.'}</p><pre className="max-h-72 overflow-auto whitespace-pre-wrap">{JSON.stringify({before:status.old_rubric_snapshot,after:status.current_rubric_snapshot},null,2)}</pre></details>
  <details><summary>Định danh snapshot đánh giá / doanh nghiệp trước và sau</summary><p>{status.old_snapshot_identity?'Bản chụp tại lúc mở phát hiện.':'Hồ sơ legacy chưa ghi riêng định danh đánh giá/snapshot; không suy ngược từ token.'}</p><pre className="max-h-72 overflow-auto whitespace-pre-wrap">{JSON.stringify({before:status.old_snapshot_identity,after:status.current_snapshot_identity},null,2)}</pre></details>
  {doc.predecessor_id&&<RemediationButton className={button} onClick={()=>onOpen(doc.predecessor_id,doc.control_id)}>Mở hồ sơ tiền nhiệm {doc.predecessor_id}</RemediationButton>}
  {doc.successor_id?<RemediationButton className={button} onClick={()=>onOpen(doc.successor_id,doc.control_id)}>Mở hồ sơ kế nhiệm {doc.successor_id}</RemediationButton>:status.stale&&role==='consultant'&&<div className="space-y-2">
   <label>Lý do lập hồ sơ kế nhiệm<textarea className={input} value={note} onChange={e=>setNote(e.target.value)} maxLength={2000}/></label>
   <label>Chọn lại phạm vi trên tiêu chí hiện hành<select className={input} value={criterion} onChange={e=>setCriterion(e.target.value)}><option value="">Chọn phạm vi, không tự kế thừa chỉ số cũ</option><option value="control">Toàn control — chưa đồng nghĩa hành động toàn control</option>{control?.pass_criteria.map((c,i)=><option value={i} key={i}>{c}</option>)}</select></label>
   <RemediationButton className={button} disabled={busy||note.trim().length<10||!criterion} reason={[busy&&busyReason,note.trim().length<10&&noteReason,!criterion&&'Chọn lại phạm vi trên tiêu chí hiện hành.'].filter(Boolean)} onClick={()=>send(`/findings/${record.record_id}/successor`,{expected_version:record.version,expected_review_token:control.review_token,note,criterion_index:criterion==='control'?null:Number(criterion)})}>Lập hồ sơ kế nhiệm — chưa kế thừa phê duyệt hoặc xác minh</RemediationButton>
   <p>Nguồn cũ và tài liệu tham chiếu chỉ để tham khảo. Người phụ trách phải kiểm bản gốc, chốt kế hoạch mới, duyệt và nộp lại; không tự chuyển VERIFIED.</p>
  </div>}
 </section>;
}

export function ActionScopeForm({record,action,control,busy,send,disabledReason=busyReason}){
 const initial=action.verification_scope||{};
 const [value,setValue]=useState({kind:'package',asset_id:'',subject:'',before_value:'',expected_value:'',time_evidence_id:'',executed_at_pointer:'/executed_at',measured_at_pointer:'/measured_at',max_age_seconds:86400,measurement_mode:'boolean_true',...initial});
 const [checks,setChecks]=useState(()=>Object.fromEntries(['asset','subject','before','after','measurement'].map(f=>[f,initial.checks?.find(c=>c.fact===f)||{fact:f,evidence_id:'',pointer:''}])));
 const [note,setNote]=useState('');
 const labels={asset:'Định danh tài sản',subject:'Gói / đối tượng',before:'Giá trị trước',after:'Giá trị sau mong đợi',measurement:'Kết quả phép đo độc lập sau hành động'};
 return <details><summary>Chốt phạm vi nghiệm thu riêng của hành động trước phê duyệt</summary><form className="space-y-2" onSubmit={e=>{e.preventDefault();send(`/findings/${record.record_id}/actions/${action.action_id}/verification-scope`,{expected_version:record.version,scope:{...value,checks:Object.values(checks)},note},'PUT');}}>
  <p>Chỉ đối chiếu năm trường trong JSON gốc được chốt bởi người lập kế hoạch. Không chứng nhận toàn control; không tự áp dụng cho hành động đã duyệt.</p>
  <label>Loại phạm vi<select className={input} value={value.kind} onChange={e=>setValue({...value,kind:e.target.value})}><option value="package">Một gói phần mềm</option><option value="asset">Một tài sản / cấu hình</option></select></label>
  {Object.entries({asset_id:'Mã tài sản',subject:'Gói / đối tượng',before_value:'Giá trị trước',expected_value:'Giá trị sau cần đạt'}).map(([key,label])=><label className="block" key={key}>{label}<input required className={input} value={value[key]} onChange={e=>setValue({...value,[key]:e.target.value})}/></label>)}
  {Object.entries(labels).map(([fact,label])=><fieldset key={fact}><legend>{label}</legend><select required className={input} value={checks[fact].evidence_id} onChange={e=>setChecks({...checks,[fact]:{...checks[fact],evidence_id:e.target.value}})}><option value="">Nguồn gốc JSON dự kiến — cần nộp/gắn lại sau duyệt</option>{control.evidence.map(e=><option value={e.evidence_id} key={e.evidence_id}>{e.evidence_id}</option>)}</select><input required className={input} aria-label={`JSON Pointer ${fact}`} placeholder="/after/version" value={checks[fact].pointer} onChange={e=>setChecks({...checks,[fact]:{...checks[fact],pointer:e.target.value}})}/></fieldset>)}
  <label>Quy ước kết quả phép đo độc lập<select className={input} value={value.measurement_mode} onChange={e=>setValue({...value,measurement_mode:e.target.value})}><option value="boolean_true">Boolean true</option><option value="exit_zero">Mã thoát phép đo độc lập bằng 0</option></select></label>
  <label>Nguồn thời gian thực hiện và đo lại<select required className={input} value={value.time_evidence_id} onChange={e=>setValue({...value,time_evidence_id:e.target.value})}><option value="">Chọn nguồn JSON</option>{control.evidence.map(e=><option value={e.evidence_id} key={e.evidence_id}>{e.evidence_id}</option>)}</select></label>
  {['executed_at_pointer','measured_at_pointer'].map(key=><label key={key}>{key==='executed_at_pointer'?'JSON Pointer giờ thực hiện':'JSON Pointer giờ đo lại'}<input required className={input} value={value[key]} onChange={e=>setValue({...value,[key]:e.target.value})}/></label>)}
  <label>Tuổi phép đo tối đa (giây, chính sách kế hoạch; không phải ngưỡng ISO)<input required type="number" min={60} max={2592000} className={input} value={value.max_age_seconds} onChange={e=>setValue({...value,max_age_seconds:Number(e.target.value)})}/></label>
  <label>Lý do và giới hạn phép đo<textarea required minLength={10} className={input} value={note} onChange={e=>setNote(e.target.value)}/></label><RemediationButton className={button} disabled={busy} reason={disabledReason}>Lưu phạm vi chờ duyệt</RemediationButton>
 </form></details>;
}
