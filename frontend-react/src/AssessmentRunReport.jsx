import {useEffect,useState} from 'react';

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
      <details><summary>Nguồn viện dẫn và dấu vết gọi công cụ</summary><pre className="whitespace-pre-wrap break-all text-xs">{JSON.stringify({evidence_ids:report.evidence_ids,audit_trail:report.audit_trail},null,2)}</pre></details>
    </>}
  </section>;
}
