export const ac11States={WAITING_APPROVAL:'Chờ duyệt',APPROVED:'Đã phê duyệt',RUNNING:'Đang thực hiện',WAITING_VERIFICATION:'Chờ đo lại',AWAITING_VERIFICATION:'Chờ người xác minh',VERIFIED:'Đã xác minh thử',REWORK:'Cần làm lại',FAILED:'Thực thi thất bại',UNKNOWN_OUTCOME:'Chưa xác định kết quả',BLOCKED:'Bị chặn',ROLLED_BACK:'Đã phục hồi thử',RECOVERY_FAILED:'Phục hồi chưa đạt'};

export function ac11Reason(command,doc,board,note,busy){
 if(busy)return 'Đang lưu; chờ hoàn tất rồi tải lại.';
 if(!doc)return 'Chưa có kế hoạch; tư vấn cần đọc nguồn và đề xuất trước.';
 if(Date.parse(doc.plan.expires_at)<=Date.now())return 'Kế hoạch hết hạn; lập kế hoạch mới từ nguồn mới.';
 const actor=board.user_id,role=board.role,plan=doc.plan;
 if(command==='approve'){
  if(role!=='consultant'||[plan.requested_by,plan.operator].includes(actor))return 'Cần tư vấn duyệt khác người đề xuất và thực hiện.';
  if(doc.state!=='WAITING_APPROVAL')return 'Kế hoạch không ở trạng thái chờ duyệt.';
 }else if(command==='execute'||command==='measure'){
  if(actor!==plan.operator||role!=='operator')return 'Đăng nhập người thực hiện đã được giao trong đợt này.';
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
