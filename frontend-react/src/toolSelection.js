export const TOOL_LABELS={
  read_github_commits:'Đọc commit và review GitHub',
  read_github_actions:'Đọc GitHub Actions',
  read_probe_receipts:'Đọc biên nhận kiểm tra',
  read_inventory:'Đọc hồ sơ kiểm kê',
  read_configuration:'Đọc hồ sơ cấu hình',
  live_package_versions:'Đo phiên bản gói Debian · A.8.8',
  live_os_configuration:'Đọc thông tin hệ điều hành · A.8.8',
  live_a819_package:'Đo phiên bản gói base-files · A.8.19',
};

const TOOL_PURPOSES={
  read_github_commits:'Đọc nguồn công khai của repository và commit đã được cấp quyền.',
  read_github_actions:'Đọc kết quả workflow; cần rà phạm vi kiểm thử và bằng chứng phê duyệt riêng.',
  read_probe_receipts:'Thu biên nhận kiểm tra đã lưu để đối chiếu kết quả đo.',
  read_inventory:'Thu hồ sơ kiểm kê đã lưu để đối chiếu đối tượng đang đánh giá.',
  read_configuration:'Thu cấu hình và tài liệu đã lưu làm căn cứ đánh giá.',
  live_package_versions:'Đọc phiên bản gói trên đích Debian được phép của lượt chạy.',
  live_os_configuration:'Đọc thông tin nhận diện hệ điều hành trên container được phép.',
  live_a819_package:'Đọc phiên bản base-files trên đích được phép để đối chiếu danh mục.',
};

const DEGRADED_CODES=new Set([
  'provider_error',
  'planner_error',
  'time_limit',
  'invalid_payload',
  'rejected',
  'evaluation_error',
]);

// Presentation only: never translate, rewrite or infer a model decision in the audit.
export function describeToolSelection(event){
  if(typeof event!=='string')return null;
  const match=/^REACT SELECT ([a-z0-9_]+): (.*)$/su.exec(event);
  if(!match)return null;
  const [,tool,reason]=match;
  const fallback=[...reason].some(char=>/\p{Letter}/u.test(char)&&!/\p{Script=Latin}/u.test(char));
  return {
    label:`Agent chọn ${TOOL_LABELS[tool]||tool} (${tool})`,
    summary:fallback
      ? `Mô tả phép đọc: ${TOOL_PURPOSES[tool]||'Chưa có mô tả cho công cụ này.'} Lời giải thích gốc có ngôn ngữ khác; xem JSON chi tiết.`
      : `Lý do Agent: ${reason}`,
    fallback,
  };
}

function parseJsonPrefix(event,prefix){
  if(typeof event!=='string'||!event.startsWith(prefix))return null;
  try{
    const parsed=JSON.parse(event.slice(prefix.length));
    return parsed&&typeof parsed==='object'?parsed:null;
  }catch{
    return null;
  }
}

export function classifyExecutionMode(report){
  const explicit=report?.execution_mode;
  const trail=Array.isArray(report?.audit_trail)?report.audit_trail:[];
  let mode=explicit;
  let degradedReason=report?.execution_degraded_reason||null;

  if(!mode){
    let sawReact=false;
    let degradedCode=null;
    for(const event of trail){
      if(typeof event!=='string')continue;
      if(event.startsWith('REACT ')){
        sawReact=true;
      }
      if(event.startsWith('REACT STOP: ')){
        const code=event.slice('REACT STOP: '.length).split(':')[0].trim();
        if(DEGRADED_CODES.has(code)&&!degradedCode)degradedCode=code;
      }
      const decision=parseJsonPrefix(event,'REACT DECISION ');
      if(decision&&DEGRADED_CODES.has(decision.outcome)&&!degradedCode){
        degradedCode=decision.outcome;
      }
      const resume=parseJsonPrefix(event,'REACT RESUME ');
      if(resume&&DEGRADED_CODES.has(resume.reason)&&!degradedCode){
        degradedCode=resume.reason;
      }
    }
    if(degradedCode){
      mode='REACT_DEGRADED_MODEL_ERROR';
      degradedReason=`ReAct dừng do lỗi/timeout model (${degradedCode}), không đồng nghĩa thiếu tài liệu người dùng.`;
    }else if(sawReact){
      mode='REACT_TRACE';
    }else{
      mode='LEGACY_TRACE_UNKNOWN';
    }
  }

  if(mode==='REACT_DEGRADED_MODEL_ERROR'){
    return {
      mode,
      tone:'error',
      label:report?.execution_mode_label||'Cảnh báo: ReAct dừng do lỗi/timeout model',
      warning:degradedReason||'Lượt ReAct gặp lỗi hoặc quá thời gian khi gọi Ollama; cần kiểm tra model trước khi kết luận thiếu bằng chứng.',
    };
  }
  if(mode==='REACT_TRACE'){
    return {
      mode,
      tone:'ok',
      label:report?.execution_mode_label||'Có trace ReAct · chưa xác nhận provider của lượt',
      warning:'',
    };
  }
  return {
    mode:'LEGACY_TRACE_UNKNOWN',
    tone:'warn',
    label:report?.execution_mode_label||'Báo cáo cũ thiếu trace',
    warning:'Báo cáo cũ thiếu trace; không suy ra rằng mô hình đã hoặc chưa chạy.',
  };
}

export function buildStructuredTrace(trail){
  const events=Array.isArray(trail)?trail:[];
  const phases=[];
  for(const event of events){
    if(typeof event!=='string')continue;
    const sel=describeToolSelection(event);
    if(sel){
      const tool=/^REACT SELECT ([a-z0-9_]+):/u.exec(event)?.[1]||null;
      phases.push({phase:'thought',phase_label:'Suy luận',tool,summary:sel.summary,evidence_ids:[],degraded:false});
      phases.push({phase:'action',phase_label:'Hành động',tool,summary:sel.label,evidence_ids:[],degraded:false});
      continue;
    }
    const obs=parseJsonPrefix(event,'REACT OBSERVE ');
    const decision=parseJsonPrefix(event,'REACT DECISION ');
    if(Array.isArray(decision?.allowed_tools)&&decision.allowed_tools.length){
      phases.push({phase:'options',phase_label:'Lựa chọn khả dụng',tool:null,summary:`Công cụ được cấp cho lần chọn này: ${decision.allowed_tools.join(', ')}`,allowed_tools:decision.allowed_tools,evidence_ids:[],degraded:false});
      continue;
    }
    if(obs&&typeof obs.tool==='string'){
      const ids=Array.isArray(obs.evidence_ids)?obs.evidence_ids:[];
      phases.push({
        phase:'observation',
        phase_label:'Quan sát',
        tool:obs.tool,
        summary:`${TOOL_LABELS[obs.tool]||obs.tool}: ${obs.status==='new_sources'?`thu được ${ids.length} nguồn mới`:obs.status==='tool_error'?'lỗi khi đọc nguồn':'không có nguồn mới'}.`,
        evidence_ids:ids,
        source_summaries:Array.isArray(obs.source_summaries)?obs.source_summaries:[],
        degraded:obs.status==='tool_error',
      });
      continue;
    }
    if(event.startsWith('REACT STOP: ')){
      const reason=event.slice('REACT STOP: '.length);
      const code=reason.split(':')[0].trim();
      phases.push({
        phase:'thought',
        phase_label:'Suy luận',
        tool:null,
        summary:DEGRADED_CODES.has(code)?`Dừng ReAct do lỗi model/thời gian (${reason}).`:`Kết thúc vòng chọn công cụ (${reason}).`,
        evidence_ids:[],
        degraded:DEGRADED_CODES.has(code),
      });
      continue;
    }
    const resume=parseJsonPrefix(event,'REACT RESUME ');
    if(resume&&typeof resume.event==='string'){
      phases.push({
        phase:'verify',
        phase_label:'Xác minh',
        tool:null,
        summary:`VERIFY · ${resume.event} (${resume.reason||'hoàn tất'}).`,
        evidence_ids:Array.isArray(resume.evidence_ids)?resume.evidence_ids:[],
        degraded:DEGRADED_CODES.has(resume.reason),
      });
      continue;
    }
    if(event==='VERIFY'||event.startsWith('VERIFY ')){
      phases.push({
        phase:'verify',
        phase_label:'Xác minh',
        tool:null,
        summary:event.includes('REJECTED UNKNOWN EVIDENCE IDS')
          ? 'Cổng VERIFY bác bỏ mã bằng chứng không hợp lệ.'
          : 'Cổng VERIFY đã đối chiếu nguồn viện dẫn và quy tắc.',
        evidence_ids:[],
        degraded:false,
      });
    }
  }
  return phases;
}
