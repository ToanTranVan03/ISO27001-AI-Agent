import {useEffect,useState} from 'react';

const CRITERIA_LABELS={
  periodic_vulnerability_scan:'Quét lỗ hổng định kỳ',
  os_patch_verification:'Xác minh bản vá hệ điều hành',
};
const VERDICT_LABELS={
  Compliant:'Đạt',
  'Non-Compliant':'Không đạt',
  'Insufficient Evidence':'Chưa đủ bằng chứng',
};
const BLOCK_REASONS={
  criterion_citation_mismatch:'Viện dẫn không khớp với nguồn của tiêu chí.',
  criterion_rubric_mismatch:'Đề xuất mô hình trái với rubric.',
  invalid_criterion_schema:'Phản hồi mô hình không đúng cấu trúc hai tiêu chí.',
  input_budget_exceeded:'Dữ liệu vượt ngân sách đầu vào của mô hình.',
};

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

export default function AssessmentRunReport({jobId,assessmentId,controlId,request,onOpenFinding}) {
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
  return <section aria-label="Lượt Agent vừa chạy" className="space-y-2 rounded border border-teal-700 p-3">
    <p>Mã lượt <code>{jobId}</code> · {job?.status||'Đang tải'}</p>
    {error&&<p role="alert">{error}</p>}
    {job?.error_message&&<p role="alert">{job.error_message}</p>}
    {job?.status==='SUCCEEDED'&&<button type="button" onClick={open}>Mở báo cáo lượt này</button>}
    {report&&<>
      <p>{report.conclusion==='Insufficient Evidence'?'Chưa đủ bằng chứng':report.conclusion} · {report.rationale}</p>
      <button type="button" onClick={download}>Tải báo cáo lượt JSON</button>
      {report.criterion_report&&<CriterionReport report={report.criterion_report}/>}
      {controlId==='A.8.8'&&!report.criterion_report&&<p>Lượt này lưu kết luận cấp control.</p>}
      <details><summary>Nguồn viện dẫn và dấu vết gọi công cụ</summary><pre className="whitespace-pre-wrap break-all text-xs">{JSON.stringify({evidence_ids:report.evidence_ids,audit_trail:report.audit_trail},null,2)}</pre></details>
      {link?.baseline&&<p className="break-all">Nguồn ứng dụng mẫu đã đọc: {link.baseline.evidence_id} · {link.baseline.tool}. {link.baseline.decision.reason} Nháp theo luật lab, chờ chuyên viên duyệt.</p>}
      {link?.finding_id?<button type="button" onClick={()=>onOpenFinding(link.finding_id)}>Mở phát hiện của lượt này</button>:
        link?.can_create&&(link.baseline?
          <button type="button" disabled={busy} onClick={createFinding}>Tạo nháp khắc phục từ lượt này</button>:
          <p>Thu nguồn đầu ứng dụng mẫu Linux rồi chạy lại Agent để lập nháp. Kiểm kê Debian không xác nhận phiên bản ứng dụng.</p>)}
    </>}
  </section>;
}
