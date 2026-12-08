import {expect,test} from '@playwright/test';
import {readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {button,sha256,login,upload} from './scope56-lab-helpers.js';

const control='A.8.19';
const directory=process.env.ISO_ISOLATED_DIRECTORY;
const enabled=process.env.ISO_ISOLATED_TEST==='1' && /^iso_acceptance_[a-f0-9]{12}$/.test(process.env.ISO_ISOLATED_DBNAME||'');
test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||(process.platform==='win32'?'msedge':'chromium'),actionTimeout:15000});
test.setTimeout(220000);

test('Edge reports the deterministic catalog check on the measured inventory',async({page})=>{
  test.skip(!enabled,'Disposable acceptance database required');
  const root=process.env.ISO_A819_SOA_BUNDLE;
  const [inventoryBytes,catalogBytes,reportBytes]=await Promise.all(['package-inventory.json','lab-catalog.json','report.json']
    .map(name=>readFile(join(root,name))));
  const inventory=JSON.parse(inventoryBytes);
  const {catalogs}=JSON.parse(catalogBytes);
  const original=JSON.parse(reportBytes);
  expect(inventory.asset_id).toBe(original.asset_id);
  const admin=await login(page,'release_admin',process.env.INITIAL_ADMIN_PASSWORD);
  const headers={Authorization:'Bearer '+admin.token};
  const receipts=[];
  for (const [id,scenario,expected,label] of [
    ['S03','expired-catalog','Insufficient Evidence','Chưa đủ bằng chứng'],
    ['S02','outside-list','Non-Compliant','Không đạt'],
  ]){
    const archived=original.cases.find(row=>row.case===scenario);
    expect(archived.inventory_sha256).toBe(sha256(inventoryBytes));
    expect(archived.catalog_sha256).toBe(sha256(catalogBytes));
    const {version:policyVersion,...policy}=catalogs.find(row=>row.version===archived.policy_version);
    expect(policyVersion).toBeTruthy();
    const created=await page.request.post('/api/clients',{headers,data:{
      name:'DỮ LIỆU THỬ · A.8.19 '+id,sector:'Lab nghiệm thu',contact:'Vai trò thử',
      campaign:{name:'A.8.19 '+id,isms_scope:'Một gói Debian trong bản kiểm kê Docker đã khóa.'},
    }});
    expect(created.status(),await created.text()).toBe(201);
    const aid=(await created.json()).campaign.assessment_id;
    const route='/#view=scope56&control='+control+'&assessment='+aid;
    const path='/api/assessments/'+aid+'/enterprise/scope56';
    await page.goto('/?catalog_case='+id+route.slice(1));
    await expect(page.getByRole('combobox',{name:'Chọn đợt đánh giá',exact:true})).toHaveValue(aid);
    const inventorySource=await upload(page,path,headers,control,'inventory.json',inventoryBytes,
      inventory.asset_id,inventory.finished_at);
    const catalogSource=await upload(page,path,headers,control,'catalog.json',
      Buffer.from(JSON.stringify({catalog:policy})),inventory.asset_id,inventory.finished_at);
    const claimed=page.waitForResponse(r=>r.request().method()==='POST' && r.url().endsWith('/controls/A.8.19/run?evidence_only=true'));
    await page.getByRole('button',{name:/Agent đánh giá hồ sơ đã thu/}).click();
    const response=await claimed;
    expect(response.status()).toBe(202);
    const {job_id}=await response.json();
    const section=page.getByRole('region',{name:'Lượt Agent vừa chạy'});
    const open=button(section,'Mở báo cáo lượt này');
    await expect(open).toBeVisible({timeout:95000});
    await open.click();
    const verdict=section.getByRole('region',{name:'Kiểm tra danh mục gói A.8.19'});
    await expect(verdict.getByRole('heading',{name:'Phiên bản được danh mục cho phép · '+label})).toBeVisible();
    await expect(verdict).toContainText(inventory.finished_at);
    await expect(verdict).toContainText(policy.expires_at);
    await expect(verdict).toContainText(catalogSource.id);
    const [download]=await Promise.all([page.waitForEvent('download'),button(section,'Tải báo cáo lượt JSON').click()]);
    const bytes=await readFile(await download.path());
    const exported=JSON.parse(bytes);
    expect(exported.job_id).toBe(job_id);
    expect(exported.assessment_id).toBe(aid);
    expect(exported.audit_trail.some(line=>line.startsWith('MODEL_INPUT_BYTES '))).toBe(true);
    const verified=exported.package_catalog_report;
    expect(verified).toMatchObject({conclusion:expected,finished_at:inventory.finished_at,
      evidence_ids:[inventorySource.id,catalogSource.id],catalogs:[{
        expires_at:policy.expires_at,evidence_id:catalogSource.id,eligible:id==='S02',
      }]});
    await writeFile(join(directory,'a819-'+id+'-ui.json'),bytes,{flag:'wx'});
    await verdict.screenshot({path:join(directory,'a819-'+id+'-ui.png')});
    const reportRoute=route+'&job='+job_id;
    await page.goto(reportRoute);
    await page.reload();
    await button(page.getByRole('region',{name:'Lượt Agent vừa chạy'}),'Mở báo cáo lượt này').click();
    await expect(page.getByRole('region',{name:'Kiểm tra danh mục gói A.8.19'})).toContainText(label);
    receipts.push({id,assessment_id:aid,job_id,route:reportRoute,report_sha256:sha256(bytes),verified});
  }
  await writeFile(join(directory,'a819-catalog-ui.json'),JSON.stringify({reports:receipts},null,2)+'\n',{flag:'wx'});
});
