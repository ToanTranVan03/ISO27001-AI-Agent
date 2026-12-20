import {test,expect} from '@playwright/test';
import {mkdir,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {runABCBusinessFlow} from './support/abc-business-flow.js';

test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined});

test('ABC synthetic enterprise onboarding and evidence lifecycle',async({page,browser,request})=>{
 test.setTimeout(5300000);
 expect(process.env.ISO_ISOLATED_TEST).toBe('1');
 expect(process.env.ISO_ABC_ACCEPTANCE_TRIAL).toBe('1');
 const out=process.env.ISO_ARTIFACT_DIRECTORY;
 // Authentication is deliberately outside the recording; no password appears in video.
 await page.goto('/');
 await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);
 await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
 await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
 const session=await page.evaluate(()=>Object.fromEntries(Object.entries(sessionStorage)));
 const headers={Authorization:'Bearer '+session.iso_team_token};
 await mkdir(join(out,'abc-videos'),{recursive:true});
 const context=await browser.newContext({viewport:{width:1280,height:720},
  recordVideo:{dir:join(out,'abc-videos'),size:{width:1280,height:720}}});
 await context.addInitScript(values=>{for(const [key,value] of Object.entries(values))sessionStorage.setItem(key,value);},session);
 const ui=await context.newPage();
 try{
  await ui.goto('/');
  await ui.getByRole('button',{name:'Doanh nghiệp',exact:true}).click();
  await ui.getByText('Khách hàng tư vấn · doanh nghiệp và các đợt riêng',{exact:true}).click();
  const fields={'Tên khách hàng':'Công ty TNHH Công nghệ ABC · MÔ PHỎNG',
   'Lĩnh vực khách hàng':'Phát triển phần mềm và dịch vụ CNTT',
   'Người liên hệ khách hàng':'Điều phối viên ABC mô phỏng',
   'Địa điểm khách hàng':'Trụ sở SITE-A; chi nhánh SITE-B',
   'Tên đợt đầu tiên':'ABC · Nghiệm thu nghiệp vụ 150 nhân viên',
   'Phạm vi ISMS của đợt':'MÔ PHỎNG: 150 nhân viên, hai địa điểm; 56 control theo rubric nghiên cứu, không chứng nhận ISO.'};
  for(const [label,value] of Object.entries(fields))await ui.getByLabel(label,{exact:true}).fill(value);
  const classification=ui.getByLabel('Phân loại dữ liệu khách hàng',{exact:true});
  if(await classification.count()===0){
   await ui.screenshot({path:join(out,'abc-before-missing-classification.png')});
   await writeFile(join(out,'abc-onboarding-before.json'),JSON.stringify({
    issue:'UI cannot select the existing synthetic_development classification',
    severity:'P1',backend_supports_classification:true,reproduced:true}));
  }
  await expect(classification).toBeVisible();
  await classification.selectOption('synthetic_development');
  const pending=ui.waitForResponse(r=>r.url().endsWith('/api/clients')&&r.request().method()==='POST');
  await ui.getByRole('button',{name:'Lưu khách hàng',exact:true}).click();
  const response=await pending;
  expect(response.status(),await response.text()).toBe(201);
  const client=await response.json(),aid=client.campaign.assessment_id;
  const clients=await(await request.get('/api/clients',{headers})).json();
  expect(clients.clients.find(c=>c.client_id===client.client_id).profile.data_classification).toBe('synthetic_development');
  await ui.getByRole('combobox',{name:'Chọn đợt đánh giá',exact:true}).selectOption(aid);
  await ui.reload();
  await expect(ui.getByRole('combobox',{name:'Chọn đợt đánh giá',exact:true})).toHaveValue(aid);
  await ui.screenshot({path:join(out,'abc-onboarding-after.png')});
  await writeFile(join(out,'abc-onboarding.json'),JSON.stringify({client_id:client.client_id,
   assessment_id:aid,created_through_ui:true,synthetic:true,classification:'synthetic_development'}));
  await writeFile(join(out,'record-matrix-56.json'),JSON.stringify({assessment_id:aid,
   exercised_controls:0,results:[],scope:'Onboarding only; controls not yet evaluated'}));
  if(['full','remediation'].includes(process.env.ISO_ABC_ACCEPTANCE_PHASE))
   await runABCBusinessFlow({page:ui,request,client,headers,out});
 }finally{await context.close();}
});
