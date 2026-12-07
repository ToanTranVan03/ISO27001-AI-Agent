import {test, expect} from '@playwright/test';

test.use({baseURL: process.env.UI_BASE_URL, channel: process.env.ISO_PLAYWRIGHT_CHANNEL || undefined});

test('an interrupted report opens its existing retry and links back to history', async ({page}) => {
  const old = process.env.ISO_RETRY_OLD_JOB;
  const next = process.env.ISO_RETRY_NEW_JOB;
  expect(process.env.ISO_ISOLATED_DBNAME).toMatch(/^iso_acceptance_[a-f0-9]{12}$/);
  expect(old).toBeTruthy();
  expect(next).toBeTruthy();
  await page.goto('/#view=scope56&control=A.6.1&assessment=' +
    process.env.ISO_RETRY_ASSESSMENT + '&job=' + old);
  await page.getByLabel('Tên đăng nhập', {exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
  await page.getByLabel('Mật khẩu', {exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);
  await page.getByRole('button', {name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
  const report = page.getByRole('region', {name:'Lượt Agent vừa chạy'});
  await expect(report.getByRole('alert')).toContainText('Control đã mở khóa');
  await report.getByRole('button', {name:'Chạy lại từ nguồn hiện hành', exact:true}).click();
  await expect(report.getByText(next, {exact:true})).toBeVisible();
  await report.getByRole('button', {name:'Mở báo cáo lượt này', exact:true}).click();
  await report.getByText('Nguồn viện dẫn và dấu vết gọi công cụ', {exact:true}).click();
  await expect(report.locator('pre')).toContainText(process.env.ISO_RETRY_NEW_SOURCE);
  await report.getByRole('button', {name:'Xem lượt bị gián đoạn', exact:true}).click();
  await expect(report.getByText(old, {exact:true})).toBeVisible();
  await expect(report.getByRole('alert')).toContainText('API khởi động lại');
});
