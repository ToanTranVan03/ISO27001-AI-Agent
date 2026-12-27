import {useEffect,useState} from 'react';
import {unobservedSources} from './unobservedSources.js';
import {buildStructuredTrace,classifyExecutionMode,describeToolSelection,TOOL_LABELS} from './toolSelection.js';

const CRITERIA_LABELS={
  periodic_vulnerability_scan:'Quét lỗ hổng định kỳ',
  os_patch_verification:'Xác minh bản vá hệ điều hành',
};
const VERDICT_LABELS={
  Compliant:'Đạt',
  'Non-Compliant':'Không đạt',
  'Insufficient Evidence':'Chưa đủ bằng chứng',
  'Partially Compliant':'Tuân thủ một phần',
  'Not Applicable':'Không áp dụng',
};
const BLOCK_REASONS={
  criterion_citation_mismatch:'Viện dẫn không khớp với nguồn của tiêu chí.',
  criterion_rubric_mismatch:'Đề xuất mô hình trái với rubric.',
  invalid_criterion_schema:'Phản hồi mô hình không đúng cấu trúc hai tiêu chí.',
  input_budget_exceeded:'Dữ liệu vượt ngân sách đầu vào của mô hình.',
};

const READ_RESULTS={
  new_sources:'Có nguồn mới',
  no_new_sources:'Không có nguồn mới',
  tool_error:'Lỗi khi đọc nguồn',
};
const RESUME_LABELS={
  started:'VERIFY · Quay lại thu bằng chứng',
  skipped:'VERIFY · Kết thúc lượt kiểm tra',
  stopped:'Dừng thu bổ sung',
  reevaluate:'Đánh giá lại với nguồn mới',
};
const STOP_REASONS={
  incomplete_reader_coverage:'Đã thử các nguồn hiện có nhưng vẫn thiếu tệp. Chuyển sang VERIFY để kiểm tra trước khi đọc lại.',
  verify_insufficient:'VERIFY vẫn kết luận chưa đủ bằng chứng.',
  time_limit:'Đã hết thời gian của lượt.',
  tool_limit:'Đã hết số lượt đọc công cụ.',
  input_budget:'Nguồn vượt ngân sách đánh giá.',
  no_eligible_tools:'Hết công cụ phù hợp trong phạm vi.',
  verification_block:'Kết quả cần rà soát theo cổng kiểm tra.',
  duplicate_sources:'Nguồn trả về đã có trong lượt.',
  no_new_sources:'Công cụ không trả thêm nguồn.',
  no_relevant_sources:'Nguồn mới chưa phù hợp với tiêu chí đang thiếu.',
  tool_error:'Công cụ gặp lỗi khi thu bổ sung.',
  provider_error:'Không lấy được quyết định từ mô hình.',
  invalid_payload:'Phản hồi của mô hình sai định dạng.',
  rejected:'Mô hình chọn công cụ ngoài danh sách cho phép.',
  finish:'Mô hình chọn kết thúc.',
  evaluation_error:'Lượt đánh giá lại gặp lỗi. Báo cáo giữ kết quả đã kiểm tra.',
};
const traceTime=new Intl.DateTimeFormat('vi-VN',{
  timeZone:'Asia/Ho_Chi_Minh',dateStyle:'short',timeStyle:'medium',
});

function ExecutionModeBanner({report}) {
  const info=classifyExecutionMode(report);
  const badgeClass=info.tone==='error'
    ? 'rounded border border-red-500 bg-red-950/60 p-2 text-red-200'
    : info.tone==='warn'
      ? 'rounded border border-amber-500 bg-amber-950/50 p-2 text-amber-200'
      : 'rounded border border-emerald-600 bg-emerald-950/40 p-2 text-emerald-200';
  const steps=Array.isArray(report?.react_steps)&&report.react_steps.length
    ? report.react_steps
    : buildStructuredTrace(report?.audit_trail);
  return <section aria-label="Chế độ thực thi Agent" className="space-y-2">
    <div role={info.tone==='error'?'alert':'status'} className={badgeClass}>
      <p className="font-semibold">Chế độ thực thi: {info.label} (<code>{info.mode}</code>)</p>
      {info.warning&&<p className="text-sm">{info.warning}</p>}
    </div>
    {steps.length>0&&<details>
      <summary>Luồng ReAct chuẩn hóa (Suy luận → Hành động → Quan sát → Xác minh · {steps.length} bước)</summary>
      <ol className="mt-2 space-y-1 text-sm">
        {steps.map((step,idx)=><li key={idx} className={step.degraded?'rounded border border-red-600 p-1 text-red-200':'rounded border border-slate-700 p-1'}>
          <strong>[{step.phase_label}]</strong> {step.summary}
          {Array.isArray(step.evidence_ids)&&step.evidence_ids.length>0&&<span className="ml-2 text-xs"><code>{step.evidence_ids.join(' · ')}</code></span>}
          {Array.isArray(step.source_summaries)&&step.source_summaries.length>0&&<details className="mt-1"><summary>Cấu trúc và dữ kiện nguồn đã quan sát</summary><pre className="whitespace-pre-wrap break-all text-xs">{JSON.stringify(step.source_summaries,null,2)}</pre><p className="text-xs">Chỉ tóm tắt dữ liệu đã đọc; mở nguồn gốc để đối chiếu. Không phải suy luận nội bộ của mô hình.</p></details>}
        </li>)}
      </ol>
    </details>}
  </section>;
}

function EvidenceSteps({trail}) {
  let readNumber=0;
  const steps=(Array.isArray(trail)?trail:[]).flatMap(event=>{
    if(typeof event!=='string')return [];
    const selection=describeToolSelection(event);
    if(selection)return [selection];
    if(event.startsWith('REACT STOP: ')){
      const reason=event.slice('REACT STOP: '.length);
      const [code,...detail]=reason.split(': ');
      const summary=['model_finished','missing_evidence'].includes(code)
        ? ['Mô hình chọn kết thúc.',detail.join(': ')].filter(Boolean).join(' ')
        : STOP_REASONS[code]||reason;
      return [{label:'Dừng chọn công cụ',summary}];
    }
    const isRead=event.startsWith('REACT OBSERVE ');
    const prefix=isRead?'REACT OBSERVE ':'REACT RESUME ';
    if(!event.startsWith(prefix))return [];
    try{
      const row=JSON.parse(event.slice(prefix.length));
      if(isRead&&typeof row?.tool==='string')return [{
        tool:row.tool,number:++readNumber,label:TOOL_LABELS[row.tool]||row.tool,at:row.observed_at,
        summary:[READ_RESULTS[row.status],Number.isFinite(row.elapsed_seconds)
          ? `${row.elapsed_seconds.toFixed(3)} giây` : null,row.status==='tool_error'?row.error:null]
          .filter(Boolean).join(' · '),
        ids:row.evidence_ids,duplicates:row.duplicate_evidence_ids,
      }];
      const label=RESUME_LABELS[row?.event];
      if(!isRead&&label)return [{
        label,at:row.at,ids:row.evidence_ids,
        summary:[STOP_REASONS[row.reason],row.feedback].filter(Boolean).join(' '),
      }];
    }catch{return [];}
    return [];
  });
  if(!steps.length)return null;
  return <section aria-label="Các bước thu bằng chứng" className="space-y-2">
    <h3 className="font-semibold">Các bước thu bằng chứng</h3>
    <ol className="space-y-2">
      {steps.map(({tool,number,label,at,summary,ids,duplicates},index)=>{
        const time=typeof at==='string'?Date.parse(at):NaN;
        const evidence=Array.isArray(ids)?ids.filter(id=>typeof id==='string'):[];
        const repeated=Array.isArray(duplicates)?duplicates.filter(id=>typeof id==='string'):[];
        return <li key={index} data-tool={tool} className={tool?'pl-4':'rounded border border-teal-800 p-2'}>
          <span>{number?`${number}. `:''}{label}</span>
          {Number.isFinite(time)&&<time dateTime={at} className="ml-2 text-xs">
            {traceTime.format(time)} (UTC+7)
          </time>}
          {summary&&<p className="text-sm">{summary}</p>}
          {evidence.length>0&&<p className="break-all text-xs"><code>{evidence.join(' · ')}</code></p>}
          {repeated.length>0&&<p className="break-all text-xs">Trùng nguồn · <code>{repeated.join(' · ')}</code></p>}
        </li>;
      })}
    </ol>
  </section>;
}

function CriterionReport({report}) {
  return <div className="space-y-2">
    <h4>Kết quả từng tiêu chí · <code>{report.rubric_version}</code></h4>
    <p className="text-xs break-all">Tài sản trong phạm vi <code>{report.asset_id}</code></p>
    {report.criteria.map(row=><article key={row.criterion_id} aria-label={CRITERIA_LABELS[row.criterion_id]}
      className="space-y-1 rounded border border-slate-600 p-2">
      <h5>{CRITERIA_LABELS[row.criterion_id]} · {VERDICT_LABELS[row.conclusion]||'Cần rà thủ công'}</h5>
      {row.block_reason&&<p>{BLOCK_REASONS[row.block_reason]}</p>}
      <p>{row.rationale}</p>
      {row.missing_evidence.length>0&&<p>Còn thiếu · {row.missing_evidence.join(' ')}</p>}
      {row.sources.length>0&&<ul className="break-all text-xs">
        {row.sources.map(source=><li key={source.evidence_id}>
          <code>{source.evidence_id}</code>{source.observed_at&&` · ${source.observed_at}`}
        </li>)}
      </ul>}
    </article>)}
  </div>;
}

function GithubSnapshots({trail}) {
  const snapshots=[];let invalid=0;
  const [downloadError,setDownloadError]=useState('');
  for(const event of trail||[]){
    if(typeof event!=='string'||!event.startsWith('REACT OBSERVE '))continue;
    try{for(const source of JSON.parse(event.slice(14)).sources||[]){
      if(source.evidence_type!=='READONLY_GITHUB')continue;
      const data=JSON.parse(source.content);
      if(data.protocol==='github-readonly-research-v1'){
        if(!/^[a-f0-9]{40}$/.test(data.revision||'')||!Array.isArray(data.responses)||
           !/^[a-f0-9]{64}$/.test(source.sha256_hash||'')||
           data.responses.some(r=>!r||typeof r.url!=='string'||!/^[a-f0-9]{64}$/.test(r.sha256||''))){invalid++;continue;}
        snapshots.push({source,data});
      }
      else invalid++;
    }}catch{if(event.includes('READONLY_GITHUB'))invalid++;}
  }
  if(!snapshots.length&&!invalid)return null;
  const download=async source=>{
    const bytes=new TextEncoder().encode(source.content);
    const digest=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(b=>b.toString(16).padStart(2,'0')).join('');
    if(digest!==source.sha256_hash){setDownloadError('Snapshot không khớp SHA-256; mở trace gốc và yêu cầu rà soát.');return;}
    setDownloadError('');
    const url=URL.createObjectURL(new Blob([source.content],{type:'application/json'}));
    const a=document.createElement('a');a.href=url;a.download=source.evidence_id+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  return <section aria-label="Snapshot GitHub chỉ đọc" className="space-y-2 rounded border p-2">
    <h4>Snapshot GitHub · nguồn nghiên cứu tự đánh giá</h4>
    {invalid>0&&<p role="alert">Có snapshot thiếu hoặc sai cấu trúc; xem trace gốc để rà soát.</p>}
    {downloadError&&<p role="alert">{downloadError}</p>}
    <p>Commit, review và CI cần được đối chiếu chính sách. Chưa xác nhận phê duyệt triển khai hoặc tuân thủ ISO.</p>
    {snapshots.map(({source,data})=><div key={source.evidence_id} className="break-all text-xs">
      <p>{data.repository} · {data.revision} · {data.observed_at}</p>
      <p>SHA-256 snapshot · {source.sha256_hash}</p>
      <button onClick={()=>download(source)}>Tải snapshot GitHub {source.evidence_id}</button>
      {data.responses.map(r=><p key={r.url}>{r.url} · SHA-256 phản hồi gốc {r.sha256} · {r.retrieved_at}{r.pagination_remaining?' · Còn trang chưa đọc':''}</p>)}
    </div>)}
  </section>;
}

function PackageCatalogReport({report}) {
  return <section aria-label="Kiểm tra danh mục gói A.8.19" className="space-y-2 rounded border border-slate-600 p-2">
    <h4>Phiên bản được danh mục cho phép · {VERDICT_LABELS[report.conclusion]}</h4>
    <p>{report.rationale}</p>
    {report.package&&<p className="break-all">Gói <code>{report.package}</code> · Tài sản <code>{report.asset_id}</code></p>}
    {report.finished_at&&<p>Thời điểm đo <time dateTime={report.finished_at}>{report.finished_at}</time></p>}
    {report.raw&&<p>Kiểm kê <code>{report.raw}</code></p>}
    {report.catalogs.map(row=><div key={row.evidence_id} className="break-all border-t border-slate-700 pt-2">
      <p>Danh mục <code>{row.evidence_id}</code> · Phiên bản cho phép <code>{row.approved_version||'Chưa có'}</code></p>
      <p>Hiệu lực từ {row.effective_at||'chưa rõ'} đến {row.expires_at||'chưa rõ'}. {row.reason}</p>
    </div>)}
    <p className="break-all text-xs">Nguồn đối chiếu · <code>{report.evidence_ids.join(' · ')}</code></p>
  </section>;
}

export default function AssessmentRunReport({jobId,assessmentId,controlId,request,onOpenFinding,onOpenJob}) {
  const [subjectFilter,setSubjectFilter]=useState('all');
  const [job,setJob]=useState(null),[report,setReport]=useState(null),[error,setError]=useState('');
  const [link,setLink]=useState(null),[busy,setBusy]=useState(false);
  const remediationPath=`/api/assessments/${assessmentId}/remediation/react-runs/${jobId}`;
  useEffect(()=>{
    let closed=false,timer;
    async function poll(){
      try{
        const next=await request(`/api/jobs/${jobId}`);
        if(closed)return;
        if(next.assessment_id!==assessmentId||next.control_id!==controlId){
          setError('Lượt đánh giá không thuộc đợt và control đang mở.');
          return;
        }
        setJob(next);
        if(next.status==='RUNNING')timer=setTimeout(poll,1500);
      }catch(e){if(!closed)setError(e.message);}
    }
    poll();
    return()=>{closed=true;clearTimeout(timer);};
  },[jobId,request,assessmentId,controlId]);
  async function open(){
    try{
      setReport(await request(`/api/jobs/${jobId}/report`));
      if(controlId==='A.8.8')setLink(await request(remediationPath));
    }
    catch(e){setError(e.message);}
  }
  async function createFinding(){
    setBusy(true);
    setError('');
    try{
      const found=await request(remediationPath+'/finding',{method:'POST'});
      setLink({...link,finding_id:found.record_id});
      onOpenFinding(found.record_id);
    }catch(e){setError(e.message);}
    finally{setBusy(false);}
  }
  function download(){
    const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));
    const link=document.createElement('a');
    link.href=url;
    link.download=`iso27001-${jobId}.json`;
    link.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  async function documentReport(format){
    setBusy(true);setError('');
    try{const data=await request(`/api/jobs/${jobId}/report/${format}`,{responseType:'blob'});
      const url=URL.createObjectURL(data),a=document.createElement('a');a.href=url;a.download=`assessment-${jobId}.${format}`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
    }catch(e){setError(e.message);}finally{setBusy(false);}
  }
  async function recordOriginal(evidenceId){
    setBusy(true);setError('');
    try{
      const blob=await request(`/api/assessments/${assessmentId}/enterprise/scope56/controls/${controlId}/sources/${encodeURIComponent(evidenceId)}/original`,{responseType:'blob'});
      const url=URL.createObjectURL(blob),a=document.createElement('a');
      const reference=report?.control_record_report?.subjects?.flatMap(s=>s.evidence||[]).find(e=>e.evidence_id===evidenceId);
      a.href=url;a.download=reference?.file?.replace(/[^\p{L}\p{N}_.-]/gu,'_')||evidenceId+'-original.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
    }catch(e){setError(e.message);}finally{setBusy(false);}
  }
  async function retry(){
    setBusy(true);
    setError('');
    try{
      const next=await request(`/api/jobs/${jobId}/retry`,{method:'POST'});
      onOpenJob(next.job_id);
    }catch(e){setError(e.message);}
    finally{setBusy(false);}
  }
  return <section aria-label="Lượt Agent vừa chạy" className="space-y-2 rounded border border-teal-700 p-3">
    <p>Mã lượt <code>{jobId}</code> · {job?.status||'Đang tải'}</p>
    {error&&<p role="alert">{error}</p>}
    {job?.status==='INTERRUPTED'?
      <p role="alert">API khởi động lại khi đang đánh giá. Control đã mở khóa. {job.can_retry?
        'Lượt chạy lại sẽ kiểm tra các nguồn hiện hành.':
        'Hãy mở control và tạo lượt mới từ các nguồn hiện hành.'}</p>:
      job?.error_message&&<p role="alert">{job.error_message}</p>}
    {job?.can_retry&&onOpenJob&&<button type="button" onClick={retry} disabled={busy}>Chạy lại từ nguồn hiện hành</button>}
    {job?.retried_from&&onOpenJob&&<button type="button" onClick={()=>onOpenJob(job.retried_from)}>Xem lượt bị gián đoạn</button>}
    {job?.status==='SUCCEEDED'&&<button type="button" onClick={open}>Mở báo cáo lượt này</button>}
    {report&&<>
      <ExecutionModeBanner report={report}/>
      {report.stored_source_counts&&<details><summary>Nguồn đã nộp theo công cụ · chưa đọc nội dung</summary><ul>{Object.entries(report.stored_source_counts).map(([tool,count])=><li key={tool}>{TOOL_LABELS[tool]||tool} · {count} nguồn</li>)}</ul></details>}
      <p>{report.conclusion==='Insufficient Evidence'?'Chưa đủ bằng chứng':report.conclusion} · {report.rationale}</p>
      <button type="button" onClick={download}>Tải báo cáo lượt JSON</button>
      {['pdf','xlsx'].map(format=><button key={format} type="button" disabled={busy} onClick={()=>documentReport(format)}>Tải báo cáo {format==='pdf'?'PDF':'Excel'}</button>)}
      {report.control_record_report&&<section aria-label="Kết quả đối chiếu hồ sơ có cấu trúc" className="space-y-2">
        <h4>Đối chiếu hồ sơ · {report.control_record_report.protocol}</h4>
        <p>{report.control_record_report.scope} · {report.control_record_report.synthetic?'Dữ liệu mô phỏng':'Hồ sơ được nộp, chưa xác thực nguồn gốc chuyên gia'}</p>
        {report.control_record_report.policy_reference&&<details><summary>Chính sách và ngưỡng đối chiếu</summary><pre>{JSON.stringify(report.control_record_report.policy_reference,null,2)}</pre></details>}
        {(report.control_record_report.issues||[]).map((issue,i)=><p key={i}>Cần rà nguồn · {issue}</p>)}
        {report.control_record_report.subjects&&<details open><summary>Đối chiếu từng {controlId==='A.6.3'?'nhân viên':'đối tượng'} · {report.control_record_report.total_subjects}</summary>
          <p>{JSON.stringify(report.control_record_report.counts)}</p>
          <select aria-label="Lọc kết quả từng nhân viên" value={subjectFilter} onChange={e=>setSubjectFilter(e.target.value)}><option value="all">Tất cả</option>{['Compliant','Non-Compliant','Partially Compliant','Insufficient Evidence'].map(v=><option key={v} value={v}>{VERDICT_LABELS[v]}</option>)}</select>
          {report.control_record_report.subjects.filter(s=>subjectFilter==='all'||s.conclusion===subjectFilter).map(s=><article key={s.subject_id} className="rounded border p-2"><strong>{s.subject_id} · {VERDICT_LABELS[s.conclusion]}</strong><p>{s.reasons.join(' · ')}</p><p>{s.remediation}</p>
            {s.criterion_results?.map((item,index)=><details key={index}><summary>Tiêu chí {item.criterion_index+1} · {VERDICT_LABELS[item.conclusion]}</summary><p>{report.control_record_report.criteria?.[item.criterion_index]?.description}</p><p>{s.reasons[item.criterion_index]}</p><pre>{JSON.stringify(item.source_fields,null,2)}</pre>{item.omitted_field_references>0&&<p>Còn {item.omitted_field_references} trường; mở nguồn gốc để đọc đủ.</p>}</details>)}
            <details><summary>Nguồn và vị trí dữ liệu</summary><pre>{JSON.stringify(s.evidence,null,2)}</pre>{[...new Set(s.evidence.map(e=>e.evidence_id))].map(id=><button key={id} type="button" disabled={busy} onClick={()=>recordOriginal(id)}>Mở nguồn viện dẫn {id}</button>)}</details></article>)}
        </details>}
        {unobservedSources(report.control_record_report).map(id=><div key={id} className="rounded border border-slate-600 p-2">
          <p>Đã đọc hồ sơ nhưng chưa có quan sát từ nguồn này để kết luận theo tiêu chí. Hãy kiểm tra các trường còn thiếu bên dưới.</p>
          <button type="button" disabled={busy} onClick={()=>recordOriginal(id)} className="rounded border p-2">Mở nguồn đã đọc {id}</button>
        </div>)}
        {report.control_record_report.criteria.map(row=><article key={row.criterion_id} className="rounded border border-slate-600 p-2">
          <h5>{row.description} · {VERDICT_LABELS[row.conclusion]}</h5>
          <p>{row.rationale}</p><p>Còn thiếu: {row.missing_evidence.join(' · ')||'Không thiếu trường theo hợp đồng hồ sơ'}</p>
          <p>Khắc phục: {row.remediation}</p>
          {row.observations.some(o=>o.problematic_ids?.length>0)&&<p>Đối tượng chưa đáp ứng: {[...new Set(row.observations.flatMap(o=>o.problematic_ids||[]))].join(' · ')}</p>}
          <details><summary>Mở trường dữ liệu và mã nguồn đối chiếu</summary><pre className="overflow-auto whitespace-pre-wrap">{JSON.stringify(row.observations,null,2)}</pre></details>
          {[...new Set(row.observations.map(o=>o.evidence_id))].map(id=><button key={id} type="button" disabled={busy} onClick={()=>recordOriginal(id)} className="rounded border p-2">Mở nguồn viện dẫn {id}</button>)}
        </article>)}
      </section>}
      {report.criterion_report&&<CriterionReport report={report.criterion_report}/>}
      {report.package_catalog_report&&<PackageCatalogReport report={report.package_catalog_report}/>}
      {controlId==='A.8.8'&&!report.criterion_report&&<p>Lượt này lưu kết luận cấp control.</p>}
      <EvidenceSteps trail={report.audit_trail}/>
      <GithubSnapshots trail={report.audit_trail}/>
      <details><summary>Nguồn viện dẫn và dấu vết gọi công cụ</summary><pre className="whitespace-pre-wrap break-all text-xs">{JSON.stringify({evidence_ids:report.evidence_ids,audit_trail:report.audit_trail},null,2)}</pre></details>
      {link?.baseline&&<p className="break-all">Nguồn ứng dụng mẫu đã đọc: {link.baseline.evidence_id} · {link.baseline.tool}. {link.baseline.decision.reason} Nháp theo luật lab, chờ chuyên viên duyệt.</p>}
      {link?.finding_id?<button type="button" onClick={()=>onOpenFinding(link.finding_id)}>Mở phát hiện của lượt này</button>:
        link?.can_create&&(link.baseline?
          <button type="button" disabled={busy} onClick={createFinding}>Tạo nháp khắc phục từ lượt này</button>:
          <p>Thu nguồn đầu ứng dụng mẫu Linux rồi chạy lại Agent để lập nháp. Kiểm kê Debian không xác nhận phiên bản ứng dụng.</p>)}
    </>}
  </section>;
}
