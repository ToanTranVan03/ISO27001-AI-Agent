import {test,expect} from '@playwright/test';
import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';
test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined});
test('authorized repository snapshots through Qwen and the application',async({page,request})=>{
 test.setTimeout(400000);expect(process.env.ISO_ISOLATED_TEST).toBe('1');
 const aid='7f7c009b-bdcd-5b33-934e-15251ad2c976',out=process.env.ISO_ARTIFACT_DIRECTORY,proof=[];
 await page.goto('/');await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);
 await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
 await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
 const token=await page.evaluate(()=>sessionStorage.getItem('iso_team_token')),headers={Authorization:'Bearer '+token};
 for(const cid of ['A.8.25','A.8.28','A.8.32']){
  await page.goto(`/#view=scope56&assessment=${aid}&control=${cid}`);
  await page.getByLabel('Xuất xứ / đơn vị cung cấp').fill('Nghiên cứu tự đánh giá repository của nhóm, không phải kiểm toán ISO');
  await page.getByLabel('Chọn bản gốc bằng chứng').setInputFiles({name:'research-scope.txt',mimeType:'text/plain',buffer:Buffer.from('Phạm vi nghiên cứu: repository ToanTranVan03/ISO27001-AI-Agent. Cần đọc công cụ GitHub đã cấp quyền để kiểm chứng commit và kết quả workflow. Chưa cung cấp chính sách hay quyết định áp dụng ISO, phê duyệt triển khai hoặc báo cáo SAST độc lập.')});
  await page.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();await expect(page.getByText('Đã lưu nguồn mới',{exact:true})).toBeVisible();
  const pending=page.waitForResponse(r=>r.request().method()==='POST'&&r.url().includes('/controls/'+cid+'/run'));
  await page.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();
  const job=await(await pending).json();
  await expect.poll(async()=> (await(await request.get('/api/jobs/'+job.job_id,{headers})).json()).status,{timeout:140000}).toBe('SUCCEEDED');
  const report=await(await request.get('/api/jobs/'+job.job_id+'/report',{headers})).json();
  await writeFile(join(out,'github-'+cid+'.json'),JSON.stringify(report,null,2));
  await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
  for(const [ext,name] of [['pdf','PDF'],['xlsx','Excel']]){
   const pending=page.waitForEvent('download');await page.getByRole('button',{name:'Tải báo cáo '+name,exact:true}).click();await(await pending).saveAs(join(out,'github-'+cid+'.'+ext));
  }
  await page.reload();await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
  await page.screenshot({path:join(out,'github-'+cid+'.png')});
  const events=report.audit_trail.filter(e=>e.startsWith('REACT OBSERVE ')).map(e=>JSON.parse(e.slice(14)));
  const reads=events.filter(e=>e.tool.startsWith('read_github_'));
  proof.push({control_id:cid,job_id:job.job_id,conclusion:report.conclusion,github_reads:reads.map(e=>({tool:e.tool,status:e.status,evidence_ids:e.evidence_ids})),source:'Qwen real; repository self-assessment, no expert labels'});
  await writeFile(join(out,'github-proof.json'),JSON.stringify(proof,null,2));
  expect(report.conclusion).toBe('Insufficient Evidence');
 }
 await writeFile(join(out,'github-proof.json'),JSON.stringify(proof,null,2));
});
