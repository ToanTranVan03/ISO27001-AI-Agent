import {expect,test} from '@playwright/test';
import {readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {button,sha256,login,openReview,upload,readBoard,saveReview,openOriginal} from './scope56-lab-helpers.js';

const id='A.8.19';
const directory=process.env.ISO_ISOLATED_DIRECTORY;
const enabled=process.env.ISO_ISOLATED_TEST==='1' && /^iso_acceptance_[a-f0-9]{12}$/.test(process.env.ISO_ISOLATED_DBNAME||'');
test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||(process.platform==='win32'?'msedge':'chromium')});
test.setTimeout(120000);

test('A.8.19 SoA opens the cited inventory, catalog and scoped account checks',async({page,browser})=>{
  test.skip(!enabled,'Disposable acceptance database required');
  const names=['report.json','lab-catalog.json','package-inventory.json','write-probes.json'];
  const files=await Promise.all(names.map(name=>readFile(join(process.env.ISO_A819_SOA_BUNDLE,name))));
  const [report,policy,inventory,probes]=files.map(file=>JSON.parse(file));
  const asset=inventory.asset_id;
  const measured=inventory.finished_at;
  const [name,packageState,version]=inventory.raw.split('\t');
  expect([name,packageState]).toEqual([inventory.package,'installed']);
  expect(version).toBeTruthy();
  expect(report).toMatchObject({control_id:id,engine:'rules',asset_id:asset,passed:true,snapshot_after:report.snapshot_before});
  const expectations=[
    ['approved',true,true,true,'Compliant'],
    ['outside-list',true,false,true,'Partially Compliant'],
    ['expired-catalog',false,null,true,'Insufficient Evidence'],
    ['out-of-scope-write',true,true,false,'Partially Compliant'],
  ];
  expect(report.cases).toHaveLength(expectations.length);
  const cases=[];
  for (const [key,active,approved,restricted,status] of expectations) {
    const record=report.cases.find(row=>row.case===key);
    expect(record).toMatchObject({asset_id:asset,catalog_sha256:sha256(files[1]),
      inventory_sha256:sha256(files[2]),rights_sha256:sha256(files[3]),passed:true,
      result:{status,execution_source:'a8-lab-rules',evidence_ids:[record.evidence_id]},
      criteria:{installed_software_approved:{fact:approved},installation_restricted:{fact:restricted}}});
    const catalog=policy.catalogs.find(row=>row.version===record.policy_version);
    expect(catalog).toMatchObject({asset_id:asset,package:name,origin:'synthetic-lab-policy'});
    const observed=Date.parse(measured);
    expect(Date.parse(policy.locked_at)).toBeLessThanOrEqual(observed);
    expect(Date.parse(catalog.effective_at)<=observed && observed<Date.parse(catalog.expires_at)).toBe(active);
    if (active) expect(version===catalog.approved_version).toBe(approved);
    const access=probes[key];
    expect(access).toMatchObject({asset_id:asset,directory:record.directory,
      accounts:[
        {account:'labadmin',role:'authorized_installer',test_w_rc:0,stderr:''},
        {account:'labworker',role:'regular_user',test_w_rc:restricted?1:0,stderr:''},
      ]});
    expect(new Set(access.accounts.map(account=>account.uid)).size).toBe(2);
    cases.push({case:key,evidence_id:record.evidence_id,policy_version:record.policy_version,
      catalog_active_at_measurement:active,package_approved:approved,
      directory_restricted:restricted,rule_conclusion:status});
  }

  const admin=await login(page,'release_admin',process.env.INITIAL_ADMIN_PASSWORD);
  const route='/#view=scope56&control='+id+'&assessment='+admin.aid;
  const assessment='/api/assessments/'+admin.aid;
  const path=assessment+'/enterprise/scope56';
  const headers={Authorization:'Bearer '+admin.token};
  const created=await page.request.post('/api/team/users',{headers,data:{
    username:'release_a819_reviewer',display_name:'DỮ LIỆU THỬ · Thẩm định A.8.19',password:process.env.ISO_ASSESSOR_PASSWORD,
  }});
  expect(created.status()).toBe(201);
  const reviewer=await created.json();
  expect((await page.request.put(assessment+'/remediation/roles',{headers,data:{user_id:reviewer.user_id,role:'verifier'}})).ok()).toBe(true);

  await page.goto(route);
  const sources=[];
  const probeObserved=Object.values(probes).flatMap(row=>row.accounts.map(account=>account.observed_at)).sort().at(-1);
  const observationTimes=[probeObserved,policy.locked_at,measured,probeObserved];
  for (const [i,filename] of names.entries()) {
    sources.push({name:filename,...await upload(page,path,headers,id,filename,files[i],asset,observationTimes[i])});
  }
  expect(new Set(sources.map(source=>source.id)).size).toBe(4);

  const citedByCriterion=[[sources[0].id,sources[3].id],[sources[0].id,sources[1].id,sources[2].id]];
  const verifier=await browser.newPage({baseURL:process.env.UI_BASE_URL});
  try {
    await login(verifier,reviewer.username,process.env.ISO_ASSESSOR_PASSWORD);
    await verifier.goto(route);
    await saveReview(verifier,citedByCriterion,[
      'Lab cấp vai trò được phép cho labadmin và đo trực tiếp quyền ghi của hai tài khoản. Ca đối chứng cho thấy labworker có thể ghi ngoài phạm vi khi quyền thư mục mở. Cần cấu hình quyền cài đặt trên tài sản vận hành.',
      name+' '+version+' xuất hiện trong cả bốn ca trên cùng tài sản. Danh mục có hiệu lực cho phép hoặc loại phiên bản, còn danh mục hết hạn để tiêu chí ở Chưa đủ bằng chứng. Cần danh mục và nhật ký hoặc phiếu cài trên tài sản vận hành.',
    ]);
  } finally {
    await verifier.close();
  }
  await page.reload();
  await page.getByText('03 · Tính áp dụng & kế hoạch xử lý',{exact:true}).click();
  await page.getByLabel('Tính áp dụng',{exact:true}).selectOption('true');
  await page.getByLabel('Lý do áp dụng',{exact:true}).fill('DỮ LIỆU THỬ · Tài sản Debian trong phạm vi cần kiểm soát phần mềm được cài.');
  await page.getByLabel('Kế hoạch xử lý',{exact:true}).fill('DỮ LIỆU THỬ · Thu danh mục, cấu hình quyền và log giao dịch hoặc phiếu thay đổi từ tài sản vận hành.');
  await page.getByLabel('Người chịu trách nhiệm xử lý',{exact:true}).fill('IT quản trị phần mềm · vai trò thử');
  await page.getByLabel('Hạn xử lý',{exact:true}).fill('2026-12-31');
  await page.getByLabel('Cách kiểm tra lại',{exact:true}).fill('Đối chiếu phiên bản, tài sản, hiệu lực danh mục và căn cứ cấp quyền.');
  await button(page,'Admin lưu quyết định / kế hoạch nháp').click();
  await expect(page.getByText('Đã ghi quyết định tính áp dụng; SoA toàn bộ vẫn là dự thảo chờ thẩm định.',{exact:true})).toBeVisible();

  const exportButton=button(page,'Xuất SoA JSON');
  if (!await exportButton.isVisible())
    await page.getByText('Quản lý nguồn, tiêu chí và hồ sơ bàn giao',{exact:true}).click();
  const pending=page.waitForEvent('download');
  await exportButton.click();
  const output=join(directory,'a819-soa-final.json');
  await (await pending).saveAs(output);
  const exported=await readFile(output);
  const soa=JSON.parse(exported);
  const row=soa.entries.find(entry=>entry.control_id===id);
  const current=(await readBoard(page,path,headers)).controls.find(control=>control.control_id===id);
  expect(soa.approval).toBe('DRAFT_NOT_APPROVED');
  expect(soa.entries).toHaveLength(56);
  expect(soa.pending_controls).toHaveLength(55);
  expect(row).toMatchObject({applicable:true,human_review_current:true,implementation_status:'Insufficient Evidence'});
  expect(row.human_review).toEqual(current.human_review);
  expect(row.human_review.reviewed_by).toBe(reviewer.user_id);
  expect(row.applicability_recorded_by).toBe(current.applicability.recorded_by);
  expect(row.applicability_recorded_by).not.toBe(reviewer.user_id);
  for (const [index,citations] of citedByCriterion.entries())
    expect(row.human_review.criteria_reviews[index].evidence_ids.toSorted()).toEqual(citations.toSorted());
  await expect(button(page,'Admin phê duyệt SoA toàn phạm vi')).toBeDisabled();

  await page.getByLabel('Lọc điều kiện trình duyệt SoA').selectOption('ready');
  await page.getByLabel('Tìm điều kiện SoA theo control hoặc người nhận').fill(id);
  const soaRow=page.getByRole('table').filter({has:page.getByRole('columnheader',{name:'Điều kiện cần bổ sung',exact:true})})
    .getByRole('row').filter({hasText:id});
  await soaRow.screenshot({path:join(directory,'a819-soa-row.png')});
  await button(soaRow,'Bổ sung').click();
  await openReview(page);
  const saved=page.getByRole('region',{name:'Thẩm định đã lưu',exact:true});
  for (const source of sources) await expect(saved).toContainText(source.id);
  const reason=page.getByLabel('Lý do áp dụng',{exact:true});
  if (!await reason.isVisible()) await page.getByText('03 · Tính áp dụng & kế hoạch xử lý',{exact:true}).click();
  await expect(reason).toHaveValue(row.applicability_reason);
  for (const source of sources) await openOriginal(page,source.name,source.sha256);

  await writeFile(join(directory,'a819-soa-proof.json'),JSON.stringify({
    assessment_id:admin.aid,route,scope:'SYNTHETIC_ISOLATED_TEST_ONLY',sources,
    package:{name,version,asset_id:asset,measured_at:measured},cases,row,
    export_sha256:sha256(exported),soa_row_opens_records:true,
  },null,2)+'\n',{flag:'wx'});
});
