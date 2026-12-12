import {interviewCriteria,interviewReviewRows,reviewStatusText,reviewReasonText} from './trainingReview';

export default function TrainingModelReview({answer,model}){
  const rows=interviewReviewRows(answer,model);
  const reasons=model.review_reasons||[
    ...(model.raw?.review?['MODEL_REQUESTED_REVIEW']:[]),
    ...(model.citations_valid===false?['CITATION_NOT_IN_ANSWER']:[]),
    'MEANING_NOT_CHECKED',
  ];
  return <section aria-label="Kiểm tra viện dẫn Qwen" className="space-y-2 rounded border border-amber-800 p-3 text-xs">
    <h5>Qwen · Nhận xét ngữ nghĩa tham khảo · Cần người thẩm định</h5>
    <p>Trạng thái nhận xét đã lưu: <strong>{model.status}</strong> · Mã lượt {model.run_id}</p>
    <p>Nhận xét mô hình và kiểm tra ý nghĩa đều là tham khảo. Người thẩm định đọc câu gốc và tự lưu quyết định; đây chưa phải kết luận control.</p>
    <ul>{reasons.map(reason=><li key={reason}>{reviewReasonText[reason]||reason}</li>)}</ul>
    {rows.map(row=><div key={row.criterion} className="space-y-1 border-t border-slate-600 pt-2" aria-label={`Viện dẫn ${row.criterion}`}>
      <p className="font-semibold">{model.criteria?.[row.criterion]||interviewCriteria[row.criterion]}</p>
      <p>Đề xuất thô Qwen: {row.raw_proposed_label==='present'?'Có ý':'Chưa gán nhãn'}</p>
      {row.quotes.map((quote,i)=><blockquote key={i} className="whitespace-pre-wrap border-l-2 border-slate-500 pl-2">{quote}</blockquote>)}
      {row.quotes.length>0&&<p>Trích có nguyên văn: {row.literal_valid?'Có':'Không'}</p>}
      <p>{reviewStatusText[row.status]||row.status}</p><p>{row.rationale}</p>
    </div>)}
    <details><summary>Mở phản hồi Qwen và kiểm tra ý nghĩa gốc</summary><pre className="max-h-80 overflow-auto whitespace-pre-wrap">{JSON.stringify(model,null,2)}</pre></details>
  </section>;
}
