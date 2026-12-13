import {test,expect} from '@playwright/test';
import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';

test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined,actionTimeout:15000});

test('disconnected provider: visible degraded evidence, no compliant result, history survives reload',async({page,request})=>{
 test.setTimeout(120000);
 expect(process.env.ISO_ISOLATED_TEST).toBe('1');
 expect(process.env.ISO_QA_PROVIDER_FAILURE).toBe('connection');
 const errors=[];page.on('pageerror',error=>errors.push(String(error)));
 await page.goto('/');await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);
 await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG',exact:true}).click();
 await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
 const aid=await page.evaluate(()=>sessionStorage.getItem('iso_team_assessment'));
 const token=await page.evaluate(()=>sessionStorage.getItem('iso_team_token')),headers={Authorization:'Bearer '+token};
 await page.goto(`/#view=scope56&assessment=${aid}&control=A.6.1`);
 await page.getByLabel('Xuất xứ / đơn vị cung cấp',{exact:true}).fill('MÔ PHỎNG · provider disconnect acceptance');
 await page.getByLabel('Chọn bản gốc bằng chứng',{exact:true}).setInputFiles({name:'provider-fixture.txt',mimeType:'text/plain',buffer:Buffer.from('MÔ PHỎNG. Hồ sơ thử lỗi kết nối mô hình, không có xác nhận thẩm tra nhân sự.')});
 let pending=page.waitForResponse(r=>r.url().endsWith('/controls/A.6.1/sources/upload')&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();expect((await pending).status()).toBe(201);
 pending=page.waitForResponse(r=>r.url().includes('/controls/A.6.1/run?')&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();
 const started=await pending;expect(started.status()).toBe(202);const job=await started.json();let state;
 await expect.poll(async()=>{const r=await request.get('/api/jobs/'+job.job_id,{headers});state=await r.json();return state.status;},{timeout:90000}).toBe('SUCCEEDED');
 const r=await request.get('/api/jobs/'+job.job_id+'/report',{headers});expect(r.ok()).toBe(true);const report=await r.json();
 expect(report.conclusion).toBe('Insufficient Evidence');
 const decisions=report.audit_trail.filter(x=>x.startsWith('REACT DECISION ')).map(x=>JSON.parse(x.slice('REACT DECISION '.length)));
 expect(decisions).toHaveLength(2);expect(decisions.every(x=>x.outcome==='provider_error'&&x.error_kind==='connection')).toBe(true);
 await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
 await expect(page.getByRole('region',{name:'Chế độ thực thi Agent',exact:true})).toContainText(/lỗi|gián đoạn|degraded/i);
 await page.reload();await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
 await expect(page.getByRole('region',{name:'Chế độ thực thi Agent',exact:true})).toContainText(/lỗi|gián đoạn|degraded/i);
 expect(errors).toEqual([]);
 await page.screenshot({path:join(process.env.ISO_ARTIFACT_DIRECTORY,'provider-disconnect.png')});
 await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'provider-disconnect.json'),JSON.stringify({
  protocol:'qa-provider-disconnect-v1',test_data:true,provider_responded:false,job_id:job.job_id,assessment_id:aid,
  report,errors,scope:'Real API/graph on a disposable DB; deliberate closed loopback provider, no real model response'},null,2));
});
