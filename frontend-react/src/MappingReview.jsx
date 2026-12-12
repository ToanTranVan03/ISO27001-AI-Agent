import {updateMappingTable} from './fieldMapping';
export default function MappingReview({preview,fields,spec,confirmed,onChange,onConfirm,disabled,onSuggest,proposal}){
 if(!preview?.length)return null;
 function update(scope,header,columns){
  onChange(updateMappingTable(preview,spec,scope,header,columns));onConfirm(false);
 }
 return <section aria-label="Rà ánh xạ trường dữ liệu" className="rounded-xl border border-slate-600 p-3"><fieldset disabled={disabled} className="min-w-0 space-y-3">
  <h4 className="font-semibold">Rà tiêu đề và ánh xạ trường</h4>
  <p className="text-xs">Gợi ý từ tên cột, chưa xác nhận nghiệp vụ. Không tạo giá trị thiếu hoặc bỏ bản gốc. Ánh xạ đổi chỉ được dùng sau khi bạn xác nhận; không thay thẩm định.</p>
  <button type="button" disabled={disabled} onClick={onSuggest} className="rounded border border-teal-700 px-3 py-2 text-sm">Qwen đề xuất ánh xạ tiêu đề</button>
  {proposal&&<details><summary>Đề xuất model · chưa tự áp dụng</summary><p className="text-xs">{proposal.model} · {proposal.elapsed_seconds.toFixed(2)} giây · {proposal.proposal_id}. Chỉ gửi tên cột, không gửi dòng nhân sự.</p>{proposal.validation_error&&<p role="alert">Đề xuất chưa hợp lệ: {proposal.validation_error}. Giữ nguyên bản gốc và chọn ánh xạ thủ công.</p>}<pre className="max-h-48 overflow-auto whitespace-pre-wrap text-xs">{proposal.raw_proposal}</pre></details>}
  {preview.map(t=>{const current=spec?.tables?.find(r=>r.scope===t.scope)||{scope:t.scope,header_row:t.header_row,columns:{}};
   const columns=t.rows.find(r=>r.row===current.header_row)?.columns||{};
   return <article key={t.scope} className="space-y-2 rounded border border-slate-700 p-3"><h5 className="break-all">{t.scope}</h5>
    {!!t.preamble_rows.length&&<p className="text-xs text-amber-200">Dòng trước tiêu đề được giữ ở bản gốc: {t.preamble_rows.join(', ')}. Kiểm tra đây là phần mở đầu, không phải bản ghi bị bỏ.</p>}
    <label className="block text-xs">Dòng tiêu đề · {t.scope}<select aria-label={'Dòng tiêu đề '+t.scope} value={current.header_row} onChange={e=>update(t.scope,Number(e.target.value),{})} className="mt-1 block max-w-full bg-slate-800 p-2">{t.rows.map(r=><option key={r.row} value={r.row}>{r.row} · {Object.values(r.columns).join(' | ').slice(0,100)}</option>)}</select></label>
    <div className="grid gap-2 sm:grid-cols-2">{Object.entries(columns).map(([column,label])=><label key={column} className="min-w-0 text-xs"><span className="break-words">Cột {column}: {label}</span><select aria-label={`${t.scope} cột ${column}`} value={current.columns[column]||''} onChange={e=>{const next={...current.columns};if(e.target.value)next[column]=e.target.value;else delete next[column];update(t.scope,current.header_row,next);}} className="mt-1 block w-full bg-slate-800 p-2"><option value="">Giữ cách đọc tự động{t.columns[column]?.suggestion?' · '+t.columns[column].suggestion:''}</option>{fields.map(f=><option key={f} value={f}>{f}</option>)}</select></label>)}</div>
   </article>;
  })}
  <label className="flex items-start gap-2 text-sm"><input type="checkbox" checked={confirmed} onChange={e=>onConfirm(e.target.checked)}/>Tôi xác nhận dòng tiêu đề và ánh xạ trường với bản gốc</label>
 </fieldset></section>;
}
