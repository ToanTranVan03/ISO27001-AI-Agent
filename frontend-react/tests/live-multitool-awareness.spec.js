import {test,expect} from '@playwright/test';
import {mkdir,readdir,writeFile,readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';

test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined});
test('new ABC awareness sources, multi-tool selection and supplementation',async({page,browser,request})=>{
 test.setTimeout(1200000);expect(process.env.ISO_ISOLATED_TEST).toBe('1');
 const out=process.env.ISO_ARTIFACT_DIRECTORY,results=[],events=[];
 const cases=[['complete','Compliant'],['attendance_only','Insufficient Evidence'],['unfinished','Partially Compliant'],['below_threshold','Partially Compliant'],['wrong_person','Insufficient Evidence'],['expired','Insufficient Evidence'],['conflict','Insufficient Evidence'],['missing_department','Insufficient Evidence'],['before_supplement','Insufficient Evidence'],['after_supplement','Compliant']];
 await writeFile(join(out,'awareness-v3-locked.json'),JSON.stringify({cases,synthetic:true,scope:'Design labels frozen before runs, not expert labels'}));
 await page.goto('/');await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
 const session=await page.evaluate(()=>Object.fromEntries(Object.entries(sessionStorage))),headers={Authorization:'Bearer '+session.iso_team_token};
 const get=async path=>{const response=await request.get(path,{headers});expect(response.ok(),await response.text()).toBe(true);return response.json();};
 const fixture=(aid,folder,name,seed)=>execFileSync(process.env.ISO_PYTHON_EXE,['-X','utf8','-m','scripts.awareness_trial_v3','--assessment',aid,'--output',folder,'--case',name,'--seed',String(seed)],{cwd:'..'});
 for(const [index,[name,expected]] of cases.entries()){
  if(process.env.ISO_AWARENESS_CASES&&!process.env.ISO_AWARENESS_CASES.split(',').includes(name))continue;
  const created=await request.post('/api/clients',{headers,data:{name:'ABC v3 · MÔ PHỎNG · '+index,sector:'Lab',contact:'Synthetic coordinator',data_classification:'synthetic_development',campaign:{name:'A63 awareness v3 '+index,isms_scope:'Synthetic training, original question paper and responses; not expert grading'}}});expect(created.status()).toBe(201);
  const client=await created.json(),aid=client.campaign.assessment_id,folder=join(out,'awareness-v3-'+name),seed=20261223+index;
  fixture(aid,folder,name,seed);
  let context,ui=page;
  const recorded=index<2;
  if(recorded){
   const videoDir=join(out,index===0?'video-multitool':'video-awareness');await mkdir(videoDir,{recursive:true});
   context=await browser.newContext({viewport:{width:1920,height:1080},recordVideo:{dir:videoDir,size:{width:1920,height:1080}}});
   await context.addInitScript(values=>{for(const [key,value] of Object.entries(values))sessionStorage.setItem(key,value);},session);ui=await context.newPage();
  }
  const mark=async label=>{events.push({case:name,label,at:new Date().toISOString()});await writeFile(join(out,'awareness-video-events.json'),JSON.stringify(events,null,2));};
  try{
   await ui.goto(`/?awareness-v3=${aid}#view=scope56&assessment=${aid}&control=A.6.3`);await mark('Mở hồ sơ A.6.3');
   const upload=async file=>{await ui.getByLabel('Xuất xứ / đơn vị cung cấp').fill('DỮ LIỆU MÔ PHỎNG · ABC v3 · hồ sơ gốc, không phải nhãn chuyên gia');await ui.getByLabel('Chọn bản gốc bằng chứng').setInputFiles(file);await ui.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();await expect(ui.getByText('Đã lưu nguồn mới',{exact:true})).toBeVisible();};
   for(const file of await readdir(folder))await upload(join(folder,file));
   await mark('Đã nộp nguồn');
   const run=async suffix=>{
    const started=Date.now(),pending=ui.waitForResponse(r=>r.request().method()==='POST'&&r.url().includes('/controls/A.6.3/run'));
    await ui.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();const response=await pending;expect(response.status()).toBe(202);const job=await response.json();
    await expect.poll(async()=>(await get('/api/jobs/'+job.job_id)).status,{timeout:240000}).toBe('SUCCEEDED');
    const report=await get('/api/jobs/'+job.job_id+'/report'),file=join(out,name+suffix+'-report.json');await writeFile(file,JSON.stringify(report,null,2));
    await ui.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
    await expect(ui.getByText('Đối chiếu từng nhân viên · 50',{exact:true})).toBeVisible();
    expect(report.control_record_report.criteria).toHaveLength(2);
    results.push({case:name+suffix,control_id:'A.6.3',assessment_id:aid,job_id:job.job_id,evaluation_id:report.evaluation_id,evidence_ids:report.evidence_ids,actual:report.conclusion,seconds:(Date.now()-started)/1000,route:`/#view=scope56&assessment=${aid}&control=A.6.3&job=${job.job_id}`});
    await writeFile(join(out,'record-matrix-56.json'),JSON.stringify({assessment_id:aid,exercised_controls:1,results,synthetic:true},null,2));
    return {report,file,job};
   };
   let current=await run('');expect(current.report.conclusion).toBe(expected);await mark('Đọc kết luận lần đầu');
   if(index===0){
    const observations=current.report.audit_trail.filter(e=>e.startsWith('REACT OBSERVE ')).map(e=>JSON.parse(e.slice(14)));
    expect(new Set(observations.filter(o=>o.status==='new_sources').map(o=>o.tool)).size).toBe(3);
    await ui.getByText(/^Luồng ReAct chuẩn hóa/).click();await ui.getByRole('region',{name:'Chế độ thực thi Agent'}).scrollIntoViewIfNeeded();
    await expect(ui.getByText(/Công cụ được cấp cho lần chọn này/).first()).toBeVisible();await mark('Đối chiếu ba công cụ và quan sát');
    await ui.waitForTimeout(12000);
    const summaries=ui.getByText('Cấu trúc và dữ kiện nguồn đã quan sát',{exact:true});if(await summaries.count())await summaries.first().click();
    await ui.screenshot({path:join(out,'multitool-three-readers.png')});await ui.waitForTimeout(10000);
   }
   if(name==='attendance_only'){
    const scope=await get(`/api/assessments/${aid}/enterprise/scope56`),control=scope.controls.find(c=>c.control_id==='A.6.3');
    const finding=await request.post(`/api/assessments/${aid}/remediation/findings`,{headers,data:{control_id:'A.6.3',criterion_index:1,expected_review_token:control.review_token,description:'MÔ PHỎNG: yêu cầu bổ sung bài làm và điểm nhận thức gốc cho 50 nhân viên.',location:'ABC / 2026-Q4',root_cause:'Có hồ sơ đào tạo nhưng thiếu bản gốc kết quả nhận thức; chưa kết luận hành vi người học.'}});expect(finding.ok(),await finding.text()).toBe(true);await writeFile(join(out,'awareness-supplement-request.json'),JSON.stringify(await finding.json(),null,2));await mark('Lưu yêu cầu bổ sung vào hồ sơ thử');
    await ui.waitForTimeout(7000);
    const supplement=join(out,'awareness-supplement-original');fixture(aid,supplement,'complete',seed);
    const registry=JSON.parse(await readFile(join(folder,'quiz-register.json'),'utf8'));
    const {createHash}=await import('node:crypto');expect(createHash('sha256').update(await readFile(join(supplement,'quiz-responses.csv'))).digest('hex')).toBe(registry.sources.responses);
    await ui.goto(`/#view=scope56&assessment=${aid}&control=A.6.3`);await upload(join(supplement,'quiz-responses.csv'));await mark('Nộp đúng bản gốc còn thiếu, giữ nguyên registry và lịch sử');
    current=await run('-supplemented');expect(current.report.conclusion).toBe('Compliant');await mark('Đánh giá lại với nguồn mới');await ui.waitForTimeout(9000);
   }
   for(const [ext,label] of [['pdf','PDF'],['xlsx','Excel'],['json','lượt JSON']]){
    const download=ui.waitForEvent('download');await ui.getByRole('button',{name:'Tải báo cáo '+label,exact:true}).click();await(await download).saveAs(current.file.replace('.json','-download.'+ext));
   }
   // Reuse the report exporter checker, which reads all fifty subjects in PDF/XLSX.
   const {copyFile}=await import('node:fs/promises');
   await copyFile(current.file.replace('.json','-download.pdf'),current.file.replace('.json','.pdf'));
   await copyFile(current.file.replace('.json','-download.xlsx'),current.file.replace('.json','.xlsx'));
   execFileSync(process.env.ISO_PYTHON_EXE,['-X','utf8','-m','scripts.check_training_exports',current.file],{cwd:'..'});
   if(recorded){
    await ui.getByText('Nguồn và vị trí dữ liệu',{exact:true}).first().click();
    const sourceButton=ui.getByRole('button',{name:/^Mở nguồn viện dẫn /}).first(),pending=ui.waitForEvent('download');
    await sourceButton.click();await(await pending).saveAs(join(out,name+'-cited-original.bin'));await mark('Mở bản gốc từ viện dẫn của nhân viên');
   }
   const downloaded=JSON.parse(await readFile(current.file.replace('.json','-download.json'),'utf8'));expect(downloaded.job_id).toBe(current.job.job_id);
   await ui.reload();await ui.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();await expect(ui.getByText('Đối chiếu từng nhân viên · 50',{exact:true})).toBeVisible();await mark('Reload và mở lại đúng kết quả');
   if(recorded){await ui.screenshot({path:join(out,name+'-reloaded.png')});await ui.waitForTimeout(10000);}
  }finally{if(context)await context.close();}
 }
 await writeFile(join(out,'awareness-v3-proof.json'),JSON.stringify({synthetic:true,distinct_cases:new Set(results.map(r=>r.case.replace('-supplemented',''))).size,results},null,2));
});
