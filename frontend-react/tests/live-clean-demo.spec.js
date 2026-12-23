import { test, expect } from '@playwright/test';
import { readFile, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import {describeToolSelection} from '../src/toolSelection.js';

test.use({ baseURL: process.env.UI_BASE_URL, channel: process.env.ISO_PLAYWRIGHT_CHANNEL || undefined });

test('clean demo: sign in, add synthetic evidence, run Agent and download its report', async ({page}, info) => {
  test.setTimeout(150000);
  expect(process.env.ISO_ISOLATED_TEST).toBe('1');
  expect(process.env.ISO_ISOLATED_DBNAME).toMatch(/^iso_acceptance_[a-f0-9]{12}$/);
  await page.goto('/');
  await page.getByLabel('Tên đăng nhập', {exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
  await page.getByLabel('Mật khẩu', {exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);
  await page.getByRole('button', {name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
  await page.getByRole('button', {name:'Tổng quan 56 control', exact:true}).click();
  await page.getByRole('row').filter({has:page.getByText('A.6.1', {exact:true})})
    .getByRole('button', {name:'Bổ sung', exact:true}).click();
  const original = 'MÔ PHỎNG. ABC DEMO HR-001. Biên bản thử xác nhận HR-001 đã được tuyển mà không qua thẩm tra lý lịch. Không có ngoại lệ đã phê duyệt.';
  await page.getByLabel('Xuất xứ / đơn vị cung cấp').fill('ABC DEMO — dữ liệu mô phỏng để kiểm thử');
  await page.getByLabel('Chọn bản gốc bằng chứng').setInputFiles({
    name:'abc-demo-hr-001.txt', mimeType:'text/plain', buffer:Buffer.from(original),
  });
  const uploaded = page.waitForResponse(r => r.url().endsWith('/controls/A.6.1/sources/upload') &&
    r.request().method() === 'POST');
  await page.getByRole('button', {name:'Lưu nguồn và bản gốc', exact:true}).click();
  const upload = await uploaded;
  expect(upload.status()).toBe(201);
  const {evidence_id: evidenceId} = await upload.json();
  const started = page.waitForResponse(r => r.url().includes('/controls/A.6.1/run?') &&
    r.request().method() === 'POST');
  await page.getByRole('button', {name:/Agent đánh giá hồ sơ đã thu/}).click();
  const job = await started;
  expect(job.status()).toBe(202);
  const {job_id: jobId} = await job.json();
  await page.getByRole('button', {name:'Mở báo cáo lượt này', exact:true}).click({timeout:100000});
  await page.getByText('Nguồn viện dẫn và dấu vết gọi công cụ', {exact:true}).click();
  await expect(page.getByRole('region', {name:'Lượt Agent vừa chạy'})
    .getByText('Nguồn viện dẫn và dấu vết gọi công cụ', {exact:true}).locator('..').locator('pre'))
    .toContainText(evidenceId);
  const download = page.waitForEvent('download');
  await page.getByRole('button', {name:'Tải báo cáo lượt JSON', exact:true}).click();
  const file = await download;
  const path = info.outputPath('clean-demo.json');
  await file.saveAs(path);
  const report = JSON.parse(await readFile(path, 'utf8'));
  expect(report).toMatchObject({job_id:jobId, control_id:'A.6.1', status:'SUCCEEDED'});
  expect(report.evidence_ids).toContain(evidenceId);
  expect(report.rationale.trim().length).toBeGreaterThan(10);
  expect(report.audit_trail).toContain('PLAN USER_EVIDENCE_ONLY');
  expect(report.audit_trail.filter(line => line.startsWith('REACT OBSERVE ')).join('\n'))
    .toContain(evidenceId);
  const steps=page.getByRole('region',{name:'Các bước thu bằng chứng',exact:true});
  const reads=report.audit_trail.filter(line=>line.startsWith('REACT OBSERVE '));
  await expect(steps.locator('li[data-tool]')).toHaveCount(reads.length);
  for(const event of report.audit_trail){
    const selection=describeToolSelection(event);
    if(!selection)continue;
    await expect(steps.getByText(selection.label,{exact:true})).toBeVisible();
    await expect(steps).toContainText(selection.summary);
  }
  await steps.screenshot({path:join(process.env.ISO_ARTIFACT_DIRECTORY,'collection-steps.png')});
  await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'collection-steps.txt'),await steps.innerText());
  const token = await page.evaluate(() => sessionStorage.getItem('iso_team_token'));
  const source = await page.request.get(
    '/api/assessments/' + report.assessment_id + '/enterprise/scope56/controls/A.6.1/sources/' + evidenceId + '/original',
    {headers:{Authorization:'Bearer ' + token}},
  );
  expect(source.status()).toBe(200);
  expect(await source.text()).toBe(original);
  await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY, 'clean-demo.json'), JSON.stringify(report, null, 2));
});
