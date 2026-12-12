export default function RecordRuleProfile({profile,assessmentId,controlId}){
 if(!profile)return null;
 const template=()=>{
  const facts={},policy={};for(const check of profile.checks){facts[check.left]='';(check.policy?policy:facts)[check.right]='';}
  const data={protocol:'control-record-evidence-v1',rules_version:profile.version,assessment_id:assessmentId,control_id:controlId,
   target_id:'',observed_at:'',valid_until:'',origin_reference:'',policy_version:'',is_synthetic:true,
   policy_scope:{target_id:'',effective_at:'',expires_at:''},facts,policy};
  const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
  const a=document.createElement('a');a.href=url;a.download=controlId+'-record-template.json';a.click();URL.revokeObjectURL(url);
 };
 return <section className="space-y-2 rounded border border-teal-800 p-3" aria-label="Bộ luật hồ sơ của control">
  <h4>Bộ luật hồ sơ · {profile.version}</h4><p>Bán tự động · đối chiếu hồ sơ được nộp, không phải probe trực tiếp.</p>
  <p>{profile.limitation}</p><ul>{profile.checks.map((c,i)=><li key={i}>{c.description} · phép kiểm <code>{c.op}</code></li>)}</ul>
  <button type="button" className="rounded border p-2" onClick={template}>Tải mẫu hồ sơ có cấu trúc</button>
  <p className="text-xs">Mẫu trống chưa phải bằng chứng. Điền nguồn, đích, thời gian, chính sách và dữ liệu gốc; giữ nhãn mô phỏng đúng phạm vi. Không nhập kết luận thay dữ kiện.</p>
 </section>;
}

export function RecordCoverage({coverage}){
 if(!coverage)return null;
 return <section aria-label="Độ phủ chức năng và nguồn" className="rounded border border-slate-700 p-3">
  <h3>Độ phủ chức năng và nguồn</h3><p>{coverage.meaning}</p>
  <div className="max-w-full overflow-x-auto" tabIndex={0} aria-label="Độ phủ theo nhóm — cuộn ngang để xem đủ cột"><table className="w-full text-sm"><thead><tr><th>Nhóm</th><th>Luật hồ sơ</th><th>Probe lab đại diện</th><th>Nguồn mô phỏng</th><th>Nguồn nộp vận hành</th><th>Thẩm định hiện hành</th></tr></thead>
  <tbody>{coverage.groups.map(g=><tr key={g.group}><td>{g.group}</td><td>{g.record_rule_profiles}/{g.total}</td><td>{g.representative_lab_probes}/{g.total}</td><td>{g.controls_with_synthetic_sources}/{g.total}</td><td>{g.controls_with_operational_submissions}/{g.total}</td><td>{g.current_human_reviews}/{g.total}</td></tr>)}</tbody></table></div>
  <p className="text-xs">Có nguồn không xác nhận nguồn thật hoặc đủ tiêu chí. Probe đại diện không thay kiểm tra vật lý, VM hoặc thẩm định.</p>
 </section>;
}
