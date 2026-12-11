export const interviewCriteria = {
  recognize:'A.6.3 · Nhận diện tình huống',
  safe_response:'A.6.3 · Thao tác an toàn',
  report:'A.6.8 · Báo cáo sự kiện',
};
export const reviewStatusText = {
  NOT_CITED:'Qwen chưa viện dẫn — chưa kết luận thiếu ý',
  INVALID_CITATION:'Trích dẫn không có trong câu trả lời',
  UNVERIFIED_MEANING:'Chưa kiểm tra ý nghĩa',
  SUPPORTED_ADVISORY:'Có căn cứ hỗ trợ — nhận xét tham khảo',
  CONTRADICTED:'Viện dẫn trái với ý được đề xuất — cần rà',
  NEEDS_REVIEW:'Chưa giải quyết được ý nghĩa — cần rà',
};
export const reviewReasonText = {
  MODEL_REQUESTED_REVIEW:'Qwen yêu cầu người thẩm định rà lại.',
  CITATION_NOT_IN_ANSWER:'Có đoạn trích không nằm trong câu trả lời gốc.',
  AMBIGUOUS_CLAIMS:'Có nhiều đề xuất cho cùng một ý.',
  MEANING_NOT_CHECKED:'Chưa có kiểm tra ý nghĩa hợp lệ; trích đúng chữ chưa chứng minh đúng nghĩa.',
  MEANING_CONTRADICTED:'Kiểm tra ý nghĩa cho thấy viện dẫn trái với ý Qwen đề xuất.',
  MEANING_UNCERTAIN:'Kiểm tra ý nghĩa chưa giải quyết được cách hiểu.',
  NO_CITED_CRITERIA:'Qwen chưa viện dẫn tiêu chí nào.',
};

export function interviewReviewRows(answer, model){
  return Object.keys(interviewCriteria).map(criterion=>{
    const existing=model?.criterion_reviews?.find(row=>row.criterion===criterion);
    if(existing)return existing;
    const quotes=(model?.raw?.evidence||[]).filter(item=>item.criterion===criterion).map(item=>item.quote);
    const valid=quotes.length?quotes.every(quote=>answer.includes(quote)):null;
    return {criterion,quotes,raw_proposed_label:quotes.length?'present':null,literal_valid:valid,
      status:!quotes.length?'NOT_CITED':!valid?'INVALID_CITATION':'UNVERIFIED_MEANING',
      rationale:!quotes.length?'Qwen chưa viện dẫn ý này; chưa kết luận thiếu ý.':!valid?'Đoạn trích không có trong câu trả lời.':'Hồ sơ cũ chưa lưu kiểm tra ý nghĩa; giữ nguyên trạng thái và phản hồi gốc.'};
  });
}
