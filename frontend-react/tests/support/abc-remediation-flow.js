import {expect} from '@playwright/test';
import {readFile,readdir,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';

// Synthetic role events on the acceptance database; never impersonates project members.
export async function remediateABC({page,request,aid,headers,root,out,results}){
 const scope=`/api/assessments/${aid}/enterprise/scope56`,base=`/api/assessments/${aid}/remediation`;
 const call=async(method,path,data,authorization=headers.Authorization)=>{
  const r=await request.fetch(path,{method,headers:{Authorization:authorization},data,timeout:120000});
  expect(r.ok(),`${method} ${path}: ${await r.text()}`).toBe(true);return r.json();
 };
 const actors={};
 for(const role of ['operator','verifier']){
  const username='abc_'+role+'_'+aid.slice(0,8);
  const response=await request.post('/api/auth/login',{data:{username,password:process.env.ISO_ASSESSOR_PASSWORD}});
  expect(response.ok()).toBe(true);actors[role]={token:'Bearer '+(await response.json()).access_token};
 }
 const board=await call('GET',base);
 for(const role of Object.keys(actors))actors[role].id=board.members.find(m=>m.role===role).user_id;
 const proofs=[];
 for(const cid of ['A.6.3','A.7.2','A.8.13','A.8.32','A.8.28','A.6.5'].filter(id=>results.some(r=>r.control_id===id))){
  const baselineReport=results.find(r=>r.control_id===cid);expect(baselineReport).toBeTruthy();
  const initial=(await call('GET',scope)).controls.find(c=>c.control_id===cid);
  const criterion=cid==='A.8.13'||cid==='A.7.2'?1:0;
  let record=await call('POST',base+'/findings',{control_id:cid,criterion_index:criterion,
   expected_review_token:initial.review_token,description:'MÔ PHỎNG ABC: nguồn đã thu cho thấy thiếu sót cần đối chiếu và xử lý.',
   location:cid==='A.8.13'?JSON.parse(await readFile(join(root,cid,'state.json'),'utf8')).asset_id:'ABC / 2026-Q4',
   root_cause:'Bộ nguồn tổng hợp có thiếu, sai khác hoặc mâu thuẫn; chưa xác nhận hành vi người thật.'});
  const baseline=structuredClone(record.document.baseline),rid=record.record_id,title='ABC · Bổ sung và xác minh '+cid;
  record=await call('POST',base+`/findings/${rid}/actions`,{expected_version:record.version,title,
   steps:cid==='A.8.13'?'Khôi phục chính bản sao sang tệp restored trên container mới, mạng tắt; đọc bytes độc lập.':
    'Vai trò thử nộp chứng từ mới có phạm vi; giữ nguyên nguồn trước và yêu cầu người thẩm định rà lại.',
   acceptance:'Đối chiếu nguồn cùng đối tượng, kỳ và rubric; chỉ đóng phần có căn cứ, giữ thiếu nguồn hoặc mâu thuẫn.',
   department:'ABC / '+(cid.startsWith('A.6')?'Nhân sự':'IT và ATTT'),resources:'Dữ liệu tổng hợp và lab cô lập',
   tasks:['Nộp hoặc thu đúng bằng chứng mới','Đọc lại kết quả và chuyển vai trò xác minh']});
  const action=record.document.actions.at(-1).action_id,path=base+`/findings/${rid}/actions/${action}`;
  const event=async(command,data={},role)=>{record=await call('POST',path+'/events',{
   command,expected_version:record.version,note:'MÔ PHỎNG ABC: vai trò thử theo đúng nguồn và phạm vi; không phải xác nhận chuyên gia.',...data},role?actors[role].token:headers.Authorization);};
  await page.goto(`/#view=scope56&assessment=${aid}&control=${cid}&finding=${rid}`);await page.reload();
  const card=page.locator('article').filter({has:page.getByRole('heading',{name:title,exact:true})}).last();
  await expect(card).toBeVisible();
  await card.getByLabel(/Ghi chú thao tác/).fill('Phê duyệt thử: chỉ bổ sung hồ sơ tổng hợp và phép khôi phục trong container riêng.');
  await card.getByRole('combobox',{name:'Người thực hiện',exact:true}).selectOption(actors.operator.id);
  await card.getByLabel('Hạn hoàn thành',{exact:true}).fill('2026-12-31');
  const approved=page.waitForResponse(r=>r.url().endsWith(path+'/events')&&r.request().method()==='POST');
  await card.getByRole('button',{name:'Duyệt và giao thực hiện',exact:true}).click();
  expect((await approved).status()).toBe(200);
  record=(await call('GET',base)).records.find(r=>r.record_id===rid);
  await event('start',{},'operator');
  const repaired=execFileSync(process.env.ISO_PYTHON_EXE,['-B','-X','utf8','-m','scripts.abc_acceptance_fixtures',
   '--assessment',aid,'--output',root,'--repair',cid],{cwd:'..',encoding:'utf8',timeout:120000}).trim();
  await page.goto(`/#view=scope56&assessment=${aid}&control=${cid}`);
  for(const file of await readdir(repaired)){
   await page.getByLabel('Xuất xứ / đơn vị cung cấp',{exact:true}).fill('MÔ PHỎNG · nguồn bổ sung sau phê duyệt thử, giữ nguyên nguồn cũ');
   await page.getByLabel('Chọn bản gốc bằng chứng',{exact:true}).setInputFiles(join(repaired,file));
   await page.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();
   await expect(page.getByText('Đã lưu nguồn mới',{exact:true})).toBeVisible();
  }
  const pending=page.waitForResponse(r=>r.request().method()==='POST'&&r.url().includes('/controls/'+cid+'/run'));
  await page.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();
  const start=await pending;expect(start.status(),await start.text()).toBe(202);const job=await start.json();
  await expect.poll(async()=>(await call('GET','/api/jobs/'+job.job_id)).status,{timeout:240000}).toBe('SUCCEEDED');
  const after=await call('GET','/api/jobs/'+job.job_id+'/report');
  const current=(await call('GET',scope)).controls.find(c=>c.control_id===cid);
  const fresh=current.evidence.filter(e=>!initial.evidence.some(old=>old.evidence_id===e.evidence_id));
  expect(fresh.length).toBeGreaterThan(0);
  for(const task of record.document.actions.at(-1).tasks)await event('task',{task_id:task.task_id,done:true},'operator');
  for(const source of fresh)await event('attach',{evidence_id:source.evidence_id},'operator');
  await event('submit',{},'operator');
  const ids=current.evidence.map(e=>e.evidence_id),technical=after.control_record_report;
  const verdicts=current.pass_criteria.map((_,i)=>{
   const result=technical?.criteria?.[i]?.conclusion;
   return result==='Compliant'?'met':result==='Non-Compliant'?'not_met':'unknown';
  });
  const targetMet=verdicts[criterion]==='met';
  // A narrow machine check cannot establish the other catalog criteria.
  const reviewConclusion=verdicts.includes('unknown')?'Insufficient Evidence':
   verdicts.every(v=>v==='met')?'Compliant':verdicts.every(v=>v==='not_met')?'Non-Compliant':'Partially Compliant';
  const review=await call('POST',scope+'/reviews',{control_id:cid,review_token:current.review_token,
   conclusion:reviewConclusion,rationale:'MÔ PHỎNG ABC: đối chiếu kết quả đọc mới và nguồn gốc; phần thiếu hoặc mâu thuẫn tiếp tục để rà soát.',
   evidence_ids:ids,criteria_reviews:verdicts.map((verdict,i)=>({criterion_index:i,verdict,
    rationale:verdict==='met'?'Nguồn mới đúng phạm vi của phép kiểm đã khớp trong hồ sơ thử.':'Chưa đủ căn cứ hoặc còn sai khác trong nguồn; không đổi thành đạt.',
    evidence_ids:verdict==='unknown'?[]:ids}))},actors.verifier.token);
  await event('verify',{outcome:targetMet?'accepted':'more_information'},'verifier');
  if(targetMet)await event('close',{},'verifier');
  expect(record.document.baseline).toEqual(baseline);
  await call('POST',scope+'/decisions',{control_id:cid,applicable:true,reason:'MÔ PHỎNG ABC có đối tượng thuộc phạm vi kiểm tra.',
   treatment:targetMet?'Duy trì chứng từ và rà lại hồ sơ thật trước áp dụng ngoài lab.':'Bổ sung căn cứ để giải quyết nguồn thiếu hoặc mâu thuẫn; chưa đóng toàn control.',
   treatment_owner:'ABC trial business admin',treatment_due:'2026-12-31',verification_plan:'Người có quyền đọc lại nguồn gốc và kiểm tra đối tượng tương ứng.'});
  await writeFile(join(out,'abc-'+cid+'-after-report.json'),JSON.stringify(after,null,2));
  const final=(await call('GET',base)).records.find(r=>r.record_id===rid);
  await page.goto(`/#view=scope56&assessment=${aid}&control=${cid}&finding=${rid}&job=${job.job_id}`);await page.reload();
  await page.screenshot({path:join(out,'abc-'+cid+'-remediation.png')});
  proofs.push({control_id:cid,record_id:rid,action_id:action,assessment_id:aid,before:baselineReport,
   after,baseline,review,final,source_ids:fresh.map(e=>e.evidence_id),target_met:targetMet,
   state:final.document.actions.at(-1).state,synthetic_roles:true,expert_labels:0});
  await writeFile(join(out,'abc-remediation-proof.json'),JSON.stringify(proofs,null,2));
 }
 const finalScope=await call('GET',scope);expect(finalScope.soa.approval).toBe('DRAFT_NOT_APPROVED');
 for(const ext of ['json','pdf','xlsx']){
  const response=await request.get(base+'/report'+(ext==='json'?'':'.'+ext),{headers});expect(response.ok()).toBe(true);
  await writeFile(join(out,'abc-business-handover.'+ext),await response.body());
 }
 await page.goto(`/#view=scope56&assessment=${aid}&control=A.8.13`);
 await page.getByText('Quản lý nguồn, tiêu chí và hồ sơ bàn giao',{exact:true}).click();
 const pending=page.waitForEvent('download');await page.getByRole('button',{name:'Xuất SoA JSON',exact:true}).click();
 await(await pending).saveAs(join(out,'abc-soa-final.json'));
 return proofs;
}
