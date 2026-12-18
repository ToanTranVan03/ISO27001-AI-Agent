import {test,expect} from '@playwright/test';
import {readdir,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined});

test('domain controls read raw source files through the real application',async({page,request})=>{
 test.setTimeout(1600000);expect(process.env.ISO_ISOLATED_TEST).toBe('1');
 const out=process.env.ISO_ARTIFACT_DIRECTORY,results=[];
 const physical=process.env.ISO_PHYSICAL_SOURCE_TRIAL==='1',technical=process.env.ISO_TECHNICAL_SOURCE_TRIAL==='1';
 const selected=(technical?process.env.ISO_TECHNICAL_CONTROLS:physical?process.env.ISO_PHYSICAL_CONTROLS:process.env.ISO_PEOPLE_CONTROLS)?.split(',');
 const controls=(technical?Array.from({length:34},(_,i)=>'A.8.'+(i+1)).filter(c=>c!=='A.8.13'):physical?Array.from({length:14},(_,i)=>'A.7.'+(i+1)).filter(c=>c!=='A.7.2'):['A.6.1','A.6.2','A.6.4','A.6.5','A.6.6','A.6.7','A.6.8']).filter(c=>!selected||selected.includes(c));
 const protocol=technical?'technical-source-join-v1':physical?'physical-inspection-source-join-v1':'people-source-join-v1',fixture=technical?'scripts.technical_source_fixtures':physical?'scripts.physical_source_fixtures':'scripts.people_source_fixtures',proofFile=technical?'technical-source-proof.json':physical?'physical-source-proof.json':'people-source-proof.json';
 const cases=[['complete','Compliant'],['bad','Partially Compliant'],['missing','Insufficient Evidence']];
 if(process.env.ISO_DEVELOPMENT_EXPORT_TRIAL==='1'){
  for(const name of (process.env.ISO_DEVELOPMENT_EXTRA_CASES||'').split(',').filter(Boolean))cases.push([name,'Insufficient Evidence']);
 }
 const expectedFor=(cid,name,base)=>process.env.ISO_HR_BUSINESS_TRIAL==='1'&&cid==='A.6.5'&&name==='bad'?'Insufficient Evidence':base;
 await writeFile(join(out,'domain-locked-expected.json'),JSON.stringify({controls,cases_by_control:Object.fromEntries(controls.map(cid=>[cid,cases.map(([name,base])=>[name,expectedFor(cid,name,base)])])),synthetic:true,scope:'Design expectations, not supplied to model'}));
 await page.goto('/');await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
 await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
 const token=await page.evaluate(()=>sessionStorage.getItem('iso_team_token')),headers={Authorization:'Bearer '+token};
 const get=async path=>{const r=await request.get(path,{headers});expect(r.ok(),await r.text()).toBe(true);return r.json();};
 for(const [ci,cid] of controls.entries())for(const [index,[name,baseExpected]] of cases.entries()){
  const expected=expectedFor(cid,name,baseExpected);
  const created=await request.post('/api/clients',{headers,data:{name:'DỮ LIỆU THỬ · '+cid+' '+index,sector:'Lab',contact:'Synthetic test role',data_classification:'synthetic_development',campaign:{name:'Domain sources '+ci+' '+index,isms_scope:'Synthetic source records; not production or real physical/VM execution'}}});expect(created.status()).toBe(201);
  const aid=(await created.json()).campaign.assessment_id,folder=join(out,cid+'-'+name);
  execFileSync(process.env.ISO_PYTHON_EXE,['-X','utf8','-m',process.env.ISO_DEVELOPMENT_EXPORT_TRIAL==='1'?'scripts.development_export_fixtures':process.env.ISO_HR_BUSINESS_TRIAL==='1'?'scripts.people_business_fixtures':process.env.ISO_NEW_DOMAIN_TRIAL==='1'?'scripts.new_domain_source_fixtures':fixture,'--control',cid,'--assessment',aid,'--output',folder,'--case',name,'--seed',String(870+ci)],{cwd:'..'});
  await page.goto(`/?people=${aid}#view=scope56&assessment=${aid}&control=${cid}`);
  for(const file of await readdir(folder)){
   await page.getByLabel('Xuất xứ / đơn vị cung cấp').fill(technical?'DỮ LIỆU THỬ · configuration export JSON/XLSX/DOCX, not an actual VM or technical probe':physical?'DỮ LIỆU THỬ · inspection XLSX/CSV/DOCX, not an on-site physical inspection':'DỮ LIỆU THỬ · raw HR CSV/DOCX, not real signatures or employee acts');
   await page.getByLabel('Chọn bản gốc bằng chứng').setInputFiles(join(folder,file));await page.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();
   await expect(page.getByText('Đã lưu nguồn mới',{exact:true})).toBeVisible();
  }
  const pending=page.waitForResponse(r=>r.request().method()==='POST'&&r.url().includes('/controls/'+cid+'/run'));
  await page.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();const job=await(await pending).json();
  await expect.poll(async()=> (await get('/api/jobs/'+job.job_id)).status,{timeout:180000}).toBe('SUCCEEDED');
  const report=await get('/api/jobs/'+job.job_id+'/report'),reportPath=join(out,cid+'-'+name+'-report.json');await writeFile(reportPath,JSON.stringify(report,null,2));
  await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();await expect(page.getByRole('button',{name:'Tải báo cáo lượt JSON',exact:true})).toBeVisible();
  if(report.control_record_report?.protocol===protocol){
   await expect(page.getByText('Đối chiếu từng đối tượng · 3',{exact:true})).toBeVisible();
   for(const [ext,label] of [['pdf','PDF'],['xlsx','Excel']]){const pending=page.waitForEvent('download');await page.getByRole('button',{name:'Tải báo cáo '+label,exact:true}).click();await(await pending).saveAs(reportPath.replace('.json','.'+ext));}
   execFileSync(process.env.ISO_PYTHON_EXE,['-X','utf8','-m','scripts.check_training_exports',reportPath],{cwd:'..'});
  }
  await page.reload();await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();await expect(page.getByRole('button',{name:'Tải báo cáo lượt JSON',exact:true})).toBeVisible();
  if(process.env.ISO_DEVELOPMENT_EXPORT_TRIAL==='1'){
   await page.screenshot({path:join(out,'development-'+cid+'-'+name+'.png')});
   const [download]=await Promise.all([page.waitForEvent('download'),page.getByRole('button',{name:'Tải báo cáo lượt JSON',exact:true}).click()]);
   const saved=JSON.parse(await (await import('node:fs/promises')).readFile(await download.path(),'utf8'));
   expect(saved.job_id).toBe(job.job_id);expect(saved.conclusion).toBe(report.conclusion);
  }
  const mapped=report.control_record_report?.protocol===protocol;
  results.push({control_id:cid,assessment_id:aid,job_id:job.job_id,evaluation_id:report.evaluation_id,evidence_ids:report.evidence_ids,
   case:name,expected,actual:report.conclusion,mapped,matched:mapped&&report.conclusion===expected,execution_mode:report.execution_mode,route:`/#view=scope56&assessment=${aid}&control=${cid}&job=${job.job_id}`});
  await writeFile(join(out,proofFile),JSON.stringify({synthetic:true,results},null,2));
 }
 await writeFile(join(out,'record-matrix-56.json'),JSON.stringify({assessment_id:results[0].assessment_id,exercised_controls:controls.length,results,synthetic:true},null,2));
 for(const row of results)expect(row.matched,`${row.control_id} ${row.case}: ${row.actual}`).toBe(true);
});
