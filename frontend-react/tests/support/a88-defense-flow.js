import {expect} from '@playwright/test';
import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';

// Explicitly synthetic roles on the runner's disposable database, never production identities.
export async function completeDefenseFlow({page,request,base,headers,record,assessment,job_id}){
  const action=record.document.actions[0], fid=record.record_id;
  const path=`${base}/findings/${fid}/actions/${action.action_id}`;
  const location=`/#view=scope56&control=A.8.8&assessment=${assessment}&finding=${fid}`;
  const directory=process.env.ISO_ISOLATED_DIRECTORY;
  const call=async(method,url,data,auth=headers)=>{
    const response=await request[method](url,{headers:auth,...(data?{data}:{})});
    expect(response.ok(),await response.text()).toBe(true);return response.json();
  };
  const board=await call('get',base);
  const operator=board.members.find(m=>m.username==='a88_operator'||m.name==='ABC Lab - operator');
  expect(operator).toBeTruthy();
  await page.goto(location);
  const card=p=>p.locator('article').filter({has:p.getByRole('heading',{name:action.title,exact:true})}).last();
  await card(page).getByLabel(/Ghi chú thao tác/).fill('Duyệt thử nghiệm cô lập: chỉ cập nhật ứng dụng mẫu trên đúng đích Linux.');
  await card(page).getByRole('combobox',{name:'Người thực hiện',exact:true}).selectOption(operator.user_id);
  await card(page).getByLabel('Hạn hoàn thành',{exact:true}).fill('2099-12-31');
  const approved=page.waitForResponse(r=>r.url().endsWith(path+'/events')&&r.request().method()==='POST');
  await card(page).getByRole('button',{name:'Duyệt và giao thực hiện',exact:true}).click();
  expect((await approved).status()).toBe(200);
  const updated=page.waitForResponse(r=>r.url().endsWith(path+'/software-lab')&&r.request().method()==='POST');
  await card(page).getByRole('button',{name:'Chạy cập nhật ứng dụng mẫu',exact:true}).click();
  const update=await updated;expect(update.status(),await update.text()).toBe(200);
  const measured=await update.json(),receipt=measured.document.actions[0].software_lab_receipt;
  expect(receipt.status).toBe('VERIFIED_MET');
  expect(receipt.before.version).toBe('1.0.0');expect(receipt.after.version).toBe('1.1.0');
  expect(receipt.platform_target).toBe('linux_lab');
  const publication=page.waitForResponse(r=>r.url().endsWith(path+'/software-lab/source')&&r.request().method()==='POST');
  await card(page).getByRole('button',{name:'Lưu biên nhận cập nhật vào nguồn A.8.8',exact:true}).click();
  const published=await publication;expect(published.status()).toBe(201);
  const source=(await published.json()).evidence_id;
  const runRole=async(username,password,operation)=>{
    const context=await page.context().browser().newContext({baseURL:process.env.UI_BASE_URL});
    try{
      const p=await context.newPage();await p.goto(location);
      await p.getByLabel('Tên đăng nhập',{exact:true}).fill(username);
      await p.getByLabel('Mật khẩu',{exact:true}).fill(password);
      await p.getByRole('button',{name:/đăng nhập hệ thống/i}).click();
      await operation(p,card(p));
    }finally{await context.close();}
  };
  await runRole('a88_operator',process.env.ISO_DEFENSE_OPERATOR_PASSWORD,async(p,c)=>{
    await c.getByLabel(/Ghi chú thao tác/).fill('Vai trò thử đã kiểm biên nhận trên cùng đích; gửi người xác minh độc lập về vai trò.');
    const start=p.waitForResponse(r=>r.url().endsWith(path+'/events')&&r.request().postDataJSON()?.command==='start');
    await c.getByRole('button',{name:'Bắt đầu / tiếp tục',exact:true}).click();
    expect((await start).status()).toBe(200);
    await expect(c).toContainText('Đang thực hiện');
    await expect(c.getByRole('button',{name:'Bắt đầu / tiếp tục',exact:true})).toBeEnabled();
    const tasks=c.getByRole('checkbox');
    for(let i=0;i<await tasks.count();i++){
      const save=p.waitForResponse(r=>r.url().endsWith(path+'/events')&&r.request().method()==='POST');
      await expect(tasks.nth(i)).toBeEnabled();
      await tasks.nth(i).click();expect((await save).status()).toBe(200);
      await expect(tasks.nth(i)).toBeChecked();
    }
    await c.getByRole('combobox',{name:/Bằng chứng sau thực hiện/}).selectOption(source);
    const attach=p.waitForResponse(r=>r.url().endsWith(path+'/events')&&r.request().postDataJSON()?.command==='attach');
    await c.getByRole('button',{name:'Gắn nguồn vào hành động',exact:true}).click();expect((await attach).status()).toBe(200);
    const submit=p.waitForResponse(r=>r.url().endsWith(path+'/events')&&r.request().postDataJSON()?.command==='submit');
    await c.getByRole('button',{name:'Gửi xác minh — chưa kết luận đạt',exact:true}).click();
    expect((await submit).status()).toBe(200);
  });
  await runRole('a88_verifier',process.env.ISO_DEFENSE_VERIFIER_PASSWORD,async(p,c)=>{
    await c.getByLabel(/Ghi chú thao tác/).fill('Xác minh thử: ứng dụng mẫu đã đo lại 1.1.0; vẫn thiếu lịch sử quét và hồ sơ vá OS trên VM.');
    const verify=p.waitForResponse(r=>r.url().endsWith(path+'/events')&&r.request().postDataJSON()?.command==='verify');
    await c.getByRole('button',{name:'Cải thiện một phần',exact:true}).click();expect((await verify).status()).toBe(200);
    await p.reload();await expect(c).toContainText('Cải thiện một phần');
    await p.screenshot({path:join(directory,'a88-defense-final.png'),fullPage:true});
  });
  const final=(await call('get',base)).records.find(r=>r.record_id===fid);
  expect(final.document.actions[0].state).toBe('REWORK');
  expect(final.document.actions[0].agent_after.decision).toBe('REQUEST_REVIEW');
  for(const format of ['json','pdf','xlsx']){
    const response=await request.get(base+(format==='json'?'/report':'/report.'+format),{headers});expect(response.ok(),await response.text()).toBe(true);
    await writeFile(join(directory,'a88-defense-final.'+format),await response.body());
  }
  await writeFile(join(directory,'a88-defense-proof.json'),JSON.stringify({
    job_id,assessment,finding_id:fid,action_id:action.action_id,location,
    synthetic_roles:true,expert_labels:false,receipt,record:final,
    scope:'Application version criterion only: not met before, met after; full A.8.8 lacks scan/VM evidence and remains REWORK.',
  },null,2));
  return 'REWORK';
}
