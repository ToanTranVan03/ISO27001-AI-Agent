import {expect,test} from '@playwright/test';
import {readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {button,sha256,login,openReview,upload,readBoard,saveReview,openOriginal} from './scope56-lab-helpers.js';

const id='A.8.15';
const directory=process.env.ISO_ISOLATED_DIRECTORY;
const enabled=process.env.ISO_ISOLATED_TEST==='1' && /^iso_acceptance_[a-f0-9]{12}$/.test(process.env.ISO_ISOLATED_DBNAME||'');
test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||(process.platform==='win32'?'msedge':'chromium')});
test.setTimeout(120000);

test('A.8.15 SoA traces the separate reviewer and decision to the Docker receiver',async({page,browser})=>{
  test.skip(!enabled,'Disposable acceptance database required');
  const raw=await readFile(process.env.ISO_A815_SOA_REPORT);
  const report=JSON.parse(raw);
  expect(report.scope).toBe('isolated-synthetic-application-log-delivery');
  expect(report.passed).toBe(true);
  const positive=report.cases.find(c=>c.profile==='conforming');
  const negative=report.cases.find(c=>c.profile==='incomplete');
  const application=c=>c.evidence.artifacts.find(a=>a.artifact==='application.log');
  const receipt=JSON.parse(positive.receiver_artifact.content);
  expect(receipt.event.event_id).toBe(positive.event_id);
  expect(receipt.event.source_asset_id).toBe(positive.evidence.asset_id);
  expect(receipt.receiver_asset_id).toBe(report.topology.receiver_asset);
  expect(positive.delivery_result.status).toBe('Compliant');
  expect(receipt.payload_sha256).toBe(sha256(Buffer.from(application(positive).content)));
  expect(negative.receiver_artifact).toBe(null);
  expect(negative.delivery_evidence.lookup).toMatchObject({event_id:negative.event_id,found:false,attempts:3});
  expect(negative.delivery_evidence.forwarding).toEqual(positive.delivery_evidence.forwarding);
  expect(negative.delivery_result.status).toBe('Insufficient Evidence');

  const admin=await login(page,'release_admin',process.env.INITIAL_ADMIN_PASSWORD);
  const route='/#view=scope56&control='+id+'&assessment='+admin.aid;
  const assessment='/api/assessments/'+admin.aid;
  const path=assessment+'/enterprise/scope56';
  const headers={Authorization:'Bearer '+admin.token};
  const add=await page.request.post('/api/team/users',{headers,data:{
    username:'release_a815_reviewer',display_name:'DỮ LIỆU THỬ · Xác minh A.8.15',password:process.env.ISO_ASSESSOR_PASSWORD,
  }});
  expect(add.status()).toBe(201);
  const reviewer=await add.json();
  expect((await page.request.put(assessment+'/remediation/roles',{headers,data:{user_id:reviewer.user_id,role:'verifier'}})).ok()).toBe(true);

  const evidence=[
    ['application-positive.log',application(positive).content,positive.evidence.asset_id,positive.evidence.observed_at],
    ['receiver-receipt.json',positive.receiver_artifact.content,report.topology.receiver_asset,receipt.received_at],
    ['application-control.log',application(negative).content,negative.evidence.asset_id,negative.evidence.observed_at],
    ['receiver-search-control.json',JSON.stringify(negative.delivery_evidence,null,2)+'\n',
      report.topology.receiver_asset,negative.delivery_evidence.lookup.finished_at],
  ];
  const sources=[];
  await page.goto(route);
  for (const [name,content,asset,observed] of evidence) {
    const bytes=Buffer.from(content,'utf8');
    sources.push({name,...await upload(page,path,headers,id,name,bytes,asset,observed)});
    await writeFile(join(directory,name),bytes,{flag:'wx'});
  }
  expect(new Set(sources.map(s=>s.id)).size).toBe(4);

  const verifier=await browser.newPage({baseURL:process.env.UI_BASE_URL});
  try {
    await login(verifier,reviewer.username,process.env.ISO_ASSESSOR_PASSWORD);
    await verifier.goto(route);
    await saveReview(verifier,[[sources[0].id,sources[2].id],sources.map(s=>s.id)],[
      'Ứng dụng mẫu tạo hai log có mã sự kiện; còn thiếu trạng thái rsyslog/auditd của hệ thống vận hành.',
      'Máy thu Docker ghi đúng sự kiện '+positive.event_id+'. Tra ca '+negative.event_id+' trong cửa sổ thử không có biên nhận; còn thiếu log từ máy thu vận hành.',
    ]);
  } finally {
    await verifier.close();
  }
  await page.reload();
  await page.getByText('03 · Tính áp dụng & kế hoạch xử lý',{exact:true}).click();
  await page.getByLabel('Tính áp dụng',{exact:true}).selectOption('true');
  await page.getByLabel('Lý do áp dụng',{exact:true}).fill('DỮ LIỆU THỬ · Ứng dụng trong phạm vi cần ghi và chuyển log.');
  await page.getByLabel('Kế hoạch xử lý',{exact:true}).fill('DỮ LIỆU THỬ · Xin cấu hình dịch vụ, log máy thu thật và chính sách lưu giữ.');
  await page.getByLabel('Người chịu trách nhiệm xử lý',{exact:true}).fill('IT/SOC · vai trò thử');
  await page.getByLabel('Hạn xử lý',{exact:true}).fill('2026-12-31');
  await page.getByLabel('Cách kiểm tra lại',{exact:true}).fill('Đối chiếu mã sự kiện, tài sản nguồn và dấu thời gian của hai hệ thống.');
  await button(page,'Admin lưu quyết định / kế hoạch nháp').click();
  await expect(page.getByText('Đã ghi quyết định tính áp dụng; SoA toàn bộ vẫn là dự thảo chờ thẩm định.',{exact:true})).toBeVisible();

  const output=join(directory,'a815-soa-final.json');
  const exportButton=button(page,'Xuất SoA JSON');
  if (!await exportButton.isVisible())
    await page.getByText('Quản lý nguồn, tiêu chí và hồ sơ bàn giao',{exact:true}).click();
  const pending=page.waitForEvent('download');
  await exportButton.click();
  await (await pending).saveAs(output);
  const bytes=await readFile(output);
  const soa=JSON.parse(bytes);
  const row=soa.entries.find(e=>e.control_id===id);
  const record=(await readBoard(page,path,headers)).controls.find(c=>c.control_id===id);
  expect(soa.approval).toBe('DRAFT_NOT_APPROVED');
  expect(soa.entries).toHaveLength(56);
  expect(soa.pending_controls).toHaveLength(55);
  expect(row).toMatchObject({applicable:true,human_review_current:true,implementation_status:'Insufficient Evidence'});
  expect(row.human_review).toEqual(record.human_review);
  expect(row.human_review.reviewed_by).toBe(reviewer.user_id);
  expect(row.applicability_recorded_by).toBe(record.applicability.recorded_by);
  expect(row.applicability_recorded_by).not.toBe(reviewer.user_id);
  expect(row.human_review.criteria_reviews[1].evidence_ids.toSorted()).toEqual(sources.map(s=>s.id).sort());
  await expect(button(page,'Admin phê duyệt SoA toàn phạm vi')).toBeDisabled();

  await page.getByLabel('Lọc điều kiện trình duyệt SoA').selectOption('ready');
  await page.getByLabel('Tìm điều kiện SoA theo control hoặc người nhận').fill(id);
  const soaRow=page.getByRole('table').filter({has:page.getByRole('columnheader',{name:'Điều kiện cần bổ sung',exact:true})})
    .getByRole('row').filter({hasText:id});
  await button(soaRow,'Bổ sung').click();
  await openReview(page);
  await expect(page.getByRole('region',{name:'Thẩm định đã lưu',exact:true})).toContainText(sources[1].id);
  const reason=page.getByLabel('Lý do áp dụng',{exact:true});
  if (!await reason.isVisible()) await page.getByText('03 · Tính áp dụng & kế hoạch xử lý',{exact:true}).click();
  await expect(reason).toHaveValue(row.applicability_reason);
  for (const source of sources) await openOriginal(page,source.name,source.sha256);
  await writeFile(join(directory,'a815-soa-proof.json'),JSON.stringify({
    assessment_id:admin.aid,route,scope:'SYNTHETIC_ISOLATED_TEST_ONLY',sources,report_sha256:sha256(raw),
    received:{event_id:positive.event_id,source_asset_id:receipt.event.source_asset_id,
      receiver_asset_id:receipt.receiver_asset_id,emitted_at:receipt.event.emitted_at,received_at:receipt.received_at},
    missing:negative.delivery_evidence.lookup,export_sha256:sha256(bytes),soa_row_opens_records:true,row,
  },null,2)+'\n',{flag:'wx'});
});
