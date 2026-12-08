import {expect} from '@playwright/test';
import {createHash} from 'node:crypto';
import {readFile} from 'node:fs/promises';

export const sha256=bytes=>createHash('sha256').update(bytes).digest('hex');
export const button=(page,name)=>page.getByRole('button',{name,exact:true});

export async function login(page,name,password) {
  await page.goto('/');
  await page.getByLabel('Tên đăng nhập').fill(name);
  await page.getByLabel('Mật khẩu').fill(password);
  await button(page,'ĐĂNG NHẬP HỆ THỐNG').click();
  await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
  return page.evaluate(()=>({
    token:sessionStorage.getItem('iso_team_token'),
    aid:sessionStorage.getItem('iso_team_assessment'),
  }));
}

export async function openReview(page) {
  if (!await page.getByLabel('Kết luận thẩm định',{exact:true}).isVisible())
    await page.getByText('02 · Thẩm định kết luận trên nguồn hiện hành',{exact:true}).click();
}

export async function upload(page,path,headers,id,name,bytes,asset,observedAt) {
  await page.getByLabel('Xuất xứ / đơn vị cung cấp').fill('DỮ LIỆU THỬ · Docker lab '+id);
  await page.getByLabel('Ghi chú phạm vi / giới hạn mẫu').fill('DỮ LIỆU THỬ · '+id+', tài sản '+asset+', phép đo lab lúc '+observedAt+'.');
  const date=new Date(observedAt);
  const local=new Date(date.getTime()-date.getTimezoneOffset()*60000).toISOString().slice(0,16);
  await page.getByLabel(/Thời điểm quan sát nguồn/).fill(local);
  await page.getByLabel('Chọn bản gốc bằng chứng').setInputFiles({
    name,mimeType:name.endsWith('.log')?'text/plain':'application/json',buffer:bytes,
  });
  await button(page,'Lưu nguồn và bản gốc').click();
  await expect(page.getByText('Đã lưu nguồn mới',{exact:true})).toBeVisible();
  const board=await readBoard(page,path,headers);
  const hash=sha256(bytes);
  const source=board.controls.find(c=>c.control_id===id).evidence.find(e=>e.sha256_hash===hash);
  expect(source).toBeTruthy();
  await assertOriginal(page,path,headers,id,source.evidence_id,hash);
  return {id:source.evidence_id,sha256:hash};
}

export async function readBoard(page,path,headers) {
  const response=await page.request.get(path,{headers});
  expect(response.ok()).toBe(true);
  return response.json();
}

export async function saveReview(page,citations,notes) {
  await openReview(page);
  const fields=page.getByLabel(/^Căn cứ tiêu chí \d+$/);
  expect(await fields.count()).toBe(notes.length);
  for(let i=0;i<notes.length;i++) {
    await fields.nth(i).fill('DỮ LIỆU THỬ · '+notes[i]);
    await page.getByLabel('Nguồn tiêu chí '+(i+1),{exact:true}).selectOption(citations[i]);
  }
  await page.getByLabel('Kết luận thẩm định',{exact:true}).selectOption('Insufficient Evidence');
  await page.getByLabel('Căn cứ thẩm định',{exact:true}).fill('DỮ LIỆU THỬ · '+notes.join(' '));
  await button(page,'Người đánh giá xác nhận').click();
  await expect(page.getByText('Đã lưu thẩm định có danh tính và phiên bản bằng chứng.',{exact:true})).toBeVisible();
}

export async function assertOriginal(page,path,headers,id,sourceId,digest) {
  const response=await page.request.get(path+'/controls/'+id+'/sources/'+sourceId+'/original',{headers});
  expect(response.ok()).toBe(true);
  expect(sha256(await response.body())).toBe(digest);
}

export async function openOriginal(page,name,digest) {
  const pending=page.waitForEvent('download');
  await page.getByRole('button',{name:new RegExp(name.replaceAll('.','\\.'))}).click();
  const file=await pending;
  expect(sha256(await readFile(await file.path()))).toBe(digest);
}
