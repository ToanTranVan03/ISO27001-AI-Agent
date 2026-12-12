import {test,expect} from '@playwright/test';
import {writeFile,readdir} from 'node:fs/promises';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
import {repairTraining} from './training-source-repair.js';
test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined});
test('raw ABC training files through React and real graph',async({page,request})=>{
 test.setTimeout(800000);expect(process.env.ISO_ISOLATED_TEST).toBe('1');
 await page.goto('/');await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
 await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
 const token=await page.evaluate(()=>sessionStorage.getItem('iso_team_token')),headers={Authorization:'Bearer '+token};
 const get=async p=>{const r=await request.get(p,{headers});expect(r.ok(),await r.text()).toBe(true);return r.json();};
 const results=[],out=process.env.ISO_ARTIFACT_DIRECTORY;
 const cases=[['complete','Compliant'],['missing','Insufficient Evidence'],['overclaim','Insufficient Evidence'],['duplicate','Insufficient Evidence'],['expired','Insufficient Evidence'],['wrong_period','Insufficient Evidence'],['failed','Partially Compliant']];
 await writeFile(join(out,'training-expected-before-model.json'),JSON.stringify({cases,scope:'Synthetic design labels, never supplied to Qwen'}));
 for(const [index,[name,expected]] of cases.entries()){
  const c=await request.post('/api/clients',{headers,data:{name:'DỮ LIỆU THỬ ABC TS'+index,sector:'Lab',contact:'Synthetic test role',data_classification:'synthetic_development',campaign:{name:'ABC TS'+index,isms_scope:'Synthetic isolated training evaluation only'}}});expect(c.status(),await c.text()).toBe(201);
  const client=await c.json(),aid=client.campaign.assessment_id,base=`/api/assessments/${aid}`,scope=base+'/enterprise/scope56';
  const folder=join(out,'source-'+name);
  execFileSync(process.env.ISO_PYTHON_EXE,['-X','utf8','-m','scripts.training_source_fixtures','--case',name,'--assessment',aid,'--output',folder,'--seed',String(100+index)],{cwd:'..'});
  await page.goto(`/?training=${aid}#view=scope56&assessment=${aid}&control=A.6.3`);
  await expect(page.getByLabel('Xuất xứ / đơn vị cung cấp')).toBeVisible({timeout:15000});
  for(const file of (await readdir(folder)).filter(x=>x!=='locked-input.json')){
   await page.getByLabel('Xuất xứ / đơn vị cung cấp').fill('DỮ LIỆU THỬ · ABC training raw-source acceptance');
   await page.getByLabel('Chọn bản gốc bằng chứng').setInputFiles(join(folder,file));
   await page.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();
   await expect(page.getByText('Đã lưu nguồn mới',{exact:true})).toBeVisible();
  }
  const ids=(await get(scope)).controls.find(x=>x.control_id==='A.6.3').evidence.map(x=>x.evidence_id);
  const response=page.waitForResponse(r=>r.request().method()==='POST'&&r.url().includes('/controls/A.6.3/run'));
  await page.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();
  const job=await(await response).json();await expect.poll(async()=> (await get('/api/jobs/'+job.job_id)).status,{timeout:180000}).toBe('SUCCEEDED');
  const report=await get('/api/jobs/'+job.job_id+'/report');const reportPath=join(out,'training-'+name+'-report.json');await writeFile(reportPath,JSON.stringify(report,null,2));
  await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
  if(report.control_record_report?.subjects){
   await expect(page.getByText('Đối chiếu từng nhân viên · 50',{exact:true})).toBeVisible();
   for(const [ext,label] of [['pdf','PDF'],['xlsx','Excel']]){
    const pending=page.waitForEvent('download');await page.getByRole('button',{name:'Tải báo cáo '+label,exact:true}).click();
    await(await pending).saveAs(reportPath.replace('.json','.'+ext));
   }
   execFileSync(process.env.ISO_PYTHON_EXE,['-X','utf8','-m','scripts.check_training_exports',reportPath],{cwd:'..'});
   if(name==='missing'){
    await page.getByLabel('Lọc kết quả từng nhân viên').selectOption('Insufficient Evidence');
    await expect(page.locator('strong').filter({hasText:/ABC\d+/})).toHaveCount(3);
   }
   await page.reload();await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
   await expect(page.getByText('Đối chiếu từng nhân viên · 50',{exact:true})).toBeVisible();
  }
  const mapped=report.control_record_report?.protocol==='training-source-join-v1'&&report.control_record_report.total_subjects===50;
  const repair=name==='missing'?await repairTraining({page,request,headers,aid,clientId:client.client_id,before:report,out}):undefined;
  results.push({control_id:'A.6.3',assessment_id:aid,job_id:job.job_id,evaluation_id:report.evaluation_id,evidence_id:report.evidence_ids[0]||ids[0],expected,
   actual:report.conclusion,mapped,matched:mapped&&expected===report.conclusion,repair,subjects:report.control_record_report?.total_subjects||0,route:`/#view=scope56&assessment=${aid}&control=A.6.3&job=${job.job_id}`});
 }
 await writeFile(join(out,'training-source-proof.json'),JSON.stringify({synthetic:true,results},null,2));
 await writeFile(join(out,'record-matrix-56.json'),JSON.stringify({assessment_id:results[0].assessment_id,exercised_controls:1,results},null,2));
});
