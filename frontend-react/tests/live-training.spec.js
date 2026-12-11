import {test,expect as baseExpect} from '@playwright/test';
const expect=baseExpect.configure({timeout:process.env.ISO_CLEAN_DEMO_MODEL?45000:5000});
import {createHash} from 'node:crypto';
import {readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';

test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||(process.platform==='win32'?'msedge':'chromium')});
test.setTimeout(process.env.ISO_CLEAN_DEMO_MODEL?360000:150000);

test('React interview, gated completion, independent retest and review share one training request',async({request,browser},testInfo)=>{
  test.skip(process.env.ISO_ISOLATED_TEST!=='1'||!/^iso_acceptance_[a-f0-9]{12}$/.test(process.env.ISO_ISOLATED_DBNAME||''),'Disposable database only');
  const adminPassword=process.env.INITIAL_ADMIN_PASSWORD, participantPassword=process.env.ISO_ASSESSOR_PASSWORD;
  const login=async(username,password)=>{
    const response=await request.post('/api/auth/login',{data:{username,password}});
    expect(response.status()).toBe(200);return (await response.json()).access_token;
  };
  const admin=await login('release_admin',adminPassword);
  const api=async(method,path,data,token=admin,status=200)=>{
    const response=await request.fetch(path,{method,data,headers:{Authorization:`Bearer ${token}`}});
    expect(response.status(),`${method} ${path}`).toBe(status);return response.json();
  };
  const client=await api('POST','/api/clients',{name:'Mô phỏng · phỏng vấn, đào tạo và kiểm tra lại',sector:'Kiểm thử',contact:'Hồ sơ tổng hợp',campaign:{name:'A.6.3 / A.6.8 · ca đào tạo tổng hợp',isms_scope:'Nhân viên tổng hợp, tình huống nhận diện và báo cáo sự kiện, phục vụ kiểm thử.'}},admin,201);
  const aid=client.campaign.assessment_id, base=`/api/assessments/${aid}`, path=base+'/employee-workflows';
  const company=base+'/enterprise/company', scopePath=base+'/enterprise/scope56';
  const add=(username,display_name,role)=>api('POST',`/api/clients/${client.client_id}/campaigns/${aid}/members`,{username,display_name,password:participantPassword,role},admin,201);
  const employee=await add('training_participant','Nhân viên tổng hợp','operator');
  const reviewer=await add('training_reviewer','Chuyên viên thẩm định thử','verifier');
  const snapshot=await api('GET',company);
  await api('PUT',company+'/inventory/person/EMP-001',{name:'Nhân viên tổng hợp',department:'Phòng kỹ thuật thử',job_title:'Nhân viên',expected_snapshot_hash:snapshot.snapshot_hash,note:'Hồ sơ tổng hợp kiểm thử đào tạo.'});
  await api('PUT',path+'/bindings',{user_id:employee.user_id,employee_id:'EMP-001',note:'Gán danh tính mô phỏng để kiểm thử.'});

  const entry=`/#view=company&assessment=${aid}`;
  const contexts=[];
  const open=async(username,password,route=entry)=>{
    const context=await browser.newContext({baseURL:process.env.UI_BASE_URL});contexts.push(context);
    const page=await context.newPage();page.setDefaultTimeout(process.env.ISO_CLEAN_DEMO_MODEL?45000:12000);await page.goto(route);
    await page.getByLabel('Tên đăng nhập',{exact:true}).fill(username);
    await page.getByLabel('Mật khẩu',{exact:true}).fill(password);
    await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
    const board=page.locator('details').filter({has:page.getByText('Nhân viên thực hiện · đào tạo, NDA, MFA và bàn giao',{exact:true})}).last();
    await expect(board).toBeVisible();
    if(!await board.evaluate(node=>node.open))await board.locator('summary').first().click();
    return page;
  };
  const title='Nhận diện cảnh báo đăng nhập giả và báo cáo nội bộ';
  const card=page=>page.getByRole('article').filter({has:page.getByRole('heading',{name:title,exact:true})});
  const note=async(page,value)=>card(page).getByLabel(`Căn cứ thao tác cho yêu cầu ${title}`).fill(value);
  const staff=await open('release_admin',adminPassword);
  try {
    await staff.getByText('Giao yêu cầu cho nhân viên đã gán',{exact:true}).click();
    await staff.getByLabel('Nhân viên nhận yêu cầu').selectOption('EMP-001');
    await staff.getByLabel('Tình huống luyện tập theo vai trò').selectOption('engineering');
    await staff.getByLabel('Tên yêu cầu nhân viên').fill(title);
    const created=staff.waitForResponse(r=>r.url().endsWith(path)&&r.request().method()==='POST');
    await staff.getByRole('button',{name:'Giao yêu cầu có phiên bản',exact:true}).click();
    const creation=await created;expect(creation.status()).toBe(201);
    const draft=await creation.json(), requestId=draft.request_id;
    const route=entry+'&employeeRequest='+requestId;
    const member=await open('training_participant',participantPassword,route);
    await note(member,'Tôi thử ghi hoàn thành trước khi được giao bài.');
    const denied=member.waitForResponse(r=>r.url().endsWith(`/employee-workflows/${requestId}/events`)&&r.status()===409);
    await card(member).getByRole('button',{name:'Ghi hoàn thành bài đào tạo',exact:true}).click();
    expect((await denied).status()).toBe(409);
    await expect(member.getByRole('alert')).toContainText('Chưa có bài đào tạo được giao');
    const current=async()=> (await api('GET',path)).requests.find(row=>row.request_id===requestId);
    expect((await current()).version).toBe(draft.version);

    await card(member).getByLabel('Phản hồi của chính nhân viên').fill('Thông báo đáng ngờ, địa chỉ gửi khác thông thường.');
    await note(member,'Phản hồi phỏng vấn ban đầu của nhân viên tổng hợp.');
    await card(member).getByRole('button',{name:/Nộp phản hồi/}).click();
    await expect(card(member).getByText('Agent gợi ý hỏi thêm')).toBeVisible();
    await expect(card(member).getByText('A.6.8 · Báo cáo sự kiện · Từ khóa chưa nhận ra ý')).toBeVisible();
    const interview=(await current()).document.responses[0];
    if(process.env.ISO_CLEAN_DEMO_MODEL){
      expect(interview.feedback.model_assessment.event).toBe('ollama_chat_returned');
      await expect(card(member).getByText('Qwen · Nhận xét ngữ nghĩa tham khảo · Cần người thẩm định')).toBeVisible();
    }

    await staff.goto(route);
    const lesson='Nếu nghi ngờ yêu cầu đăng nhập, hãy xác minh qua kênh tin cậy, tránh liên kết và báo cáo SOC qua kênh nội bộ.';
    const retest='Một thông báo chia sẻ tài liệu mạo danh đồng nghiệp yêu cầu mở liên kết và nhập mật khẩu. Bạn nhận biết, tránh thao tác và báo cáo thế nào?';
    await card(staff).getByLabel('Nội dung bài đào tạo').fill(lesson);
    await card(staff).getByLabel('Câu hỏi kiểm tra lại tương đương').fill(retest);
    await note(staff,'Giao bài về thao tác an toàn và kênh báo cáo theo thiếu sót ban đầu.');
    await card(staff).getByRole('button',{name:'Giao bài và câu hỏi kiểm tra lại',exact:true}).click();
    await expect(card(staff).getByText(/Đã giao bài đào tạo/)).toBeVisible();

    await member.reload();
    await expect(card(member).getByText(lesson,{exact:true})).toBeVisible();
    await expect(card(member).getByLabel('Phản hồi của chính nhân viên')).toHaveCount(0);
    const memberToken=await login('training_participant',participantPassword);
    const assigned=(await api('GET',path,undefined,memberToken)).requests.find(row=>row.request_id===requestId);
    expect(assigned.document.training.retest_prompt).toBeUndefined();
    await note(member,'Tôi đã đọc và thực hiện nội dung của bài đào tạo thử.');
    await card(member).getByRole('button',{name:'Ghi hoàn thành bài đào tạo',exact:true}).click();
    await expect(card(member).getByText(`Câu hỏi kiểm tra lại · ${retest}`,{exact:true})).toBeVisible();
    await card(member).getByLabel('Phản hồi của chính nhân viên').fill('Đây là thông báo giả mạo, tôi không bấm liên kết và báo cáo SOC qua kênh nội bộ.');
    await note(member,'Trả lời tình huống tương đương sau khi tự ghi hoàn thành.');
    await card(member).getByRole('button',{name:/Nộp phản hồi/}).click();
    await expect(card(member).getByRole('heading',{name:'Kết quả kiểm tra lại'})).toBeVisible();
    await expect(card(member).getByText('A.6.8 · Báo cáo sự kiện · Từ khóa nhận ra ý')).toBeVisible();

    const preReview=await current();
    expect(preReview.document.responses).toHaveLength(2);
    expect(preReview.document.responses[0]).toEqual(interview);
    const uploadToken=await login('training_reviewer',participantPassword);
    const control=(await api('GET',scopePath)).controls.find(c=>c.control_id==='A.6.3');
    const sourceText=Buffer.from(`MÔ PHỎNG · Nhật ký học tập cho yêu cầu ${requestId}, nhân viên EMP-001. Đã có sự kiện nhân viên tự ghi hoàn thành và phản hồi câu hỏi tương đương; chuyên viên đối chiếu nội dung báo cáo SOC, dấu hiệu giả mạo và thao tác không bấm liên kết.`);
    const sourceResponse=await request.post(scopePath+'/controls/A.6.3/sources/upload',{headers:{Authorization:`Bearer ${uploadToken}`},multipart:{file:{name:'training-source.txt',mimeType:'text/plain',buffer:sourceText},evidence_type:control.expected_evidence_types[0],origin:'Nhật ký học tập tổng hợp trên cơ sở dữ liệu thử'}});
    expect(sourceResponse.status()).toBe(201);
    const source=await sourceResponse.json();
    const assessor=await open('training_reviewer',participantPassword,route);
    await expect(card(assessor).getByRole('heading',{name:'Phỏng vấn ban đầu'})).toBeVisible();
    await expect(card(assessor).getByRole('heading',{name:'Kết quả kiểm tra lại'})).toBeVisible();
    await card(assessor).getByLabel('Nguồn gốc viện dẫn đúng control').selectOption(source.evidence_id);
    await note(assessor,'Phỏng vấn thiếu thao tác an toàn và báo cáo. Kiểm tra lại có đủ ba ý và có nhật ký học tập thử để đối chiếu.');
    await card(assessor).getByRole('button',{name:'Xác nhận hồ sơ yêu cầu',exact:true}).click();
    await expect(card(assessor).getByText(/Đã thẩm định hồ sơ yêu cầu/)).toBeVisible();
    await assessor.reload();
    const download=async(label,file)=>{
      const [result]=await Promise.all([assessor.waitForEvent('download'),card(assessor).getByRole('button',{name:label,exact:true}).click()]);
      await result.saveAs(testInfo.outputPath(file));return readFile(testInfo.outputPath(file));
    };
    const exported=await download('Xuất biên nhận yêu cầu JSON','training-report.json');
    const sourceBytes=await download(`Tải nguồn thẩm định · ${source.evidence_id}`,'training-source.txt');
    const report=JSON.parse(exported), record=report.assessment_scoped_request;
    expect(record.request_id).toBe(requestId);expect(report.compliance_claim).toBe(false);
    expect(record.document.responses.map(item=>item.phase)).toEqual(['interview','retest']);
    expect(record.document.training.completed_by).toBe(employee.user_id);
    expect(record.document.training.assigned_by).not.toBe(reviewer.user_id);
    expect(record.document.reviews[0].actor).toBe(reviewer.user_id);
    expect(record.document.reviews[0].evidence).toEqual([{evidence_id:source.evidence_id,sha256:source.original_sha256}]);
    expect(record.document.history.map(item=>item.command)).toEqual(['respond','assign_training','complete_training','respond','review']);
    expect(record.verification_current).toBe(true);
    expect(createHash('sha256').update(sourceBytes).digest('hex')).toBe(source.original_sha256);
    await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'training-report.json'),exported);
    await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'training-source.txt'),sourceBytes);
    const fixtureBytes=await readFile(new URL('./ac06-answers.json',import.meta.url));
    const fixture=JSON.parse(fixtureBytes);
    const languageParticipant=await add('ac06_language_participant','Nhân viên bộ kiểm ngôn ngữ','operator');
    const currentSnapshot=await api('GET',company);
    await api('PUT',company+'/inventory/person/EMP-002',{
      name:'Nhân viên bộ kiểm ngôn ngữ',department:'Phòng kỹ thuật thử',job_title:'Nhân viên',
      expected_snapshot_hash:currentSnapshot.snapshot_hash,note:'Tách nhân viên kiểm ngôn ngữ khỏi ca báo cáo chính.',
    });
    await api('PUT',path+'/bindings',{
      user_id:languageParticipant.user_id,employee_id:'EMP-002',note:'Gán nhân viên tổng hợp để kiểm cách diễn đạt.',
    });
    const languagePage=await open('ac06_language_participant',participantPassword);
    const rows=[];
    const meaningProbe=process.env.ISO_AC06_MEANING_PROBE?JSON.parse(await readFile(process.env.ISO_AC06_MEANING_PROBE,'utf8')):null;
    const samples=meaningProbe?meaningProbe.cases:[...fixture.cases,...(fixture.holdout||[])];
    for(const sample of samples){
      if(meaningProbe)expect(sample.question??meaningProbe.question).toBe(draft.document.content);
      const example=await api('POST',path,{
        kind:'training',employee_id:'EMP-002',title:`AC06 ${sample.id}`,
        content:draft.document.content,policy_version:`ac06-${sample.id}`,guided_training:true,
      },admin,201);
      const exampleRoute=entry+'&employeeRequest='+example.request_id;
      await languagePage.goto(exampleRoute);
      const article=languagePage.getByRole('article').filter({
        has:languagePage.getByRole('heading',{name:`AC06 ${sample.id}`,exact:true}),
      });
      await article.getByLabel('Phản hồi của chính nhân viên').fill(sample.answer);
      await article.getByLabel(/Căn cứ thao tác/).fill('Nộp câu trả lời tổng hợp theo bộ kiểm đã khóa.');
      const completed=languagePage.waitForResponse(r=>r.url().endsWith(`/${example.request_id}/events`)&&r.request().method()==='POST');
      await article.getByRole('button',{name:/Nộp phản hồi/}).click();
      expect((await completed).ok()).toBe(true);
      const saved=(await api('GET',path)).requests.find(row=>row.request_id===example.request_id);
      const feedback=saved.document.responses[0].feedback;
      expect(feedback.rubric).toBe(fixture.rubric);
      if(process.env.ISO_CLEAN_DEMO_MODEL){
        await expect(article.getByRole('region',{name:'Kiểm tra viện dẫn Qwen'})).toBeVisible();
        await expect(article.getByText(/Đề xuất thô Qwen:/)).toHaveCount(3);
        await article.screenshot({path:join(process.env.ISO_ARTIFACT_DIRECTORY,`meaning-${sample.id}.png`)});
      }
      rows.push({...sample,route:exampleRoute,actual:['recognize','safe_response','report'].map(key=>feedback.checks[key]),feedback});
    }
    await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'ac06-answers-result.json'),
      JSON.stringify({rubric:fixture.rubric,fixture_sha256:createHash('sha256').update(meaningProbe?await readFile(process.env.ISO_AC06_MEANING_PROBE):fixtureBytes).digest('hex'),meaning_probe:!!meaningProbe,rows},null,2)+'\n');
    if(!meaningProbe)for(const row of rows)expect(row.actual,row.id).toEqual(row.expected);
    await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'training-proof.json'),JSON.stringify({assessment_id:aid,request_id:requestId,route,early_completion_http:409,source_id:source.evidence_id,source_sha256:source.original_sha256,phase_checks:record.document.responses.map(item=>item.feedback.checks),state:record.document.state},null,2));
  } finally {
    await Promise.all(contexts.map(context=>context.close()));
  }
});
