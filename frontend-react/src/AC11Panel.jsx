import {useCallback,useEffect,useState} from 'react';
import RemediationButton from './RemediationButton';
import {ac11States,ac11Reason,ac11NextStep} from './ac11Guards';

export default function AC11Panel({assessment,request}){
 const [board,setBoard]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const [note,setNote]=useState(''),[operator,setOperator]=useState('');
 const base=`/api/assessments/${assessment.assessment_id}/ac11`;
 const load=useCallback(async()=>setBoard(await request(base)),[request,base]);
 useEffect(()=>{let active=true;request(base).then(v=>{if(active)setBoard(v);}).catch(e=>{if(active)setError(e.message);});return()=>{active=false;};},[request,base]);
 async function run(fn){setBusy(true);setError('');try{await fn();await load();}catch(e){setError(e.message);}finally{setBusy(false);}}
 async function download(doc,ext){const blob=await request(`${base}/plans/${doc.id}/report.${ext}`,{responseType:'blob'});const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=`ac11-${doc.id}.${ext}`;a.click();URL.revokeObjectURL(url);}
 const operators=board?.members?.filter(m=>m.role==='operator')||[];
 const direct=board?.state==='HYPERV_DIRECT';
 const createReason=busy?'Đang xử lý; chờ hoàn tất.':!direct&&board?.state!=='MOCK_TEST_ONLY'?'Chưa bật transport thử/allowlist riêng; thực thi thật bị chặn.':board.role!=='consultant'?'Cần vai trò tư vấn để lập kế hoạch.':!operator?'Chọn người thực hiện trong đợt thử.':'';
 return <details id="ac11-workspace" className="rounded-2xl border border-amber-700 bg-slate-900 p-5"><summary className="font-bold">AC11 · Kế hoạch khóa màn hình Windows</summary><div className="mt-4 space-y-3 text-sm">
 <p className="text-amber-200">{direct?'LAB Hyper-V · Thao tác trên VM thật, chỉ dùng đúng kế hoạch được duyệt.':'LAB dự kiến · '+(board?.state||'Đang đọc')+' · Không thực thi VM thật'} · AC11 vẫn BLOCKED</p>
 <p>Transport phía server: {board?.transport_id||'BLOCKED'}{board?.transport_id==='WINDOWS_PORT_TEST'?' → WindowsTransport → WindowsPort giả được tiêm trong DB cô lập.':''}</p>
 <p>Luồng chính: đọc nguồn → luật baseline nghiên cứu → đề xuất → người duyệt → công cụ → đọc độc lập → người xác minh → phục hồi. Không gọi Qwen trong phép thử này.</p>
 {board?.reasons?.map(r=><p key={r}>{r}</p>)}{error&&<p role="alert" className="text-red-300">{error}</p>}
 {board?.next_step&&<p className="text-amber-200">Bước tiếp theo: {board.next_step}</p>}
 {(direct||board?.state==='MOCK_TEST_ONLY')&&<label>Người thực hiện AC11<select aria-label="Người thực hiện AC11" className="ml-2 bg-slate-800 p-2" value={operator} onChange={e=>setOperator(e.target.value)}><option value="">Chọn người</option>{operators.map(m=><option key={m.user_id} value={m.user_id}>{m.name}</option>)}</select></label>}
 <RemediationButton disabled={!!createReason} reason={createReason} onClick={()=>run(()=>request(base+'/plans',{method:'POST',body:JSON.stringify({operator,target_seconds:300,request_key:crypto.randomUUID()})}))}>{direct?'Đọc VM lab và đề xuất kế hoạch AC11':'Đọc nguồn thử và đề xuất kế hoạch AC11'}</RemediationButton>
 <label className="block">Nhận xét AC11<textarea aria-label="Nhận xét AC11" className="block w-full bg-slate-800 p-2" value={note} onChange={e=>setNote(e.target.value)} placeholder="Ghi căn cứ/phạm vi; tài khoản thử không đại diện quyết định thật"/></label>
 {board?.records?.map(doc=><article key={doc.id} data-ac11-id={doc.id} className="space-y-3 rounded border border-slate-600 p-4">
 <h3 className="font-semibold">{doc.transport==='HYPERV_DIRECT'?({VERIFIED:'Đã xác minh trong lab',ROLLED_BACK:'Đã đo lại sau phục hồi'})[doc.state]||ac11States[doc.state]||doc.state:ac11States[doc.state]||doc.state} · {doc.transport||'MOCK_TEST_ONLY'}</h3><p className="break-all">Mã kế hoạch: {doc.id} · phiên bản {doc.version}</p>
 <p className="break-all">Đợt/doanh nghiệp: {doc.plan.binding.assessment_id} / {doc.plan.binding.company_id}</p>
 <p className="break-all">Tài sản: {doc.plan.binding.asset_id} · VM/GUID: {doc.plan.binding.vm_id} · Checkpoint: {doc.plan.binding.checkpoint_id} · User SID: {doc.plan.binding.user_sid} · Profile: {doc.plan.binding.profile_id||'Hồ sơ cũ chưa ghi profile'}</p>
 <p className="break-all">Đăng ký transport: {doc.transport_id||'MOCK_TEST_ONLY (hồ sơ cũ)'} · Hash cấu hình: {doc.transport_config_sha256||'Hồ sơ cũ chưa có hash cấu hình'}</p>
 <p>Baseline: {doc.plan.policy_version} · Trước: {doc.plan.before.seconds}s → mục tiêu: {doc.plan.target_seconds}s · hết hạn: {doc.plan.expires_at}</p>
 <p className="break-all">Hash kế hoạch: {doc.plan_hash} · Script: {doc.plan.script_sha256}</p>
 <p>Người đề xuất: {doc.plan.requested_by} · Người duyệt: {doc.approval?.actor||'Chưa duyệt'} · Người thực hiện: {doc.plan.operator}</p>
 <p>Kết nối: {doc.transport==='HYPERV_DIRECT'?'PowerShell Direct trên Hyper-V.':'transport giả, không kết nối Windows.'} Thực thi: {doc.execution?.status||'Chưa chạy'} · Đo độc lập: {doc.measurement?.reason||'Chưa có nguồn sau'} · Phục hồi: {doc.recovery_result?.status||'Chưa phục hồi'}</p>
 {doc.execution?.reason&&<p>{doc.execution.reason}</p>}<p className="text-amber-200">Bước tiếp theo: {ac11NextStep(doc)}</p>
 <p>Người xác minh: {doc.verification?.actor||'Chưa xác minh'} · {doc.verification?.note||''}. Kết luận control không tự đổi.</p>
 <div className="flex flex-wrap gap-3">{[['approve','Duyệt kế hoạch thử'],['execute','Thực thi qua transport giả'],['measure','Đọc lại độc lập'],['verify','Xác minh thử theo vai trò'],['recover','Phục hồi thử đã duyệt']].map(([command,label])=>{const reason=ac11Reason(command,doc,board,note,busy);return <RemediationButton key={command} disabled={!!reason} reason={reason} onClick={()=>{if(command==='recover'&&doc.transport==='HYPERV_DIRECT'&&!window.confirm(`Hoàn nguyên toàn bộ VM ${doc.plan.binding.vm_id} về checkpoint ${doc.plan.binding.checkpoint_id}? Dữ liệu mới hơn trên VM sẽ mất.`))return;return run(()=>request(`${base}/plans/${doc.id}/${command}`,{method:'POST',body:JSON.stringify({expected_version:doc.version,plan_hash:doc.plan_hash,note})}))}}>{doc.transport==='HYPERV_DIRECT'?({approve:'Duyệt kế hoạch VM và phạm vi phục hồi',execute:'Áp dụng 300 giây trên VM',verify:'Xác minh phép đo VM',recover:'Hoàn nguyên toàn bộ VM về checkpoint đã duyệt'})[command]||label:label}</RemediationButton>;})}</div>
 <details><summary>Bằng chứng trước/sau, SHA-256 và nguồn gốc</summary>{doc.evidence.map(e=><div key={e.evidence_id}><p className="break-all">{e.evidence_id} · SHA-256: {e.sha256}</p><pre className="overflow-auto whitespace-pre-wrap">{JSON.stringify(e.payload,null,2)}</pre></div>)}</details>
 <details><summary>Dấu vết Agent và lịch sử AC11</summary><pre className="overflow-auto whitespace-pre-wrap">{JSON.stringify({trace:doc.agent_trace,transport:doc.transport_trace,history:doc.history},null,2)}</pre></details>
 <div className="flex gap-3">{['json','pdf','xlsx'].map(ext=><RemediationButton key={ext} disabled={busy} reason={busy?'Đang xử lý; chờ hoàn tất.':''} onClick={()=>run(()=>download(doc,ext))}>Tải AC11 {ext.toUpperCase()}</RemediationButton>)}</div>
 </article>)}
 </div></details>;
}
