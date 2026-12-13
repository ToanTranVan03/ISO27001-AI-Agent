import {test,expect} from '@playwright/test';
import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {createHash} from 'node:crypto';

test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined,actionTimeout:15000});

test('all documented protected API operations reject an invalid identity without modifying the campaign',async({request})=>{
 test.setTimeout(180000);expect(process.env.ISO_ISOLATED_TEST).toBe('1');
 expect(process.env.ISO_QA_PERMISSION_SWEEP).toBe('1');
 const auth=await request.post('/api/auth/login',{data:{username:process.env.INITIAL_ADMIN_USERNAME,password:process.env.INITIAL_ADMIN_PASSWORD}});
 expect(auth.ok()).toBe(true);const headers={Authorization:'Bearer '+(await auth.json()).access_token};
 const campaigns=await(await request.get('/api/assessments',{headers})).json(),aid=campaigns[0].assessment_id;
 const scopePath=`/api/assessments/${aid}/enterprise/scope56`,before=await(await request.get(scopePath,{headers})).json();
 const schema=await(await request.get('/openapi.json')).json(),results=[];
 const publics=new Set(['GET /api/health','POST /api/auth/login']);
 for(const [template,operations] of Object.entries(schema.paths)){
  for(const method of Object.keys(operations).filter(x=>['get','post','put','patch','delete'].includes(x))){
   const key=method.toUpperCase()+' '+template;if(publics.has(key))continue;
   const url=template.replace(/\{([^}]+)\}/g,(_,name)=>name==='assessment_id'?aid:name==='control_id'?'A.6.1':name==='format'?'json':'00000000-0000-4000-8000-000000000099');
   const r=await request.fetch(url,{method:method.toUpperCase(),headers:{Authorization:'Bearer INVALID_QA_IDENTITY'},...(['get','delete'].includes(method)?{}:{data:{}})});
   results.push({method:method.toUpperCase(),template,status:r.status(),expected:'401 or 403 before business execution'});
   await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'permission-sweep.json'),JSON.stringify({
    scope:'Invalid-identity requests only, not positive or role-complete endpoint acceptance',results,public_endpoints:[...publics]},null,2));
   expect([401,403],key).toContain(r.status());
  }
 }
 const after=await(await request.get(scopePath,{headers})).json();
 expect(after.controls).toEqual(before.controls);expect(after.acceptance).toEqual(before.acceptance);
 const health=await request.get('/api/health');expect(health.ok()).toBe(true);
 const publicPages=[];
 for(const url of ['/','/spacebase','/workspace','/enterprise','/legacy','/simulation','/favicon.svg']){
  const r=await request.get(url,{maxRedirects:0});
  expect(['/workspace','/enterprise','/legacy','/simulation'].includes(url)?307:200).toBe(r.status());
  if(r.status()===200)expect((await r.body()).length).toBeGreaterThan(20);
  publicPages.push({url,status:r.status()});
 }
 const invalidLogin=await request.post('/api/auth/login',{data:{}});expect(invalidLogin.status()).toBe(422);
 await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'permission-sweep.json'),JSON.stringify({
  scope:'Route entry/auth policy, not positive or role-complete business acceptance',
  results,public_endpoints:[...publics],public_pages:publicPages,health_status:health.status(),invalid_login_status:invalidLogin.status(),campaign_unchanged:true},null,2));
});

test('account profile and multi-file intake preserve identity, skip duplicates and continue after an invalid file',async({page,request})=>{
 test.setTimeout(120000);expect(process.env.ISO_ISOLATED_TEST).toBe('1');
 const errors=[];page.on('pageerror',error=>errors.push(String(error)));
 await page.goto('/');await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);
 await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG',exact:true}).click();
 await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
 const token=await page.evaluate(()=>sessionStorage.getItem('iso_team_token')),headers={Authorization:'Bearer '+token};
 const get=async path=>{const r=await request.get(path,{headers});expect(r.ok()).toBe(true);return r.json();};
 const before=await get('/api/auth/profile');
 await page.getByRole('button',{name:/^Thông tin tài khoản /}).click();
 await page.getByLabel('Họ và tên hiển thị',{exact:true}).fill('QA SYNTHETIC DISPLAY');
 await page.getByRole('button',{name:'Lưu thông tin',exact:true}).click();
 await expect(page.getByText('Đã lưu thông tin tài khoản.',{exact:true})).toBeVisible();
 const after=await get('/api/auth/profile');expect(after.display_name).toBe('QA SYNTHETIC DISPLAY');
 expect(after.username).toBe(before.username);expect(after.role).toBe(before.role);
 await page.keyboard.press('Escape');await page.getByRole('button',{name:'Thông tin tài khoản QA SYNTHETIC DISPLAY',exact:true}).click();
 await expect(page.getByLabel('Họ và tên hiển thị',{exact:true})).toHaveValue('QA SYNTHETIC DISPLAY');
 await page.getByRole('button',{name:'Đóng thông tin tài khoản',exact:true}).click();
 const aid=await page.evaluate(()=>sessionStorage.getItem('iso_team_assessment')),base=`/api/assessments/${aid}/enterprise/scope56`;
 const control=scope=>scope.controls.find(c=>c.control_id==='A.6.1');
 const initial=control(await get(base));
 await page.goto(`/#view=scope56&assessment=${aid}&control=A.6.1`);
 await page.getByText('Nộp nhiều file vào control này',{exact:true}).click();
 await page.getByLabel('Xuất xứ chung của lô',{exact:true}).fill('MÔ PHỎNG · bulk acceptance');
 const raw=Buffer.from('MÔ PHỎNG. Hồ sơ thẩm tra nhân sự chỉ dùng kiểm đường tiếp nhận nhiều file. Chưa có người thẩm định xác nhận nội dung nghiệp vụ.');
 const raw2=Buffer.from('MÔ PHỎNG. Hồ sơ thứ hai dùng kiểm hệ thống tiếp tục nộp nguồn sau tệp lỗi. Không phải hồ sơ nhân viên thật hoặc xác nhận tuân thủ.');
 await page.getByLabel('Chọn nhiều file nguồn',{exact:true}).setInputFiles([
  {name:'fixture-one.txt',mimeType:'text/plain',buffer:raw},
  {name:'fixture-invalid.bin',mimeType:'application/octet-stream',buffer:Buffer.from('invalid fixture')},
  {name:'fixture-duplicate.txt',mimeType:'text/plain',buffer:raw},
  {name:'fixture-two.txt',mimeType:'text/plain',buffer:raw2}]);
 const secondHash=createHash('sha256').update(raw2).digest('hex');
 const submit=async()=>{const last=page.waitForResponse(async r=>r.url().endsWith('/controls/A.6.1/sources/upload')&&r.request().method()==='POST'&&r.status()===201&&(await r.json()).original_sha256===secondHash);
  await page.getByRole('button',{name:'Nộp 4 file tuần tự',exact:true}).click();expect((await last).status()).toBe(201);
  await expect(page.getByText('Đã xử lý 4/4. Chưa xử lý không đồng nghĩa đã đánh giá.',{exact:true})).toBeVisible();
  await expect(page.getByRole('button',{name:'Nộp 4 file tuần tự',exact:true})).toBeEnabled();};
 await submit();
 await expect(page.getByRole('listitem').filter({hasText:'fixture-invalid.bin'})).toContainText('Lỗi — chưa xác nhận lưu');
 await expect(page.getByRole('listitem').filter({hasText:'fixture-duplicate.txt'})).toContainText('Trùng nội dung trong lô');
 const current=control(await get(base));expect(current.evidence.length).toBe(initial.evidence.length+2);
 const source=current.evidence.find(e=>e.source.endsWith('/fixture-one.txt'));
 const download=await request.get(base+'/controls/A.6.1/sources/'+source.evidence_id+'/original',{headers});
 expect(createHash('sha256').update(await download.body()).digest('hex')).toBe(createHash('sha256').update(raw).digest('hex'));
 await submit();expect(control(await get(base)).evidence.length).toBe(current.evidence.length);
 expect(control(await get(base)).latest_evaluation_id).toBe(initial.latest_evaluation_id);
 await page.screenshot({path:join(process.env.ISO_ARTIFACT_DIRECTORY,'bulk-intake.png')});
 const loggedOut=page.waitForResponse(r=>r.url().endsWith('/api/auth/logout')&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Đăng xuất',exact:true}).click();
 expect((await loggedOut).status()).toBe(200);
 await expect(page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG',exact:true})).toBeVisible();
 expect((await request.get('/api/auth/me',{headers})).status()).toBe(401);expect(errors).toEqual([]);
 await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'profile-bulk.json'),JSON.stringify({
  test_data:true,profile_persisted:true,role_unchanged:true,uploaded:2,duplicate_rows_skipped:1,invalid_files:1,
  repeated_batch_added:0,original_hash_matches:true,automatic_assessment:false,logout_token_rejected:true,errors},null,2));
});
