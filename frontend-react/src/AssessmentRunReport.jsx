import {useEffect,useState} from 'react';

const toolLabels = {
  read_probe_receipts: 'Đọc biên nhận kiểm tra',
  read_inventory: 'Đọc hồ sơ kiểm kê',
  read_configuration: 'Đọc hồ sơ cấu hình',
  live_package_versions: 'Đọc phiên bản gói Debian',
  live_os_configuration: 'Đọc thông tin hệ điều hành',
};

function EvidenceSteps({trail}) {
  const steps = trail.flatMap((event) => {
    if (typeof event !== 'string') return [];
    if (event.startsWith('REACT RESUME:')) {
      return [{label: 'Xác minh thấy thiếu bằng chứng. Agent quay lại thu nguồn.'}];
    }
    const prefix = 'REACT OBSERVE ';
    if (!event.startsWith(prefix)) return [];
    try {
      const row = JSON.parse(event.slice(prefix.length));
      if (!row || !Object.hasOwn(toolLabels, row.tool)) return [];
      const result = {
        new_sources: 'Có nguồn mới',
        no_new_sources: 'Chưa tìm thấy nguồn mới',
        tool_error: 'Không đọc được nguồn',
      }[row.status] || 'Đã ghi quan sát';
      return [{
        label: toolLabels[row.tool],
        summary: Number.isFinite(row.elapsed_seconds)
          ? `${result} · ${row.elapsed_seconds.toFixed(3)} giây` : result,
        ids: Array.isArray(row.evidence_ids) ? row.evidence_ids.filter(id => typeof id === 'string') : [],
      }];
    } catch {
      return [];
    }
  });
  if (!steps.length) return null;
  return <section aria-label="Các bước thu bằng chứng" className="space-y-2">
    <h3 className="font-semibold">Các bước thu bằng chứng</h3>
    <ol className="list-decimal space-y-2 pl-6">
      {steps.map(({label,summary,ids}, index) => <li key={index}>
        <span>{label}</span>
        {summary && <p className="text-sm">{summary}</p>}
        {ids?.length > 0 && <p className="break-all text-xs"><code>{ids.join(' · ')}</code></p>}
      </li>)}
    </ol>
  </section>;
}

export default function AssessmentRunReport({jobId,request}) {
  const [job,setJob]=useState(null),[report,setReport]=useState(null),[error,setError]=useState('');
  useEffect(()=>{
    let closed=false,timer;
    async function poll(){
      try{
        const next=await request(`/api/jobs/${jobId}`);
        if(closed)return;
        setJob(next);
        if(next.status==='RUNNING')timer=setTimeout(poll,1500);
      }catch(e){if(!closed)setError(e.message);}
    }
    poll();
    return()=>{closed=true;clearTimeout(timer);};
  },[jobId,request]);
  async function open(){
    try{setReport(await request(`/api/jobs/${jobId}/report`));}
    catch(e){setError(e.message);}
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
      <EvidenceSteps trail={Array.isArray(report.audit_trail) ? report.audit_trail : []}/>
      <details><summary>Nguồn viện dẫn và dấu vết gọi công cụ</summary><pre className="whitespace-pre-wrap break-all text-xs">{JSON.stringify({evidence_ids:report.evidence_ids,audit_trail:report.audit_trail},null,2)}</pre></details>
    </>}
  </section>;
}
