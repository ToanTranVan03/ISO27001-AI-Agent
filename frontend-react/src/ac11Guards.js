export const ac11States={WAITING_APPROVAL:'Chờ duyệt',APPROVED:'Đã phê duyệt',RUNNING:'Đang thực hiện',WAITING_VERIFICATION:'Chờ đo lại',AWAITING_VERIFICATION:'Chờ người xác minh',VERIFIED:'Đã xác minh thử',REWORK:'Cần làm lại',FAILED:'Thực thi thất bại',UNKNOWN_OUTCOME:'Chưa xác định kết quả',BLOCKED:'Bị chặn',ROLLED_BACK:'Đã phục hồi thử',RECOVERY_FAILED:'Phục hồi chưa đạt'};

export function ac11NextStep(doc){
 if(doc?.transport==='HYPERV_DIRECT'){
  if(doc.recovery_result)return doc.state==='ROLLED_BACK'?'Đã đọc lại giá trị trước thay đổi. Kiểm tra hành vi khóa màn hình và biên nhận.':'Dừng thao tác. Chủ lab kiểm tra VM và kết quả phục hồi.';
  return 'Kiểm tra mã VM, tài khoản, checkpoint và thời hạn. Phục hồi sẽ hoàn nguyên toàn bộ VM.';
 }
 const messages={BLOCKED:'Rà allowlist, VM/GUID, SID/profile, checkpoint và WhatIf/hash phía server; lập kế hoạch mới khi điều kiện thay đổi. Không bỏ qua gate.',UNKNOWN_OUTCOME:'Không thực thi lặp. Người thực hiện đọc lại trạng thái; người vận hành rà kết quả chưa rõ trước quyết định tiếp theo.',REWORK:'Mở nguồn sau, so cùng tài sản/profile và mục tiêu. Không xác minh đạt khi đo lại chưa đạt.',RECOVERY_FAILED:'Giữ nguồn và lịch sử; quản lý lab rà checkpoint/phục hồi. Không tự chạy lặp để ép kết quả đạt.',ROLLED_BACK:'Đã phục hồi trong phép thử; không tính là đã phục hồi Windows thật hoặc AC11 PASS.',WAITING_APPROVAL:'Người có quyền khác người đề xuất/thực hiện đọc kế hoạch và phê duyệt đúng phạm vi.'};
 return messages[doc?.state]||'Theo đúng vai trò và bước đang mở; đọc nguồn trước khi lưu quyết định. Mọi dữ liệu ở đây là thử nghiệm.';
}

export function ac11Reason(command,doc,board,note,busy){
 if(busy)return 'Đang lưu; chờ hoàn tất rồi tải lại.';
 if(board?.state==='BLOCKED')return 'Transport phía server đang bị chặn; chỉ đọc hồ sơ cũ, không thực thi. Rà điều kiện kết nối và allowlist.';
 if(!doc)return 'Chưa có kế hoạch; tư vấn cần đọc nguồn và đề xuất trước.';
 if(doc.transport_id&&board.transport_id&&doc.transport_id!==board.transport_id)return 'Transport đã đổi so với kế hoạch; giữ hồ sơ cũ và lập kế hoạch mới từ cấu hình hiện hành.';
 if(doc.transport_config_sha256&&board.transport_config_sha256&&doc.transport_config_sha256!==board.transport_config_sha256)return 'Hash cấu hình transport đã đổi; rà script/allowlist và lập kế hoạch mới, không duyệt lại snapshot cũ.';
 if(Date.parse(doc.plan.expires_at)<=Date.now())return 'Kế hoạch hết hạn; lập kế hoạch mới từ nguồn mới.';
 const actor=board.user_id,role=board.role,plan=doc.plan;
 if(command==='recover'&&doc.transport==='HYPERV_DIRECT'&&(role!=='consultant'||!doc.measurement?.met))return 'Cần người duyệt và phép đo mới đạt trước phục hồi.';
 if(command==='approve'){
  if(role!=='consultant'||[plan.requested_by,plan.operator].includes(actor))return 'Cần tư vấn duyệt khác người đề xuất và thực hiện.';
  if(doc.state!=='WAITING_APPROVAL')return 'Kế hoạch không ở trạng thái chờ duyệt.';
 }else if(command==='execute'||command==='measure'){
  if(actor!==plan.operator||role!=='operator')return 'Đăng nhập người thực hiện đã được giao trong đợt này.';
  if(command==='execute'&&doc.execution)return `Đã có biên nhận ${ac11States[doc.state]||doc.state}; không thực thi lặp. ${ac11NextStep(doc)}`;
  if(command==='execute'&&doc.state!=='APPROVED')return 'Cần phê duyệt; không chạy lại khi đã có lần thực thi.';
  if(command==='measure'&&!['WAITING_VERIFICATION','UNKNOWN_OUTCOME','REWORK','AWAITING_VERIFICATION'].includes(doc.state))return 'Cần thực thi trước khi đọc nguồn sau.';
 }else if(command==='verify'){
  if(role!=='verifier'||[plan.requested_by,plan.operator,doc.approval?.actor].includes(actor))return 'Cần verifier độc lập với đề xuất, duyệt và thực hiện.';
  if(doc.state!=='AWAITING_VERIFICATION'||!doc.measurement?.met)return 'Chưa có phép đo mới đạt; kiểm bằng chứng sau trước.';
 }else if(command==='recover'){
  if(actor!==doc.approval?.actor)return 'Chỉ người duyệt phạm vi phục hồi được yêu cầu.';
  if(!['VERIFIED','REWORK','FAILED','UNKNOWN_OUTCOME','AWAITING_VERIFICATION'].includes(doc.state)||doc.recovery_result)return 'Không có lần thực thi cần phục hồi hoặc đã có kết quả phục hồi.';
 }
 if(['approve','verify'].includes(command)&&note.trim().length<10)return 'Nhập nhận xét có căn cứ từ 10 ký tự.';
 return '';
}
