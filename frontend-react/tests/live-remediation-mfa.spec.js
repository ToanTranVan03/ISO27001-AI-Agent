import {test,expect} from '@playwright/test';
import {createHash,randomUUID} from 'node:crypto';
import {readFile,writeFile} from 'node:fs/promises';
test.use({baseURL:process.env.UI_BASE_URL,channel:'msedge',video:process.env.ISO_DEMO_VIDEO==='1'?'on':'off',launchOptions:{slowMo:process.env.ISO_DEMO_SLOW==='1'?1800:0}});
test.setTimeout(360000);

test('real remediation: approve, assign, evidence, reject, recheck, verify, preserve and export',async({request,page},testInfo)=>{
 page.setDefaultTimeout(20000);
 const startedAt=Date.now();
 const chapter=name=>{if(process.env.ISO_DEMO_VIDEO==='1')console.log('DEMO_CHAPTER',Math.floor((Date.now()-startedAt)/1000),name);};
 test.skip(process.env.ISO_ISOLATED_TEST!=='1'||!/^iso_acceptance_[a-f0-9]{12}$/.test(process.env.ISO_ISOLATED_DBNAME||''),'Disposable database required');
 const login=async(user,password)=>{const r=await request.post('/api/auth/login',{data:{username:user,password}});expect(r.status()).toBe(200);return (await r.json()).access_token;};
 const admin=await login('release_admin',process.env.INITIAL_ADMIN_PASSWORD);
 const call=async(method,url,body,token=admin,expected=200)=>{
  const r=await request.fetch(url,{method,headers:{Authorization:`Bearer ${token}`},data:body,timeout:240000});
  expect(r.status(),await r.text()).toBe(expected);return r.json();
 };
 const aid=(await call('GET','/api/assessments'))[0].assessment_id,base=`/api/assessments/${aid}`;
 const scopePath=base+'/enterprise/scope56',path=base+'/remediation';
 const person=await call('POST','/api/team/users',{username:'remediation_operator',display_name:'SYNTHETIC enterprise operator',password:process.env.ISO_ASSESSOR_PASSWORD},admin,201);
 const operator=await login('remediation_operator',process.env.ISO_ASSESSOR_PASSWORD);
 const helperPerson=await call('POST','/api/team/users',{username:'remediation_helper',display_name:'SYNTHETIC collaborator',password:process.env.ISO_ASSESSOR_PASSWORD},admin,201);
 const helper=await login('remediation_helper',process.env.ISO_ASSESSOR_PASSWORD);
 await call('PUT',path+'/roles',{user_id:person.user_id,role:'operator'});
 await call('PUT',path+'/roles',{user_id:helperPerson.user_id,role:'operator'});
 await call('GET',`/api/assessments/${randomUUID()}/remediation`,undefined,operator,403);
 await call('PUT',path+'/context',{expected_version:0,name:'ABC Lab — doanh nghiệp giả lập',sector:'Dịch vụ phần mềm · doanh nghiệp nhỏ giả lập',isms_scope:'MÔ PHỎNG: phạm vi một đích Linux với iso-demo-inventory, yêu cầu phiên bản 1.1.0, và một tài khoản thử theo chính sách MFA LAB-ADMIN-MFA.',locations:'Test location',departments:'Test IT',assets_systems:'Linux Debian / iso-demo-inventory và IAM-LAB / labadmin-mfa-demo / LAB-ADMIN-MFA',obligations:'Not assessed; synthetic test only',risks:'Unverified sample risk',contact:'Synthetic test owner'});
 await call('PUT',path+'/context',{expected_version:0,name:'test',sector:'test',isms_scope:'Stale edit should fail',locations:'',departments:'',assets_systems:'',obligations:'',risks:'',contact:''},admin,409);
 const initial=(await call('GET',scopePath)).controls.find(c=>c.control_id==='A.8.5');
 const criterionIndex=initial.pass_criteria.findIndex(text=>/MFA|đa yếu tố|đa nhân tố|2FA/i.test(text));
 expect(criterionIndex,JSON.stringify(initial.pass_criteria)).toBeGreaterThanOrEqual(0);
 const source=async (name,content,token=admin)=>{
  const response=await request.post(scopePath+'/controls/A.8.5/sources/upload',{headers:{Authorization:`Bearer ${token}`},multipart:{evidence_type:initial.expected_evidence_types[0],origin:'SYNTHETIC: export từ bộ giả lập IAM cô lập',file:{name:name+'.txt',mimeType:'text/plain',buffer:Buffer.from(content)}}});
  expect(response.status(),await response.text()).toBe(201);return (await response.json()).evidence_id;
 };
 await page.goto('/');
 await page.getByLabel('Tên đăng nhập',{exact:true}).fill('release_admin');
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);
 await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
 await page.getByText('Tư vấn & khắc phục · từ phát hiện đến xác minh',{exact:true}).click();
 const baselineResponse=page.waitForResponse(r=>r.url().endsWith('/mfa-lab/baseline')&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Thu nguồn MFA ban đầu từ lab',exact:true}).click();
 const baselineResult=await baselineResponse;
 expect(baselineResult.status(),await baselineResult.text()).toBe(201);
 const baselineId=(await baselineResult.json()).evidence_id;
 const c=(await call('GET',scopePath)).controls.find(c=>c.control_id==='A.8.5');
 const review=async (control,verdict,eid,conclusion)=>call('POST',scopePath+'/reviews',{control_id:control.control_id,review_token:control.review_token,conclusion,rationale:'Mô phỏng: đối chiếu tài khoản labadmin-mfa-demo và chính sách LAB-ADMIN-MFA trong IAM-LAB.',evidence_ids:[eid],criteria_reviews:control.pass_criteria.map((_,i)=>({criterion_index:i,verdict:i===criterionIndex?verdict:'unknown',rationale:'Mô phỏng: chỉ đánh giá chính sách MFA của tài khoản labadmin-mfa-demo.',evidence_ids:i===criterionIndex?[eid]:[]}))});
 await review(c,'not_met',baselineId,c.pass_criteria.length===1?'Non-Compliant':'Insufficient Evidence');
 const findingSection=page.locator('details').filter({has:page.locator('summary').filter({hasText:'Ghi nhận phát hiện trên snapshot hiện tại'})}).last();
 await findingSection.locator('summary').first().click();
 await findingSection.getByRole('combobox',{name:'Control',exact:true}).selectOption('A.8.5');
 await findingSection.getByRole('combobox',{name:'Phạm vi phát hiện',exact:true}).selectOption(String(criterionIndex));
 await findingSection.getByLabel('Phát hiện / khoảng cách',{exact:true}).fill('MÔ PHỎNG: labadmin-mfa-demo đăng nhập được khi thiếu yếu tố thứ hai.');
 await findingSection.getByLabel('Địa điểm, tài sản hoặc quy trình',{exact:true}).fill('IAM-LAB / labadmin-mfa-demo / LAB-ADMIN-MFA');
 await findingSection.getByLabel('Giả thuyết nguyên nhân — cần xác nhận',{exact:true}).fill('Chính sách lab chưa bắt buộc MFA.');
 const findingResponse=page.waitForResponse(r=>r.url().endsWith('/remediation/findings')&&r.request().method()==='POST');
 await findingSection.getByRole('button',{name:'Lưu phát hiện và baseline'}).click();
 const savedFinding=await findingResponse;
 expect(savedFinding.status(),await savedFinding.text()).toBe(201);
 let record=await savedFinding.json();
 const originalBaseline=structuredClone(record.document.baseline),rid=record.record_id;
 const draftResponse=await request.post(path+`/findings/${rid}/ai-proposal`,{headers:{Authorization:`Bearer ${admin}`},data:{expected_version:record.version},timeout:240000});
 const draft=await draftResponse.json();
 await testInfo.attach('qwen-result',{body:JSON.stringify({status:draftResponse.status(),draft},null,2),contentType:'application/json'});
 expect([200,502]).toContain(draftResponse.status());
 if(draftResponse.ok())expect(draft.document.actions[0].proposal_origin).toBe('OLLAMA_DRAFT_REQUIRES_REVIEW');
 record=(await call('GET',path)).records.find(r=>r.record_id===rid);
 const action={title:'Bắt buộc MFA cho labadmin-mfa-demo trong IAM-LAB',steps:'Trong IAM-LAB, áp dụng LAB-ADMIN-MFA cho labadmin-mfa-demo; xuất cấu hình, thử đăng nhập và lưu kết quả xác nhận MFA.',acceptance:'Đối chiếu labadmin-mfa-demo thuộc chính sách LAB-ADMIN-MFA và lần thử đăng nhập yêu cầu MFA.',department:'Test HR',resources:'Test owner and isolated record',tasks:['Đối chiếu phạm vi chính sách','Thử đăng nhập và nộp bằng chứng']};
 await call('POST',path+`/findings/${rid}/actions`,{...action,expected_version:record.version},operator,403);
 record=await call('POST',path+`/findings/${rid}/actions`,{...action,expected_version:record.version});
 const actionIndex=record.document.actions.length-1;
 const act=record.document.actions[actionIndex].action_id;
 const event=async(command,payload={},token=admin,expected=200)=>{
  const value=await call('POST',path+`/findings/${rid}/actions/${act}/events`,{command,expected_version:record.version,note:'SYNTHETIC acceptance test, not professional verification',...payload},token,expected);
  if(expected===200)record=value;return value;
 };
 const labPath=path+`/findings/${rid}/actions/${act}/mfa-lab`;
 const executeBody=()=>({expected_version:record.version,operation:'require_second_factor_labadmin_demo'});
 await call('POST',labPath,executeBody(),admin,409);
 await event('approve',{assignee:person.user_id,collaborator_ids:[person.user_id],due_date:'2099-12-31'},admin,422);
 await page.getByRole('button',{name:'Làm mới khắc phục',exact:true}).click();
 const actionCard=page.locator('article').filter({has:page.getByRole('heading',{name:action.title,exact:true})}).last();
 const actionNote=actionCard.getByLabel(/Ghi chú thao tác/);
 await actionNote.fill('Duyệt thử thao tác MFA trên đúng tài khoản lab.');
 await actionCard.getByRole('combobox',{name:'Người thực hiện',exact:true}).selectOption(person.user_id);
 await actionCard.getByRole('listbox',{name:'Người phối hợp (tùy chọn)',exact:true}).selectOption(helperPerson.user_id);
 await actionCard.getByLabel('Hạn hoàn thành',{exact:true}).fill('2099-12-31');
 const approvalResponse=page.waitForResponse(r=>r.url().endsWith('/actions/'+act+'/events')&&r.request().method()==='POST');
 await actionCard.getByRole('button',{name:'Duyệt và giao thực hiện',exact:true}).click();
 const approved=await approvalResponse;
 expect(approved.status(),await approved.text()).toBe(200);
 record=await approved.json();
 await call('POST',labPath,executeBody(),operator,403);
 await page.getByRole('button',{name:'Làm mới khắc phục',exact:true}).click();
 await page.getByRole('button',{name:'Xác nhận chạy công cụ MFA lab',exact:true}).click();
 await expect(page.getByText('Biên nhận công cụ · VERIFIED_MET',{exact:true})).toBeVisible();
 const receiptDownload=page.waitForEvent('download');
 await page.getByRole('button',{name:'Tải biên nhận kỹ thuật JSON',exact:true}).click();
 const receiptFile=await receiptDownload;
 expect(receiptFile.suggestedFilename()).toMatch(/^mfa-lab-.*[.]json$/);
 await receiptFile.saveAs(testInfo.outputPath('mfa-lab-receipt.json'));
 record=(await call('GET',path)).records.find(r=>r.record_id===rid);
 const activeReceipt=record.document.actions[actionIndex].mfa_lab_receipt;
 expect(activeReceipt.before.observations.no_second_factor.response).toMatch(/^200/);
 expect(activeReceipt.after.observations.no_second_factor.response).toMatch(/^403/);
 await call('POST',labPath,executeBody(),admin,409);
 expect((await call('GET',path,undefined,helper)).records.some(r=>r.record_id===rid)).toBe(true);
 const employeeContext=await page.context().browser().newContext({baseURL:process.env.UI_BASE_URL});
 const employeePage=await employeeContext.newPage();
 try{
  await employeePage.goto('/');
  await employeePage.getByLabel('Tên đăng nhập',{exact:true}).fill('remediation_operator');
  await employeePage.getByLabel('Mật khẩu',{exact:true}).fill(process.env.ISO_ASSESSOR_PASSWORD);
  await employeePage.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
  await employeePage.getByText('Tư vấn & khắc phục · từ phát hiện đến xác minh',{exact:true}).click();
  await expect(employeePage.getByText(action.title,{exact:true})).toBeVisible();
  await employeePage.getByRole('button',{name:'Mở hồ sơ control để nộp nguồn',exact:true}).click();
  await expect(employeePage.getByText('Nộp hồ sơ, log hoặc cấu hình gốc',{exact:true})).toBeVisible();
 }finally{await employeeContext.close();}
 await event('start',{},helper);
 await event('submit',{},helper,403);
 await event('submit',{},operator,409);
 for(const task of record.document.actions[actionIndex].tasks)await event('task',{task_id:task.task_id,done:true},operator);
 const eid=await source('mfa-incomplete','MÔ PHỎNG IAM-LAB: labadmin-mfa-demo enrolled=true; chưa có thông tin áp dụng chính sách.',operator);
 await event('attach',{evidence_id:eid},operator);
 await event('submit',{},operator);
 await event('verify',{outcome:'accepted'},operator,403);
 await event('verify',{outcome:'accepted'},admin,409);
 await event('verify',{outcome:'partial'});
 expect(record.document.actions[actionIndex].state).toBe('REWORK');
 await page.getByRole('button',{name:'Làm mới khắc phục',exact:true}).click();
 const published=page.waitForResponse(r=>r.url().endsWith('/mfa-lab/source')&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Lưu biên nhận vào nguồn A.8.5',exact:true}).click();
 const publishedResult=await published;
 expect(publishedResult.status(),await publishedResult.text()).toBe(201);
 const corrected=(await publishedResult.json()).evidence_id;
 const reused=await call('POST',labPath+'/source',{},admin,201);
 expect(reused.evidence_id).toBe(corrected);
 expect(reused.reused).toContain(corrected);
 await event('attach',{evidence_id:corrected},operator);
 await event('submit',{},operator);
 const current=(await call('GET',scopePath)).controls.find(c=>c.control_id==='A.8.5');
 await page.getByRole('button',{name:'Làm mới khắc phục',exact:true}).click();
 await actionCard.getByRole('button',{name:'Mở tiêu chí và bằng chứng để thẩm định',exact:true}).click();
 await page.locator('summary').filter({hasText:'02 · Thẩm định kết luận trên nguồn hiện hành'}).click();
 for(const [index] of current.pass_criteria.entries()){
  await page.getByLabel('Kết quả tiêu chí '+(index+1),{exact:true}).selectOption(index===criterionIndex?'met':'unknown');
  await page.getByLabel('Căn cứ tiêu chí '+(index+1),{exact:true}).fill(index===criterionIndex?'Biên nhận lab cho thấy thiếu yếu tố thứ hai bị từ chối.':'Chưa có nguồn cho tiêu chí ngoài phép thử MFA.');
 }
 await page.getByLabel('Nguồn tiêu chí '+(criterionIndex+1),{exact:true}).selectOption(corrected);
 await page.getByLabel('Kết luận thẩm định',{exact:true}).selectOption(current.pass_criteria.length===1?'Compliant':'Insufficient Evidence');
 await page.getByLabel('Căn cứ thẩm định',{exact:true}).fill('Đã đọc biên nhận trước và sau cho LAB-ADMIN-MFA và tài khoản tổng hợp.');
 const reviewResponse=page.waitForResponse(r=>r.url().endsWith('/scope56/reviews')&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Người đánh giá xác nhận',exact:true}).click();
 const reviewed=await reviewResponse;
 expect(reviewed.status(),await reviewed.text()).toBe(200);
 await page.getByRole('button',{name:'Làm mới khắc phục',exact:true}).click();
 await actionNote.fill('Đã đối chiếu nguồn lab sau khắc phục và thẩm định tiêu chí.');
 const verifyResponse=page.waitForResponse(r=>r.url().endsWith('/actions/'+act+'/events')&&r.request().method()==='POST');
 await actionCard.getByRole('button',{name:'Xác minh đạt',exact:true}).click();
 const verified=await verifyResponse;
 expect(verified.status(),await verified.text()).toBe(200);
 record=await verified.json();
 const mfaHistory=record.document.actions[actionIndex].verifications;
 expect(mfaHistory[0].evidence_at_verification.map(ref=>ref.evidence_id)).toEqual([eid]);
 expect(mfaHistory[0].cited_evidence_ids).toBeNull();
 expect(mfaHistory[1].evidence_at_verification.map(ref=>ref.evidence_id)).toEqual([eid,corrected]);
 expect(mfaHistory[1].cited_evidence_ids).toEqual([corrected]);
 const mfaHistoryPanel=actionCard.locator('details').filter({has:page.locator('summary').filter({hasText:'Lịch sử xác minh'})});
 await mfaHistoryPanel.locator('summary').click();
 await expect(mfaHistoryPanel.getByText('Mã nguồn viện dẫn khi xác minh đạt: '+corrected,{exact:true})).toBeVisible();
 await expect(mfaHistoryPanel.getByText('Nguồn đã gắn tại lần xác minh',{exact:true})).toHaveCount(2);
 await event('close');
 expect(record.document.baseline).toEqual(originalBaseline);
 expect(record.document.actions[actionIndex].state).toBe('CLOSED');
 const outside=await call('POST','/api/clients',{name:'SYNTHETIC outside company',sector:'Acceptance',contact:'Test',campaign:{name:'Other assessment',isms_scope:'Unrelated isolated scope'}},admin,201);
 const otherPath='/api/assessments/'+outside.campaign.assessment_id+'/remediation';
 await call('GET',otherPath,undefined,operator,403);
 await call('POST',otherPath+'/findings/'+rid+'/actions',{...action,expected_version:record.version},operator,403);
 const blocked=await request.get(otherPath+'/report.pdf',{headers:{Authorization:`Bearer ${operator}`}});
 expect(blocked.status()).toBe(403);
 const report=await call('GET',path+'/report');expect(report.certification_claim).toBe(false);
 expect(report.records.find(r=>r.record_id===rid).document.baseline).toEqual(originalBaseline);
 for(const extension of ['csv','html']){
  const exported=await request.get(path+'/report.'+extension,{headers:{Authorization:`Bearer ${admin}`}});
  expect(exported.status()).toBe(200);expect(await exported.text()).toContain('A.8.5');
  if(extension==='html')expect(await exported.text()).toContain('VERIFIED_MET');
  expect(exported.headers()['content-type']).toContain(extension==='csv'?'text/csv':'text/html');
 }
 await page.getByRole('button',{name:'Làm mới khắc phục',exact:true}).click();
 const linuxLab=process.env.ISO_TEST_LINUX_LAB==='1';
 const noOp=linuxLab&&process.env.ISO_TEST_A88_NOOP==='1';
 chapter('a88-start');
 let studyRunId;
 if(linuxLab){
  const a8Path=base+'/a8/runs';
  const run=await call('POST',a8Path,{profile:'mixed',mode:'rules',transport:'live'},admin,202);
  studyRunId=run.run_id;
  const runPath=a8Path+'/'+studyRunId;
  await expect.poll(async()=>(await call('GET',runPath)).state,{timeout:120000}).not.toBe('running');
  const finished=await call('GET',runPath);
  expect(finished.state,finished.error).toBe('finished');
  const blind=await call('GET',runPath,undefined,operator);
  expect(blind.blind).toBe(true);
  expect(blind.report).toBeUndefined();
  expect(blind.evidence_pack.find(row=>row.control_id==='A.8.8').evidence.facts).toBeUndefined();
  await call('POST',runPath+'/import-sources',{});
 }
 if(linuxLab)await page.getByRole('combobox',{name:'Môi trường thu nguồn đầu',exact:true}).selectOption('linux_lab');
 const softwareBaselineResponse=page.waitForResponse(r=>r.url().endsWith('/software-lab/baseline')&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Thu phiên bản ứng dụng mẫu từ lab',exact:true}).click();
 const softwareBaselineResult=await softwareBaselineResponse;
 expect(softwareBaselineResult.status(),await softwareBaselineResult.text()).toBe(201);
 const softwareBaseline=(await softwareBaselineResult.json()).evidence_id;
 const a88=(await call('GET',scopePath)).controls.find(row=>row.control_id==='A.8.8');
 const baselineSource=a88.evidence.find(e=>e.evidence_id===softwareBaseline);
 expect(baselineSource).toBeTruthy();
 const studySource=linuxLab?a88.evidence.find(e=>e.a8_capture?.run_id===studyRunId):null;
 if(linuxLab)expect(studySource?.a8_capture.sample_application?.baseline_artifact_sha256).toBe(baselineSource.software_lab.binding.baseline_artifact_sha256);
 const description=linuxLab?'Ứng dụng mẫu đang ở 1.0.0. Rubric lab yêu cầu đúng phiên bản 1.1.0.':'MÔ PHỎNG: ứng dụng mẫu đang chạy phiên bản 1.0.0';
 const softwareForm=page.locator('details').filter({has:page.locator('summary').filter({hasText:'Ghi nhận phát hiện trên snapshot hiện tại'})}).last();
 await softwareForm.getByRole('combobox',{name:'Control',exact:true}).selectOption('A.8.8');
 await softwareForm.getByRole('combobox',{name:'Nguồn đầu ứng dụng mẫu',exact:true}).selectOption(softwareBaseline);
 if(linuxLab)await softwareForm.getByRole('combobox',{name:'Bản thu Thực nghiệm A.8 làm căn cứ',exact:true}).selectOption(studySource.evidence_id);
 await softwareForm.getByRole('textbox',{name:'Phát hiện / khoảng cách',exact:true}).fill(description);
 await softwareForm.getByRole('textbox',{name:'Địa điểm, tài sản hoặc quy trình',exact:true}).fill('Kho ứng dụng thử');
 await softwareForm.getByRole('textbox',{name:'Giả thuyết nguyên nhân — cần xác nhận',exact:true}).fill('Ứng dụng mẫu được cấu hình phiên bản ban đầu');
 const createSoftware=page.waitForResponse(r=>r.url().endsWith('/remediation/findings')&&r.request().method()==='POST');
 await softwareForm.getByRole('button',{name:linuxLab?'Agent đánh giá và tạo nháp từ nguồn Linux':'Lưu phát hiện và baseline'}).click();
 const softwareCreated=await createSoftware;
 expect(softwareCreated.status(),await softwareCreated.text()).toBe(201);
 let software=await softwareCreated.json();
 if(linuxLab){expect(software.document.a8_capture).toEqual(studySource.a8_capture);expect(software.document.agent_before.decision).toBe('PROPOSE_UPDATE');}
 const trackedId=software.record_id;
 const other=await call('POST',path+'/findings',{
  control_id:'A.8.8',expected_review_token:a88.review_token,software_baseline_id:softwareBaseline,
  description:'MÔ PHỎNG: phát hiện thứ hai cùng control, để kiểm tra định tuyến.',
  location:'Kho ứng dụng thử',root_cause:'Ca đối chứng điều hướng'
 },admin,201);
 const softwarePath=path+'/findings/'+software.record_id+'/actions';
 await page.getByRole('button',{name:'Làm mới khắc phục',exact:true}).click();
 const updateFinding=page.locator('article').filter({has:page.getByRole('heading',{name:description,exact:true})}).last();
 if(!linuxLab){
 await updateFinding.getByText('Đề xuất kế hoạch cho phát hiện này',{exact:true}).click();
 await updateFinding.getByRole('button',{name:'Điền mẫu khắc phục theo control',exact:true}).click();
 const draftSaved=page.waitForResponse(r=>r.url().endsWith('/findings/'+software.record_id+'/actions')&&r.request().method()==='POST');
 await updateFinding.getByRole('button',{name:'Lưu đề xuất chờ duyệt',exact:true}).click();
 const savedDraft=await draftSaved;
 expect(savedDraft.status(),await savedDraft.text()).toBe(200);
 software=await savedDraft.json();
 expect(software.document.actions[0].title).toContain('Kiểm kê phiên bản');
 }
 const softwareTitle=software.document.actions[0].title;
 expect(software.document.actions[0].state).toBe('PENDING_APPROVAL');
 const appAction=software.document.actions[0].action_id;
 const updatePath=softwarePath+'/'+appAction+'/software-lab';
 const updateBody=()=>({expected_version:software.version,operation:'replace_disposable_application'});
 await call('POST',updatePath,updateBody(),admin,409);
 const approvalCard=updateFinding.locator('article').filter({has:page.getByRole('heading',{name:softwareTitle,exact:true})}).last();
 await approvalCard.getByLabel(/Ghi chú thao tác/).fill('Duyệt cập nhật duy nhất ứng dụng mẫu trong thư mục tạm.');
 await approvalCard.getByRole('combobox',{name:'Người thực hiện',exact:true}).selectOption(person.user_id);
 await approvalCard.getByLabel('Hạn hoàn thành',{exact:true}).fill('2099-12-31');
 const approveSoftware=page.waitForResponse(r=>r.url().endsWith('/'+appAction+'/events')&&r.request().method()==='POST');
 await approvalCard.getByRole('button',{name:'Duyệt và giao thực hiện',exact:true}).click();
 const softwareApproved=await approveSoftware;
 expect(softwareApproved.status(),await softwareApproved.text()).toBe(200);
 software=await softwareApproved.json();
 await updateFinding.getByRole('button',{name:'Theo dõi phát hiện này',exact:true}).click();
 const marker=page.getByRole('complementary',{name:'Phát hiện đang theo dõi'});
 for(const screen of ['Doanh nghiệp','Thực nghiệm A.8','Hồ sơ ISO','Tổng quan 56 control']){
  await marker.getByRole('button',{name:screen+' · phát hiện',exact:true}).click();
  await expect(marker.getByText(trackedId,{exact:true})).toBeVisible();
 }
 await page.reload();
 await expect(marker.getByText(trackedId,{exact:true})).toBeVisible();
 const findingLink=page.url();
 await page.getByRole('textbox',{name:'Mã phát hiện từ báo cáo'}).fill(other.record_id);
 await page.getByRole('button',{name:'Mở theo mã phát hiện'}).click();
 await expect(marker.getByText(other.record_id,{exact:true})).toBeVisible();
 await expect(page.getByRole('heading',{name:description,exact:true})).toHaveCount(0);
 await page.getByRole('textbox',{name:'Mã phát hiện từ báo cáo'}).fill(rid);
 await page.getByRole('button',{name:'Mở theo mã phát hiện'}).click();
 await expect(marker.getByText(rid,{exact:true})).toBeVisible();
 await expect(page).toHaveURL(/control=A\.8\.5/);
 await page.goto(findingLink);
 await expect(marker.getByText(trackedId,{exact:true})).toBeVisible();
 await expect(page.getByRole('heading',{name:other.document.description,exact:true})).toHaveCount(0);
 await call('POST',updatePath,updateBody(),operator,403);
 await page.getByRole('button',{name:'Làm mới khắc phục',exact:true}).click();
 if(linuxLab)await call('POST',updatePath,updateBody(),admin,409);
 const updatedResponse=page.waitForResponse(r=>r.url().endsWith('/software-lab')&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Chạy cập nhật ứng dụng mẫu',exact:true}).click();
 const updated=await updatedResponse;
 expect(updated.status(),await updated.text()).toBe(200);
 software=await updated.json();
 const softwareReceipt=software.document.actions[0].software_lab_receipt;
 expect(softwareReceipt.status).toBe(noOp?'VERIFIED_NOT_MET':'VERIFIED_MET');
 if(noOp)expect(softwareReceipt.fixture).toBe('SYNTHETIC_NOOP_TEST');
 if(linuxLab){expect(softwareReceipt.platform_target).toBe('linux_lab');expect(softwareReceipt.platform_inventory.system).toBe('Linux');}
 expect(softwareReceipt.binding.baseline_evidence_id).toBe(softwareBaseline);
 expect(softwareReceipt.before.version).toBe('1.0.0');
 expect(softwareReceipt.before.sha256).toBe(softwareReceipt.binding.baseline_artifact_sha256);
 expect(softwareReceipt.after.version).toBe(noOp?'1.0.0':'1.1.0');
 expect(softwareReceipt.after.sha256).toBe(noOp?softwareReceipt.before.sha256:softwareReceipt.plan.candidate_sha256);
 expect((await call('GET',scopePath)).controls.find(row=>row.control_id==='A.8.8').human_review_current).toBe(false);
 await call('POST',updatePath,updateBody(),admin,409);
 const softwareSourceResponse=page.waitForResponse(r=>r.url().endsWith('/software-lab/source')&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Lưu biên nhận cập nhật vào nguồn A.8.8',exact:true}).click();
 const softwareSourceResult=await softwareSourceResponse;
 expect(softwareSourceResult.status(),await softwareSourceResult.text()).toBe(201);
 const softwareSource=(await softwareSourceResult.json()).evidence_id;
 const softwareReuse=await call('POST',updatePath+'/source',{},admin,201);
 expect(softwareReuse.reused).toContain(softwareSource);
 const softwareCurrent=(await call('GET',scopePath)).controls.find(row=>row.control_id==='A.8.8');
 expect(softwareCurrent.evidence.some(e=>e.evidence_id===softwareSource)).toBe(true);
 expect(softwareCurrent.human_review_current).toBe(false);
 const softwareEvents=softwarePath+'/'+appAction+'/events';
 await call('POST',softwareEvents,{command:'attach',expected_version:software.version,note:'Thử chặn nguồn ban đầu thay cho phép đo sau.',evidence_id:softwareBaseline},operator,409);
 chapter('a88-employee-start');
 const workContext=await page.context().browser().newContext({baseURL:process.env.UI_BASE_URL,
  ...(process.env.ISO_DEMO_VIDEO==='1'?{recordVideo:{dir:testInfo.outputPath('employee-video'),size:{width:960,height:540}},viewport:{width:1280,height:720}}:{})});
 try {
  const worker=await workContext.newPage();
  await worker.goto('/');
  await worker.getByLabel('Tên đăng nhập',{exact:true}).fill('remediation_operator');
  await worker.getByLabel('Mật khẩu',{exact:true}).fill(process.env.ISO_ASSESSOR_PASSWORD);
  await worker.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
  await worker.getByText('Tư vấn & khắc phục · từ phát hiện đến xác minh',{exact:true}).click();
  const card=worker.locator('article').filter({has:worker.getByRole('heading',{name:softwareTitle,exact:true})}).last();
  await card.getByLabel(/Ghi chú thao tác/).fill('Tôi đã đọc biên nhận quan sát đúng đích và chuyển chuyên viên xác minh.');
  await card.getByRole('button',{name:'Bắt đầu / tiếp tục',exact:true}).click();
  const tasks=card.getByRole('checkbox');
  for(let index=0;index<await tasks.count();index++){
   const taskResult=worker.waitForResponse(r=>r.url().endsWith('/'+appAction+'/events')&&r.request().method()==='POST');
   await tasks.nth(index).click();
   const taskSaved=await taskResult;expect(taskSaved.status(),await taskSaved.text()).toBe(200);
   await expect(tasks.nth(index)).toBeChecked();
  }
  if(linuxLab){
   await expect(card.getByText(/Cần nguồn đo đã lưu từ đúng ứng dụng/)).toBeVisible();
   await expect(card.getByRole('button',{name:'Gửi xác minh — chưa kết luận đạt',exact:true})).toBeDisabled();
   const fresh=(await call('GET',path)).records.find(row=>row.record_id===trackedId);
   await call('POST',softwareEvents,{command:'submit',expected_version:fresh.version,
    note:'Thử gửi khi chưa gắn nguồn đo lại.'},operator,409);
  }
  await card.getByRole('combobox',{name:/Bằng chứng sau thực hiện/}).selectOption(softwareSource);
  const attachment=worker.waitForResponse(r=>r.url().endsWith('/'+appAction+'/events')&&r.request().method()==='POST'&&r.request().postDataJSON().command==='attach');
  await card.getByRole('button',{name:'Gắn nguồn vào hành động',exact:true}).click();
  const attached=await attachment;
  expect(attached.status(),await attached.text()).toBe(200);
  const submitButton=card.getByRole('button',{name:'Gửi xác minh — chưa kết luận đạt',exact:true});
  await expect(card.getByText('Thao tác hoàn tất',{exact:true})).toBeVisible();
  if(noOp){
   await expect(card.getByText('Phép đo sau chưa đáp ứng tiêu chí thử',{exact:true})).toBeVisible();
   await expect(submitButton).toBeDisabled();
   software=await attached.json();
   await call('POST',softwareEvents,{command:'submit',expected_version:software.version,
    note:'Thử gửi dù phần mềm chưa đáp ứng phiên bản.'},operator,409);
  }else{
   await expect(card.getByText('Phép đo sau đáp ứng tiêu chí thử',{exact:true})).toBeVisible();
   const submission=worker.waitForResponse(r=>r.url().endsWith('/'+appAction+'/events')&&r.request().method()==='POST'&&r.request().postDataJSON().command==='submit');
   await submitButton.click();
   const submitted=await submission;expect(submitted.status(),await submitted.text()).toBe(200);
   software=await submitted.json();
  }
  if(linuxLab)expect(software.document.actions[0].agent_after.decision).toBe(noOp?'KEEP_OPEN':'REQUEST_REVIEW');
  if(noOp)expect(software.document.actions[0].state).toBe('IN_PROGRESS');
 }finally{await workContext.close();}
 chapter('a88-employee-end');
 await call('POST',softwareEvents,{command:'verify',expected_version:software.version,note:'Thử chặn người thực hiện tự xác minh.',outcome:'partial'},operator,403);
 await page.getByRole('button',{name:'Làm mới khắc phục',exact:true}).click();
 const softwareCard=page.locator('article').filter({has:page.getByRole('heading',{name:softwareTitle,exact:true})}).last();
 if(!noOp) await test.step('Retain the submitted receipt and history when a reference file is added',async()=>{
  const submittedRecord=software;
  const submittedAction=submittedRecord.document.actions[0];
  expect(submittedAction.state).toBe('AWAITING_VERIFICATION');
  expect(submittedAction.submitted_token).toBeTruthy();
  expect(submittedAction.verifications).toEqual([]);
  expect(submittedAction.evidence.map(e=>e.evidence_id)).toEqual([softwareSource]);
  expect(submittedAction).not.toHaveProperty('reference_files');
  const reviewer=await call('POST','/api/team/users',{
   username:'remediation_reference_verifier',display_name:'SYNTHETIC reference verifier',password:process.env.ISO_ASSESSOR_PASSWORD
  },admin,201);
  await call('PUT',path+'/roles',{user_id:reviewer.user_id,role:'verifier'});
  expect(reviewer.user_id).not.toBe(submittedAction.assignee);
  const reviewerContext=await page.context().browser().newContext({baseURL:process.env.UI_BASE_URL});
  try {
   const reviewPage=await reviewerContext.newPage();
   await reviewPage.goto(findingLink);
   await reviewPage.getByLabel('Tên đăng nhập',{exact:true}).fill('remediation_reference_verifier');
   await reviewPage.getByLabel('Mật khẩu',{exact:true}).fill(process.env.ISO_ASSESSOR_PASSWORD);
   await reviewPage.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
   const reviewCard=reviewPage.locator('article').filter({has:reviewPage.getByRole('heading',{name:softwareTitle,exact:true})}).last();
   const evidencePanel=reviewCard.getByText('Bằng chứng sau khắc phục · 1',{exact:true});
   const receiptName='software-lab-'+softwareReceipt.plan.id+'.json';
   const download=async(name)=>{
    const [file]=await Promise.all([reviewPage.waitForEvent('download'),reviewCard.getByRole('button',{name,exact:true}).click()]);
    return readFile(await file.path());
   };
   await expect(reviewCard.getByText('Chờ xác minh',{exact:true})).toBeVisible();
   await expect(reviewCard.getByText(/Tài liệu tham chiếu/)).toHaveCount(0);
   await evidencePanel.click();
   await expect(reviewCard.getByText(new RegExp(softwareSource))).toBeVisible();
   const original=await download('Tải bản gốc '+receiptName);
   expect(JSON.parse(original).after.version).toBe('1.1.0');
   expect(createHash('sha256').update(original).digest('hex')).toBe(submittedAction.evidence[0].sha256_hash);
   const filename='a88-reference-test.json';
   const buffer=Buffer.from(JSON.stringify({test_data:true, scope:'One disposable lab application', observation:'Supplementary comparison'}));
   const digest=createHash('sha256').update(buffer).digest('hex');
   const uploadReference=async(name)=>{
    await softwareCard.getByLabel('Tệp tham chiếu JSON').setInputFiles({name,mimeType:'application/json',buffer});
    await softwareCard.getByLabel('Mô tả tài liệu tham chiếu').fill('Bản đối chiếu thử bổ sung sau khi gửi xác minh.');
    const [response]=await Promise.all([
     page.waitForResponse(r=>r.url().endsWith('/'+appAction+'/reference-files')&&r.request().method()==='POST'),
     softwareCard.getByRole('button',{name:'Lưu tài liệu tham chiếu',exact:true}).click()
    ]);
    expect(response.status(),await response.text()).toBe(201);
    return response.json();
   };
   await softwareCard.getByText('Tài liệu tham chiếu · 0',{exact:true}).click();
   const first=await uploadReference(filename);
   expect(first).toMatchObject({reused:false,reference:{filename,sha256:digest}});
   await expect(softwareCard.getByText('Tài liệu tham chiếu · 1',{exact:true})).toBeVisible();
   expect(await uploadReference('a88-reference-duplicate.json')).toEqual({...first,reused:true});
   await reviewPage.reload();
   await expect(reviewCard.getByText('Chờ xác minh',{exact:true})).toBeVisible();
   await expect(reviewCard.getByText('Tài liệu tham chiếu · 1',{exact:true})).toBeVisible();
   await expect(reviewCard.getByRole('button',{name:'Tải '+filename,exact:true})).toHaveCount(1);
   await expect(reviewCard.getByRole('button',{name:/duplicate.json/})).toHaveCount(0);
   await expect(reviewCard.getByRole('button',{name:'Lưu tài liệu tham chiếu',exact:true})).toHaveCount(0);
   expect(await download('Tải '+filename)).toEqual(buffer);
   await evidencePanel.click();
   await expect(reviewCard.getByText(new RegExp(softwareSource))).toBeVisible();
   expect(await download('Tải bản gốc '+receiptName)).toEqual(original);
   await reviewPage.getByText(/Lịch sử phát hiện và chuyển trạng thái/).click();
   const referenceEvent=reviewPage.getByText(/ · add_reference_file · /);
   await expect(referenceEvent).toHaveCount(1);
   await expect(referenceEvent).toContainText(digest);
   const reviewerToken=await login('remediation_reference_verifier',process.env.ISO_ASSESSOR_PASSWORD);
   software=(await call('GET',path,undefined,reviewerToken)).records.find(row=>row.record_id===trackedId);
   const {reference_files:references,...actionAfterUpload}=software.document.actions[0];
   expect(actionAfterUpload).toEqual(submittedAction);
   expect(references).toEqual([first.reference]);
   expect(software.version).toBe(submittedRecord.version+1);
   const historyBefore=submittedRecord.document.history;
   const historyAfter=software.document.history;
   expect(historyBefore.some(row=>row.command==='approve')).toBe(true);
   expect(historyBefore.some(row=>row.command==='submit')).toBe(true);
   expect(historyAfter.slice(0,-1)).toEqual(historyBefore);
   expect(historyAfter.at(-1)).toMatchObject({command:'add_reference_file',action_id:appAction});
   const summary={finding:trackedId,action:appAction,reviewer:reviewer.user_id,reference:first.reference,
    before:{state:submittedAction.state,evidence:submittedAction.evidence,verifications:submittedAction.verifications,history:historyBefore},
    after:{state:actionAfterUpload.state,evidence:actionAfterUpload.evidence,verifications:actionAfterUpload.verifications,history:historyAfter}};
   await reviewPage.goto('/#view=scope56&control=A.8.5&assessment='+aid+'&finding='+rid);
   await reviewPage.reload();
   const legacyCard=reviewPage.locator('article').filter({has:reviewPage.getByRole('heading',{name:action.title,exact:true})}).last();
   await expect(legacyCard.getByText('Đã đóng',{exact:true})).toBeVisible();
   await expect(legacyCard.getByText(/Tài liệu tham chiếu/)).toHaveCount(0);
   await legacyCard.getByText('Bằng chứng sau khắc phục · 2',{exact:true}).click();
   const [legacyFile]=await Promise.all([reviewPage.waitForEvent('download'),
    legacyCard.getByRole('button',{name:'Tải bản gốc mfa-incomplete.txt',exact:true}).click()]);
   const legacyDigest=createHash('sha256').update(await readFile(await legacyFile.path())).digest('hex');
   expect(legacyDigest).toBe(record.document.actions[actionIndex].evidence[0].sha256_hash);
   await legacyCard.getByText('Lịch sử xác minh',{exact:true}).click();
   await expect(legacyCard.getByText('Nguồn đã gắn tại lần xác minh',{exact:true})).toHaveCount(2);
   await expect(legacyCard.getByText('Mã nguồn viện dẫn khi xác minh đạt: '+corrected,{exact:true})).toBeVisible();
   await writeFile(testInfo.outputPath('a88-reference-acceptance.json'),JSON.stringify({
    ...summary,legacy:{finding:rid,action:act,state:'CLOSED',reference_count:0,download_sha256:legacyDigest,verifications:2}
   },null,2));
  } finally { await reviewerContext.close(); }
 });
 if(!noOp){
  await softwareCard.getByLabel(/Ghi chú thao tác/).fill('Đã đối chiếu phiên bản ứng dụng mẫu. Phạm vi bản vá hệ điều hành còn thiếu bằng chứng.');
  const decision=page.waitForResponse(r=>r.url().endsWith('/'+appAction+'/events')&&r.request().method()==='POST');
  await softwareCard.getByRole('button',{name:'Cải thiện một phần',exact:true}).click();
  const verificationResponse=await decision;
  expect(verificationResponse.status()).toBe(200);
  const verifiedSoftware=(await verificationResponse.json()).document.actions[0];
  expect(verifiedSoftware.verifications.at(-1).evidence_at_verification).toEqual(verifiedSoftware.evidence);
  expect(verifiedSoftware.verifications.at(-1).reviewer_id).not.toBe(verifiedSoftware.assignee);
  const historyPanel=softwareCard.locator('details').filter({has:page.locator('summary').filter({hasText:'Lịch sử xác minh'})});
  await historyPanel.locator('summary').click();
  await expect(historyPanel.getByText(new RegExp(softwareSource))).toBeVisible();
 }else await expect(softwareCard.getByText(/Phiên bản chưa khớp rubric lab/)).toBeVisible();

 await marker.getByRole('button',{name:'Thực nghiệm A.8 · phát hiện',exact:true}).click();
 const measurement=page.getByRole('region',{name:'Phép đo ứng dụng mẫu A.8.8'});
 await expect(measurement.getByText(new RegExp(softwareReceipt.plan.id))).toBeVisible();
 await expect(measurement.getByText(new RegExp('^Sau: .*'+softwareReceipt.after.sha256))).toBeVisible();
 await expect(measurement.getByText(noOp?/Chưa xác minh xong/:/Cải thiện một phần/)).toBeVisible();
 await page.reload();
 await expect(measurement.getByText(new RegExp(softwareReceipt.plan.id))).toBeVisible();
 await marker.getByRole('button',{name:'Tổng quan 56 control · phát hiện',exact:true}).click();

 for(const [extension,label] of [['xlsx','Tải Excel XLSX'],['pdf','Tải PDF'],['json','Xuất báo cáo trước / sau JSON']]){
  const [download]=await Promise.all([page.waitForEvent('download'),page.getByRole('button',{name:label,exact:true}).click()]);
  await download.saveAs(testInfo.outputPath('mfa-before-after.'+extension));
 }
 chapter('a88-exports');
 await source('mfa-new-observation','MÔ PHỎNG IAM-LAB: quan sát mới cần rà lại chính sách LAB-ADMIN-MFA.');
 const stale=(await call('GET',path+'/report')).records.find(r=>r.record_id===rid);
 expect(stale.verification_stale).toBe(true);
 expect(stale.document.actions[actionIndex].verifications).toHaveLength(2);
 const hidden=await call('GET',path,undefined,operator);expect(hidden.records.some(r=>r.record_id===rid)).toBe(true);
 await call('POST','/api/auth/logout',undefined,operator);
 const again=await login('remediation_operator',process.env.ISO_ASSESSOR_PASSWORD);
 const persisted=await call('GET',path,undefined,again);
 expect(persisted.records.find(r=>r.record_id===rid).document.actions.find(a=>a.action_id===act).state).toBe('CLOSED');
 if(linuxLab){
  await page.goto('/#view=a8&control=A.8.8&assessment='+aid+'&run='+studyRunId);
  await page.getByRole('region',{name:'Phát hiện từ bản thu A.8'}).getByRole('button',{name:new RegExp(trackedId)}).click({timeout:30000});
  await expect(marker.getByText(trackedId,{exact:true})).toBeVisible();
  await marker.getByRole('button',{name:'Thực nghiệm A.8 · phát hiện',exact:true}).click();
  await expect(page).toHaveURL(new RegExp('run='+studyRunId));
 }
 await call('POST','/api/auth/logout',undefined,again);await call('POST','/api/auth/logout');
});
