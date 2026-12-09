export const TOOL_LABELS={
  read_probe_receipts:'Đọc biên nhận kiểm tra',
  read_inventory:'Đọc hồ sơ kiểm kê',
  read_configuration:'Đọc hồ sơ cấu hình',
  live_package_versions:'Đo phiên bản gói Debian · A.8.8',
  live_os_configuration:'Đọc thông tin hệ điều hành · A.8.8',
  live_a819_package:'Đo phiên bản gói base-files · A.8.19',
};

const TOOL_PURPOSES={
  read_probe_receipts:'Thu biên nhận kiểm tra đã lưu để đối chiếu kết quả đo.',
  read_inventory:'Thu hồ sơ kiểm kê đã lưu để đối chiếu đối tượng đang đánh giá.',
  read_configuration:'Thu cấu hình và tài liệu đã lưu làm căn cứ đánh giá.',
  live_package_versions:'Đọc phiên bản gói trên đích Debian được phép của lượt chạy.',
  live_os_configuration:'Đọc thông tin nhận diện hệ điều hành trên container được phép.',
  live_a819_package:'Đọc phiên bản base-files trên đích được phép để đối chiếu danh mục.',
};

// Presentation only: never translate, rewrite or infer a model decision in the audit.
export function describeToolSelection(event){
  if(typeof event!=='string')return null;
  const match=/^REACT SELECT ([a-z0-9_]+): (.*)$/su.exec(event);
  if(!match)return null;
  const [,tool,reason]=match;
  const fallback=/\p{Script=Cyrillic}/u.test(reason);
  return {
    label:`Agent chọn ${TOOL_LABELS[tool]||tool} (${tool})`,
    summary:fallback
      ? `Mô tả phép đọc: ${TOOL_PURPOSES[tool]||'Chưa có mô tả cho công cụ này.'} Lời giải thích gốc có ngôn ngữ khác; xem JSON chi tiết.`
      : `Lý do Agent: ${reason}`,
    fallback,
  };
}
