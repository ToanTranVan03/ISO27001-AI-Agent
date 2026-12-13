import {test,expect} from '@playwright/test';
import {readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {login,saveReview,sha256} from './scope56-lab-helpers.js';
test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined,actionTimeout:15000});
test('56 record profiles through HTTP, graph, PostgreSQL and React report',async({page,request,browser})=>{
 test.setTimeout(800000);
 const fullUI=process.env.ISO_FULL_CONTROL_UI_TRIAL==='1',pageErrors=[];
 page.on('pageerror',error=>pageErrors.push(String(error)));
 expect(process.env.ISO_ISOLATED_TEST).toBe('1');expect(process.env.ISO_RECORD_MATRIX).toBe('1');
 const auth=await request.post('/api/auth/login',{data:{username:process.env.INITIAL_ADMIN_USERNAME,password:process.env.INITIAL_ADMIN_PASSWORD}});expect(auth.ok()).toBeTruthy();
 const token=(await auth.json()).access_token,headers={Authorization:'Bearer '+token};
 const get=async path=>{const r=await request.get(path,{headers});expect(r.ok()).toBeTruthy();return r.json();};
 const clients=await get('/api/clients');
 // Use only the explicitly seeded disposable campaign, never a running main assessment.
 const aid='7f7c009b-bdcd-5b33-934e-15251ad2c976',base=`/api/assessments/${aid}/enterprise/scope56`;
 expect(clients).toBeTruthy();
 const scope=await get(base);expect(scope.controls).toHaveLength(56);
 const add=await request.post('/api/team/users',{headers,data:{username:'record_reviewer',
  display_name:'DỮ LIỆU THỬ · Người thẩm định hồ sơ',password:process.env.ISO_ASSESSOR_PASSWORD}});
 expect(add.status()).toBe(201);const reviewer=await add.json();
 expect((await request.put(`/api/assessments/${aid}/remediation/roles`,{headers,data:{user_id:reviewer.user_id,role:'verifier'}})).ok()).toBe(true);
 await page.goto('/');await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);
 await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
 const results=[];
 const selected=process.env.ISO_RECORD_CONTROLS?.split(',');
 for(const c of scope.controls.filter(c=>!selected||selected.includes(c.control_id))){
  const mark=async step=>{if(fullUI)await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'full-control-ui-step.json'),JSON.stringify({control_id:c.control_id,step,at:new Date().toISOString()}));};
  await mark('prepare');
  const now=new Date(),facts={},policy={};
  for(const r of c.record_evaluation_profile.checks){
   let left=['record-01'],right=['record-01'];
   if(['min','max'].includes(r.op))left=right=5;
   if(r.op==='equal')left=right=r.left.includes('sha256')||r.right.includes('sha256')?'a'.repeat(64):'version-01';
   if(['before','fresh'].includes(r.op)){left=new Date(now-60000).toISOString();right=new Date(+now+86400000).toISOString();}
   facts[r.left]=left;(r.policy?policy:facts)[r.right]=right;
  }
  const original={protocol:'control-record-evidence-v1',rules_version:'control-record-rules-v1',assessment_id:aid,
   control_id:c.control_id,target_id:'synthetic-scope-01',origin_reference:'Synthetic acceptance records, not professional attestation',
   observed_at:new Date(now-60000).toISOString(),valid_until:new Date(+now+86400000).toISOString(),policy_version:'research-1',is_synthetic:true,
   policy_scope:{target_id:'synthetic-scope-01',effective_at:new Date(now-86400000).toISOString(),expires_at:new Date(+now+86400000).toISOString()},facts,policy};
  let upload;
  if(fullUI){
   await mark('open_control');
   await page.goto(`/#view=scope56&assessment=${aid}&control=${c.control_id}`);
   await expect(page.getByRole('heading',{name:c.control_id+' · '+c.name,exact:true})).toBeVisible();
   await page.getByRole('combobox',{name:'Loại bằng chứng',exact:true}).selectOption(c.expected_evidence_types[0]);
   await page.getByLabel('Xuất xứ / đơn vị cung cấp',{exact:true}).fill('MÔ PHỎNG · full control UI acceptance');
   await page.getByLabel('Chọn bản gốc bằng chứng',{exact:true}).setInputFiles({
    name:'record-'+c.control_id+'.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(original))});
   const pending=page.waitForResponse(r=>r.url().endsWith(`/controls/${c.control_id}/sources/upload`)&&r.request().method()==='POST');
   await mark('upload_source');
   await page.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();upload=await pending;
  }else upload=await request.post(base+`/controls/${c.control_id}/sources/upload`,{headers,multipart:{
    file:{name:'record-'+c.control_id+'.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(original))},
    evidence_type:c.expected_evidence_types[0],origin:'SYNTHETIC_RECORD_ACCEPTANCE'}});
  expect(upload.status(),await upload.text()).toBe(201);const source=await upload.json();
  let start;
  if(fullUI){
   await mark('run_first');
   const pending=page.waitForResponse(r=>r.url().includes(`/controls/${c.control_id}/run?`)&&r.request().method()==='POST');
   await page.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();start=await pending;
  }else start=await request.post(`/api/assessments/${aid}/controls/${c.control_id}/run?evidence_only=true`,{headers});
  expect(start.status(),await start.text()).toBe(202);let job=await start.json();const firstJobId=job.job_id;
  let state;
  await expect.poll(async()=>{state=await get('/api/jobs/'+job.job_id);return state.status;},{timeout:180000}).toBe('SUCCEEDED');
  let report=await get('/api/jobs/'+job.job_id+'/report');
  if(fullUI){
   await mark('run_again');
   // A second user-triggered assessment must preserve the first immutable report.
   const pending=page.waitForResponse(r=>r.url().includes(`/controls/${c.control_id}/run?`)&&r.request().method()==='POST');
   await page.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();
   const rerun=await pending;expect(rerun.status()).toBe(202);job=await rerun.json();expect(job.job_id).not.toBe(firstJobId);
   await expect.poll(async()=>{state=await get('/api/jobs/'+job.job_id);return state.status;},{timeout:180000}).toBe('SUCCEEDED');
   expect(await get('/api/jobs/'+firstJobId+'/report')).toEqual(report);
   report=await get('/api/jobs/'+job.job_id+'/report');
  }
  await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'last-record-job.json'),JSON.stringify(report,null,2));
  expect(report.control_record_report?.control_id).toBe(c.control_id);
  expect(report.control_record_report.conclusion).toBe('Compliant');
  expect(report.control_record_report.synthetic).toBe(true);
  expect(report.evidence_ids).toContain(source.evidence_id);
  const updated=(await get(base)).controls.find(x=>x.control_id===c.control_id);
  expect(updated.evidence.find(e=>e.evidence_id===source.evidence_id).is_synthetic).toBe(true);
  if(fullUI||['A.6.2','A.7.2','A.8.28'].includes(c.control_id)){
   await page.goto(`/#view=scope56&assessment=${aid}&control=${c.control_id}&job=${job.job_id}`);
   await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
   await expect(page.getByRole('region',{name:'Kết quả đối chiếu hồ sơ có cấu trúc'})).toBeVisible();
   const [download]=await Promise.all([page.waitForEvent('download'),page.getByRole('button',{name:'Tải báo cáo lượt JSON',exact:true}).click()]);
   await download.saveAs(join(process.env.ISO_ARTIFACT_DIRECTORY,c.control_id+'-matrix-report.json'));
   await page.reload();await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
   await expect(page.getByRole('region',{name:'Kết quả đối chiếu hồ sơ có cấu trúc'})).toContainText('Mô phỏng',{ignoreCase:true});
   const originalDownload=page.waitForEvent('download');
   await page.getByRole('button',{name:'Mở nguồn viện dẫn '+source.evidence_id,exact:true}).first().click();
   const receivedOriginal=await originalDownload;
   expect(sha256(await readFile(await receivedOriginal.path()))).toBe(source.original_sha256);
   if(fullUI)await receivedOriginal.saveAs(join(process.env.ISO_ARTIFACT_DIRECTORY,c.control_id+'-source.json'));
  }
  let surface;
  if(fullUI)surface=await page.evaluate(()=>[...document.querySelectorAll('button,input,select,textarea,form,summary,a')].map(el=>({
   tag:el.tagName,label:(el.getAttribute('aria-label')||el.labels?.[0]?.textContent||(['BUTTON','SUMMARY','A'].includes(el.tagName)?el.textContent:'')||'').trim().slice(0,250),
   type:el.getAttribute('type'),disabled:!!el.disabled}))); // Never capture input values or tokens.
  if(['A.6.2','A.7.2','A.8.28'].includes(c.control_id)){
   const verifier=await browser.newPage({baseURL:process.env.UI_BASE_URL});
   try{
    await login(verifier,reviewer.username,process.env.ISO_ASSESSOR_PASSWORD);
    await verifier.goto(`/#view=scope56&assessment=${aid}&control=${c.control_id}&job=${job.job_id}`);
    await saveReview(verifier,c.pass_criteria.map(()=>[source.evidence_id]),c.pass_criteria.map(()=>
      'Hồ sơ thử đối chiếu hai trường theo quy tắc; chưa xác thực nguồn và chưa đủ kết luận toàn bộ tiêu chí nghiệp vụ.'));
   }finally{await verifier.close();}
   await page.reload();
   await page.getByText('03 · Tính áp dụng & kế hoạch xử lý',{exact:true}).click();
   await page.getByLabel('Tính áp dụng',{exact:true}).selectOption('true');
   await page.getByLabel('Lý do áp dụng',{exact:true}).fill('DỮ LIỆU THỬ · Control thuộc phạm vi ca kiểm hồ sơ.');
   await page.getByLabel('Kế hoạch xử lý',{exact:true}).fill('DỮ LIỆU THỬ · Thu hồ sơ gốc và thẩm định các tiêu chí còn thiếu.');
   await page.getByRole('button',{name:'Admin lưu quyết định / kế hoạch nháp',exact:true}).click();
   await expect(page.getByText('Đã ghi quyết định tính áp dụng; SoA toàn bộ vẫn là dự thảo chờ thẩm định.',{exact:true})).toBeVisible();
   const reviewed=(await get(base)).controls.find(x=>x.control_id===c.control_id);
   expect(reviewed.human_review_current).toBe(true);
   expect(reviewed.human_review.reviewed_by).toBe(reviewer.user_id);
   expect(reviewed.human_review.conclusion).toBe('Insufficient Evidence');
   expect(reviewed.applicability.recorded_by).not.toBe(reviewer.user_id);
  }
  results.push({control_id:c.control_id,job_id:job.job_id,evaluation_id:report.evaluation_id,evidence_id:source.evidence_id,
   conclusion:report.control_record_report.conclusion,criteria_count:report.control_record_report.criteria.length,
   original_sha256:source.original_sha256,synthetic:true,first_job_id:firstJobId,ui_full_path:fullUI,surface});
  if(fullUI)await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'full-control-ui-progress.json'),JSON.stringify({
   scope:'Synthetic supplied-record fields only; not a full ISO audit',results,page_errors:pageErrors},null,2));
 }
 const final=await get(base);expect(final.acceptance.applicability_recorded).toBe(3);
 expect(final.acceptance.controls_with_current_human_review).toBe(3);expect(final.soa.approval).toBe('DRAFT_NOT_APPROVED');
 const pending=page.waitForEvent('download');
 await page.getByText('Quản lý nguồn, tiêu chí và hồ sơ bàn giao',{exact:true}).click();
 await page.getByRole('button',{name:'Xuất SoA JSON',exact:true}).click();
 const soaPath=join(process.env.ISO_ARTIFACT_DIRECTORY,'record-matrix-soa.json');await(await pending).saveAs(soaPath);
 const soa=JSON.parse(await readFile(soaPath));
 expect(pageErrors).toEqual([]);
 for(const id of ['A.6.2','A.7.2','A.8.28']){
  const row=soa.entries.find(r=>r.control_id===id);
  expect(row.human_review_current).toBe(true);expect(row.human_review.evidence_ids).toHaveLength(1);
  expect(row.machine_evaluation_scope).toBe('SUPPLIED_RECORD_FIELDS_ONLY');
  expect(row.record_result_scope.synthetic).toBe(true);
  expect(row.applicability_recorded_by).not.toBe(row.human_review.reviewed_by);
 }
 await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'record-matrix-56.json'),JSON.stringify({protocol:'record-matrix-http-acceptance-v1',
  model_mode:process.env.ISO_CLEAN_DEMO_MODEL?'LOCAL_OLLAMA_SELECTION':'MOCK_TEST_ONLY',rules_classification:true,synthetic:true,
  professional_approval:false,assessment_id:aid,passed:true,exercised_controls:results.length,results},null,2));
});
