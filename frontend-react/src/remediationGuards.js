export const busyReason='Đang xử lý yêu cầu. Chờ hoàn tất rồi thử lại.';
export const noteReason='Nhập ghi chú thao tác ít nhất 10 ký tự (không tính khoảng trắng đầu/cuối).';

export function recordBlockers(record){
 const reasons=[];
 if(record.document.successor_id)reasons.push('Đây là hồ sơ tiền nhiệm. Mở hồ sơ kế nhiệm để tiếp tục, không duyệt bản cũ.');
 if(record.revision_status?.rubric_changed)reasons.push('Rubric đã đổi. Đọc đối chiếu phiên bản và lập hồ sơ kế nhiệm hiện hành.');
 if(record.revision_status?.context_changed)reasons.push('Phạm vi doanh nghiệp đã đổi. Rà lại phạm vi và lập hồ sơ kế nhiệm hiện hành.');
 return reasons;
}

export function approvalBlockers({busy,record,assignee,due,note}){
 return [busy&&busyReason,...recordBlockers(record),
  !assignee&&'Chọn người thực hiện trong đợt đánh giá.',
  !due&&'Chọn hạn hoàn thành bằng ô ngày; kiểm tra ngày/tháng/năm đã được nhập đủ.',
  note.trim().length<10&&noteReason].filter(Boolean);
}
