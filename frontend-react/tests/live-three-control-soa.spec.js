import {test, expect} from '@playwright/test';
import {readFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {join} from 'node:path';

const enabled = process.env.ISO_ISOLATED_TEST === '1' && /^iso_acceptance_[a-f0-9]{12}$/.test(process.env.ISO_ISOLATED_DBNAME || '');
test.use({baseURL:process.env.UI_BASE_URL, channel:'msedge', headless:true, actionTimeout:15000});
test.setTimeout(150000);

test('three lab controls reach a draft SoA through Edge', async ({page}) => {
  test.skip(!enabled, 'Disposable acceptance database required');
  const root = '../docs/a8-results/';
  const bundle = 'a819-package-permissions-1201/';
  const cases = [
    ['A.8.13',['a813-backup-restore-lab-1201.json'],['Hash bản sao khớp seal của một tệp mẫu, còn thiếu log sao lưu vận hành theo kỳ.','Phép khôi phục conforming khớp SHA-256, còn thiếu biên bản đúng hệ thống và căn cứ RPO/RTO.']],
    ['A.8.15',['a815-logging-lab-1201.json'],['Ca conforming có sự kiện và biên nhận máy thu Docker, còn thiếu log từ hệ thống vận hành.','Log mẫu nguyên vẹn theo seal, còn thiếu chính sách lưu giữ và cấu hình máy thu thực tế.']],
    ['A.8.19',[bundle+'report.json',bundle+'lab-catalog.json',bundle+'package-inventory.json',bundle+'write-probes.json'],['Ca approved đo labadmin được ghi và labworker bị từ chối, còn thiếu cấu hình quyền cài thực tế.','base-files khớp danh mục lab, còn thiếu danh mục doanh nghiệp đang hiệu lực và log hoặc phiếu cài đặt.']],
  ];
  await page.goto('/');
  await page.getByLabel('Tên đăng nhập').fill('release_admin');
  await page.getByLabel('Mật khẩu').fill(process.env.INITIAL_ADMIN_PASSWORD);
  await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
  await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
  const aid = await page.evaluate(()=>sessionStorage.getItem('iso_team_assessment'));
  const token = await page.evaluate(()=>sessionStorage.getItem('iso_team_token'));
  const path = '/api/assessments/'+aid+'/enterprise/scope56';
  const headers = {Authorization:'Bearer '+token};
  const context = async () => (await page.request.get(path,{headers})).json();
  const proofs = {};
  for (const [id, files, notes] of cases) {
    const open = () => page.getByRole('row').filter({has:page.getByText(id,{exact:true})}).getByRole('button',{name:'Bổ sung',exact:true}).click();
    await open();
    proofs[id] = [];
    const report = JSON.parse(await readFile(root+files[0],'utf8'));
    const sample = report.cases.find(c=>c.profile==='conforming'||c.case==='approved');
    const inventory = id==='A.8.19' ? JSON.parse(await readFile(root+files[2],'utf8')) : null;
    const asset = inventory?.asset_id || sample.evidence.asset_id;
    const observedAt = inventory?.finished_at || sample.evidence.observed_at;
    const moment = new Date(observedAt);
    const localTime = new Date(moment.getTime()-moment.getTimezoneOffset()*60000).toISOString().slice(0,16);
    for (const file of files) {
      const bytes = await readFile(root+file);
      const name = file.split('/').at(-1);
      await page.getByLabel('Xuất xứ / đơn vị cung cấp').fill('DỮ LIỆU THỬ · Báo cáo Docker lab đã lưu');
      await page.getByLabel('Ghi chú phạm vi / giới hạn mẫu').fill('Dữ liệu thử '+id+'. Ca '+(sample.profile||sample.case)+'. Tài sản '+asset+'. Đo lúc '+observedAt+'.');
      await page.getByLabel(/Thời điểm quan sát nguồn/).fill(localTime);
      await page.getByLabel('Chọn bản gốc bằng chứng').setInputFiles({name,mimeType:'application/json',buffer:bytes});
      await page.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();
      await expect(page.getByText('Đã tiếp nhận nguồn. Chạy đánh giá lại và thẩm định trên nguồn hiện hành.',{exact:true})).toBeVisible();
      const hash = createHash('sha256').update(bytes).digest('hex');
      const current = (await context()).controls.find(c=>c.control_id===id);
      const source = current.evidence.find(e=>e.sha256_hash===hash);
      expect(source, name).toBeTruthy();
      const original = await page.request.get(path+'/controls/'+id+'/sources/'+source.evidence_id+'/original',{headers});
      expect(original.ok()).toBe(true);
      expect(createHash('sha256').update(await original.body()).digest('hex')).toBe(hash);
      proofs[id].push(source.evidence_id);
    }
    await open();
    if (!(await page.getByLabel('Kết luận thẩm định',{exact:true}).isVisible()))
      await page.getByText('02 · Thẩm định kết luận trên nguồn hiện hành',{exact:true}).click();
    const current = (await context()).controls.find(c=>c.control_id===id);
    for (let i=0;i<current.pass_criteria.length;i++) {
      await page.getByLabel('Căn cứ tiêu chí '+(i+1),{exact:true}).fill('DỮ LIỆU THỬ · '+notes[i % notes.length]);
      const citations = id==='A.8.19' ? (i===0 ? [proofs[id][3]] : proofs[id].slice(0,3)) : proofs[id];
      await page.getByLabel('Nguồn tiêu chí '+(i+1),{exact:true}).selectOption(citations);
    }
    await page.getByLabel('Kết luận thẩm định',{exact:true}).selectOption('Insufficient Evidence');
    await page.getByLabel('Căn cứ thẩm định',{exact:true}).fill('DỮ LIỆU THỬ · Bằng chứng lab đại diện. '+notes.join(' '));
    await page.getByRole('button',{name:'Người đánh giá xác nhận',exact:true}).click();
    await expect(page.getByText('Đã lưu thẩm định có danh tính và phiên bản bằng chứng.',{exact:true})).toBeVisible();
    if (!(await page.getByLabel('Tính áp dụng',{exact:true}).isVisible()))
      await page.getByText('03 · Tính áp dụng & kế hoạch xử lý',{exact:true}).click();
    await page.getByLabel('Tính áp dụng',{exact:true}).selectOption('true');
    await page.getByLabel('Lý do áp dụng',{exact:true}).fill('DỮ LIỆU THỬ · '+id+' áp dụng cho dịch vụ tương ứng trong đợt thử.');
    await page.getByLabel('Kế hoạch xử lý',{exact:true}).fill(notes.join(' '));
    await page.getByLabel('Người chịu trách nhiệm xử lý',{exact:true}).fill('IT vận hành lab · vai trò thử');
    await page.getByLabel('Hạn xử lý',{exact:true}).fill('2026-12-31');
    await page.getByLabel('Cách kiểm tra lại',{exact:true}).fill('Thu nguồn vận hành đúng tài sản rồi đối chiếu từng tiêu chí.');
    await page.getByRole('button',{name:'Admin lưu quyết định / kế hoạch nháp',exact:true}).click();
    await expect(page.getByText('Đã ghi quyết định tính áp dụng; SoA toàn bộ vẫn là dự thảo chờ thẩm định.',{exact:true})).toBeVisible();
  }
  const board=await context();
  expect(board.soa.approval_ready).toBe(false);
  for(const [id] of cases) expect(board.controls.find(c=>c.control_id===id).human_review_current).toBe(true);
  await page.getByText('Quản lý nguồn, tiêu chí và hồ sơ bàn giao',{exact:true}).click();
  await expect(page.getByRole('button',{name:'Admin phê duyệt SoA toàn phạm vi',exact:true})).toBeDisabled();
  const pending = page.waitForEvent('download');
  await page.getByRole('button',{name:'Xuất SoA JSON',exact:true}).click();
  const download = await pending;
  const target = join(process.env.ISO_ISOLATED_DIRECTORY,'soa-three-controls.json');
  await download.saveAs(target);
  const soa = JSON.parse(await readFile(target,'utf8'));
  expect(soa.approval).toBe('DRAFT_NOT_APPROVED');
  expect(soa.entries).toHaveLength(56);
  for(const [id] of cases) {
    const row = soa.entries.find(e=>e.control_id===id);
    expect(row.applicable).toBe(true);
    expect(row.applicability_reason).toContain('DỮ LIỆU THỬ');
    for(const evidenceId of proofs[id]) expect(JSON.stringify(row)).toContain(evidenceId);
  }
  console.log(JSON.stringify({assessment_id:aid, proofs, soa:target}));
});
