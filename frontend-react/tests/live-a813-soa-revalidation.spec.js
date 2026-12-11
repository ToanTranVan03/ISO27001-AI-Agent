import {expect,test} from '@playwright/test';
import {randomUUID} from 'node:crypto';
import {readFile,writeFile,copyFile,mkdtemp} from 'node:fs/promises';
import {join} from 'node:path';
import {button,sha256,login,openReview,upload,readBoard,saveReview,assertOriginal,openOriginal} from './scope56-lab-helpers.js';
import {mkdir} from 'node:fs/promises';

const id='A.8.13';
const directory=process.env.ISO_ISOLATED_DIRECTORY;
const enabled=process.env.ISO_ISOLATED_TEST==='1' && /^iso_acceptance_[a-f0-9]{12}$/.test(process.env.ISO_ISOLATED_DBNAME||'');

test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||(process.platform==='win32'?'msedge':'chromium'),headless:true,actionTimeout:12000});
test.setTimeout(120000);

async function openControl(page) {
  await page.getByRole('row').filter({has:page.getByText(id,{exact:true})}).getByRole('button',{name:'Bổ sung',exact:true}).click();
  await expect(page.getByRole('heading',{name:/^A\.8\.13 ·/})).toBeVisible();
}

async function exportDraft(page,stage) {
  const exportButton=button(page,'Xuất SoA JSON');
  if (!await exportButton.isVisible())
    await page.getByText('Quản lý nguồn, tiêu chí và hồ sơ bàn giao',{exact:true}).click();
  await expect(button(page,'Admin phê duyệt SoA toàn phạm vi')).toBeDisabled();
  const pending=page.waitForEvent('download');
  await exportButton.click();
  const filename=join(directory,'a813-soa-'+stage+'.json');
  await (await pending).saveAs(filename);
  const raw=await readFile(filename);
  const soa=JSON.parse(raw);
  expect(soa.entries).toHaveLength(56);
  expect(soa.approval).toBe('DRAFT_NOT_APPROVED');
  expect(soa.approval_ready).toBe(false);
  expect(soa.pending_rubric_approval).toBe(true);
  return {sha256:sha256(raw),fingerprint:soa.fingerprint,approval:soa.approval,pending_controls:soa.pending_controls.length,
    row:soa.entries.find(e=>e.control_id===id),blockers:soa.readiness.controls.find(c=>c.control_id===id).blockers};
}

test('A.8.13 retains the stale review and revalidates it against new evidence',async({page,browser})=>{
  test.skip(!enabled,'Disposable acceptance database required');
  const admin=await login(page,'release_admin',process.env.INITIAL_ADMIN_PASSWORD);
  const headers={Authorization:'Bearer '+admin.token};
  const path='/api/assessments/'+admin.aid+'/enterprise/scope56';
  const user=await page.request.post('/api/team/users',{headers,data:{
    username:'release_a813_reviewer',display_name:'DỮ LIỆU THỬ · Người đánh giá A.8.13',
    password:process.env.ISO_ASSESSOR_PASSWORD,
  }});
  expect(user.status()).toBe(201);
  const reviewer=await user.json();
  expect(reviewer.role).toBe('assessor');
  const role=await page.request.put('/api/assessments/'+admin.aid+'/remediation/roles',{
    headers,data:{user_id:reviewer.user_id,role:'verifier'},
  });
  expect(role.ok()).toBe(true);
  const saved=await readFile('../docs/a8-results/a813-backup-restore-lab-1201.json');
  const sample=JSON.parse(saved).cases.find(c=>c.profile==='conforming').evidence;
  const archived=Object.fromEntries(sample.artifacts.map(a=>[a.artifact,a]));
  const backupReceipt=JSON.parse(archived['backup-receipt.json'].content);
  const restoreReceipt=JSON.parse(archived['restore-receipt.json'].content);
  expect(backupReceipt.asset_id).toBe(sample.asset_id);
  for (const field of ['asset_id','object_id','backup_id'])
    expect(restoreReceipt[field]).toBe(backupReceipt[field]);
  expect(Date.parse(backupReceipt.created_at)).toBeLessThanOrEqual(Date.parse(restoreReceipt.restored_at));
  expect(Date.parse(restoreReceipt.restored_at)).toBeLessThanOrEqual(Date.parse(sample.observed_at));
  for (const name of ['backup-receipt.json','restore-receipt.json','backup.dat','restored.dat','backup.sha256'])
    expect(sha256(Buffer.from(archived[name].content,'utf8'))).toBe(archived[name].sha256);
  expect(backupReceipt.backup_sha256).toBe(archived['backup.sha256'].content.trim());
  expect(restoreReceipt.input_sha256).toBe(archived['backup.dat'].sha256);
  expect(restoreReceipt.restored_sha256).toBe(archived['restored.dat'].sha256);
  expect(restoreReceipt.restored_sha256).toBe(backupReceipt.backup_sha256);
  await openControl(page);
  const first=await upload(page,path,headers,id,'backup-receipt.json',Buffer.from(archived['backup-receipt.json'].content),sample.asset_id,backupReceipt.created_at);
  const originalRestore=await upload(page,path,headers,id,'restore-receipt.json',Buffer.from(archived['restore-receipt.json'].content),sample.asset_id,restoreReceipt.restored_at);
  // Keep the passing and deliberately different restores as distinct source records.
  // Receipt JSON hashes identify documents; input/restored_sha256 identify data bytes.
  const pairs=[];
  for (const profile of ['conforming','mixed']) {
    const trial=JSON.parse(saved).cases.find(c=>c.profile===profile);
    const artifacts=Object.fromEntries(trial.evidence.artifacts.map(a=>[a.artifact,a]));
    const backup=JSON.parse(artifacts['backup-receipt.json'].content);
    const restore=JSON.parse(artifacts['restore-receipt.json'].content);
    for (const a of Object.values(artifacts)) expect(sha256(Buffer.from(a.content))).toBe(a.sha256);
    for (const field of ['asset_id','object_id','backup_id']) expect(backup[field]).toBe(restore[field]);
    expect(backup.asset_id).toBe(trial.evidence.asset_id);
    expect(backup.backup_sha256).toBe(artifacts['backup.dat'].sha256);
    expect(restore.input_sha256).toBe(artifacts['backup.dat'].sha256);
    expect(restore.restored_sha256).toBe(artifacts['restored.dat'].sha256);
    const matches=artifacts['backup.dat'].content===artifacts['restored.dat'].content;
    expect(matches).toBe(profile==='conforming');
    expect(trial.result.status).toBe(matches?'Compliant':'Partially Compliant');
    const name=`a813-${profile}-pair.json`;
    const bundle={classification:'SYNTHETIC_LAB_RESTORE_PAIR',profile,
      technical_summary:matches?'Khôi phục khớp nội dung bản sao đã niêm phong.':'Ca đối chứng cố ý: bản khôi phục khác nội dung bản sao.',
      scope:'Một tệp mẫu trong Docker lab; không phải kết luận vận hành của đợt chính.',
      archive_report_sha256:sha256(saved),observation_id:trial.evidence.evidence_id,
      backup_id:backup.backup_id,restore_id:restore.restore_id,asset_id:backup.asset_id,
      object_id:backup.object_id,observed_at:trial.evidence.observed_at,
      data_matches:matches,lab_rubric_conclusion:trial.result.status,
      hash_meaning:'artifacts[*].sha256 là hash byte của từng tệp; backup_sha256/input_sha256/restored_sha256 trong biên nhận là hash dữ liệu, không phải hash JSON biên nhận.',
      artifacts:trial.evidence.artifacts};
    const bytes=Buffer.from(JSON.stringify(bundle,null,2)+'\n');
    await writeFile(join(directory,name),bytes,{flag:'wx'});
    await openControl(page);
    const source=await upload(page,path,headers,id,name,bytes,backup.asset_id,trial.evidence.observed_at);
    const local=join(directory,'a813-pairs',profile);await mkdir(local,{recursive:true});
    for(const [name,a] of Object.entries(artifacts)) await writeFile(join(local,name),a.content,{flag:'wx'});
    pairs.push({...source,filename:name,backup_id:backup.backup_id,restore_id:restore.restore_id,
      asset_id:backup.asset_id,observation_id:trial.evidence.evidence_id,data_matches:matches,
      backup_data_sha256:artifacts['backup.dat'].sha256,restored_data_sha256:artifacts['restored.dat'].sha256,
      backup_receipt_sha256:artifacts['backup-receipt.json'].sha256,
      restore_receipt_sha256:artifacts['restore-receipt.json'].sha256,
      lab_rubric_conclusion:trial.result.status});
  }
  const pairIds=pairs.map(p=>p.id);
  await openControl(page);
  const notes=['Bản sao lab của một tệp khớp seal. Còn thiếu log sao lưu vận hành theo kỳ.',
               'Hai ca độc lập: conforming khớp 22 byte; mixed cố ý khác dữ liệu. Hai mã bản sao khác nhau, không ghép chéo biên nhận. Kết luận kỹ thuật lần lượt Tuân thủ/Tuân thủ một phần; còn thiếu biên bản vận hành và chứng cứ RPO/RTO.'];
  await saveReview(page,[[first.id,...pairIds],[first.id,originalRestore.id,...pairIds]],notes);
  await page.getByText('03 · Tính áp dụng & kế hoạch xử lý',{exact:true}).click();
  await page.getByLabel('Tính áp dụng',{exact:true}).selectOption('true');
  await page.getByLabel('Lý do áp dụng',{exact:true}).fill('DỮ LIỆU THỬ · Dịch vụ trong phạm vi cần kiểm tra sao lưu và khôi phục.');
  await page.getByLabel('Kế hoạch xử lý',{exact:true}).fill('DỮ LIỆU THỬ · Thu log sao lưu theo kỳ và biên bản khôi phục đúng hệ thống, kiểm RPO/RTO.');
  await page.getByLabel('Người chịu trách nhiệm xử lý',{exact:true}).fill('IT vận hành · vai trò thử');
  await page.getByLabel('Hạn xử lý',{exact:true}).fill('2026-12-31');
  await page.getByLabel('Cách kiểm tra lại',{exact:true}).fill('Đối chiếu hash tệp phục hồi và thời điểm đo trên đúng tài sản.');
  await button(page,'Admin lưu quyết định / kế hoạch nháp').click();
  await expect(page.getByText('Đã ghi quyết định tính áp dụng; SoA toàn bộ vẫn là dự thảo chờ thẩm định.',{exact:true})).toBeVisible();
  const initial=await exportDraft(page,'initial');
  expect(initial.row.human_review_current).toBe(true);
  expect(initial.row.applicable).toBe(true);
  expect(initial.blockers).toEqual([]);
  expect(initial.row.human_review.evidence_ids.toSorted()).toEqual([first.id,originalRestore.id,...pairIds].sort());
  expect(initial.row.human_review.conclusion).toBe('Insufficient Evidence');

  // Restore the same archived backup into the isolated run directory and measure the new file.
  const temp=await mkdtemp(join(directory,'a813-restore-'));
  const backupFile=join(temp,'backup.dat');
  const restoredFile=join(temp,'restored.dat');
  const backup=Buffer.from(archived['backup.dat'].content,'utf8');
  expect(sha256(backup)).toBe(backupReceipt.backup_sha256);
  await writeFile(backupFile,backup,{flag:'wx'});
  await copyFile(backupFile,restoredFile);
  const record={
    schema:'a813-restore-receipt-v1',classification:'SYNTHETIC_LAB_RESTORE_REPLAY',
    scope:'DỮ LIỆU THỬ · Phục hồi lại một bản sao tệp mẫu đã lưu trong thư mục cô lập.',
    asset_id:backupReceipt.asset_id,backup_id:backupReceipt.backup_id,object_id:backupReceipt.object_id,
    restore_id:randomUUID(),restored_at:new Date().toISOString(),
    input_sha256:sha256(await readFile(backupFile)),restored_sha256:sha256(await readFile(restoredFile)),
    baseline_evidence_id:first.id,
  };
  expect(record.restored_sha256).toBe(record.input_sha256);
  expect(Date.parse(record.restored_at)).toBeGreaterThan(Date.parse(sample.observed_at));
  const recordBytes=Buffer.from(JSON.stringify(record,null,2)+'\n');
  await writeFile(join(directory,'a813-new-restore-receipt.json'),recordBytes,{flag:'wx'});
  const second=await upload(page,path,headers,id,'a813-replay-receipt.json',recordBytes,record.asset_id,record.restored_at);
  expect(second.id).not.toBe(first.id);
  await page.reload();
  await openControl(page);
  await openReview(page);
  await expect(page.getByText(/Thẩm định cũ, cần kiểm tra lại/)).toBeVisible();
  const stale=await exportDraft(page,'stale');
  expect(stale.row.human_review_current).toBe(false);
  expect(stale.row.human_review).toEqual(initial.row.human_review);
  expect(stale.row.evidence_ids).toEqual(expect.arrayContaining([first.id,originalRestore.id,second.id]));
  expect(stale.blockers).toContain('review_missing');
  expect(stale.pending_controls).toBe(initial.pending_controls+1);
  await expect(page.getByRole('heading',{name:'Thẩm định đã lưu',exact:true})).toBeVisible();
  await expect(page.getByText(initial.row.human_review.rationale,{exact:true})).toBeVisible();
  const savedReview=page.getByRole('region',{name:'Thẩm định đã lưu',exact:true});
  await expect(savedReview).toContainText('Cần rà lại trên bộ nguồn hiện hành');
  await expect(savedReview).toContainText('Chưa đủ bằng chứng');
  await expect(savedReview).toContainText(first.id);
  await savedReview.screenshot({path:join(directory,'a813-stale-review.png')});

  const reviewerPage=await browser.newPage({baseURL:process.env.UI_BASE_URL});
  try {
    const session=await login(reviewerPage,reviewer.username,process.env.ISO_ASSESSOR_PASSWORD);
    expect(session.aid).toBe(admin.aid);
    await openControl(reviewerPage);
    const reviewResponse=reviewerPage.waitForResponse(response=>response.url().endsWith('/scope56/reviews')&&response.request().method()==='POST');
    await saveReview(reviewerPage,[[first.id,...pairIds],[first.id,originalRestore.id,second.id,...pairIds]],[
      notes[0],notes[1]+' Biên nhận mới đo lại đúng bản sao của ca conforming, hash vẫn khớp.',
    ]);
    expect((await (await reviewResponse).json()).reviewed_by).toBe(reviewer.user_id);
  } finally {
    await reviewerPage.close();
  }
  await page.reload();
  await expect(page.getByRole('heading',{name:/^A\.8\.13 ·/})).toBeVisible();
  await openReview(page);
  await expect(page.getByRole('region',{name:'Thẩm định đã lưu',exact:true})).toContainText('Áp dụng cho bộ nguồn hiện hành');
  const final=await exportDraft(page,'final');
  expect(final.row.human_review_current).toBe(true);
  expect(final.row.human_review.reviewed_by).toBe(reviewer.user_id);
  expect(final.row.human_review.reviewed_by).not.toBe(initial.row.human_review.reviewed_by);
  expect(final.row.human_review.conclusion).toBe('Insufficient Evidence');
  expect(final.row.human_review.criteria_reviews[1].evidence_ids.toSorted()).toEqual([first.id,originalRestore.id,second.id,...pairIds].sort());
  const board=await readBoard(page,path,headers);
  const latest=board.controls.find(c=>c.control_id===id);
  expect(final.row.human_review).toEqual(latest.human_review);
  expect(final.row.applicability_recorded_by).toBe(latest.applicability.recorded_by);
  expect(final.row.applicability_recorded_by).not.toBe(final.row.human_review.reviewed_by);
  expect(final.row.applicability_reason).toBe(latest.applicability.reason);
  expect(final.row.treatment).toContain('RPO/RTO');
  expect(final.row.applicability_reason).toBe(initial.row.applicability_reason);
  expect(final.blockers).not.toContain('review_missing');
  expect(final.pending_controls).toBe(initial.pending_controls);
  expect(new Set([initial.fingerprint,stale.fingerprint,final.fingerprint]).size).toBe(3);
  await assertOriginal(page,path,headers,id,first.id,first.sha256);
  await assertOriginal(page,path,headers,id,originalRestore.id,originalRestore.sha256);
  await assertOriginal(page,path,headers,id,second.id,second.sha256);
  await page.getByLabel('Lọc điều kiện trình duyệt SoA').selectOption('ready');
  await page.getByLabel('Tìm điều kiện SoA theo control hoặc người nhận').fill(id);
  const soaRow=page.getByRole('table').filter({has:page.getByRole('columnheader',{name:'Điều kiện cần bổ sung',exact:true})})
    .getByRole('row').filter({hasText:id});
  await button(soaRow,'Bổ sung').click();
  await openReview(page);
  await expect(page.getByRole('region',{name:'Thẩm định đã lưu',exact:true})).toContainText(originalRestore.id);
  const reason=page.getByLabel('Lý do áp dụng',{exact:true});
  if (!await reason.isVisible())
    await page.getByText('03 · Tính áp dụng & kế hoạch xử lý',{exact:true}).click();
  await expect(reason).toHaveValue(final.row.applicability_reason);
  await openOriginal(page,'backup-receipt.json',first.sha256);
  await openOriginal(page,'restore-receipt.json',originalRestore.sha256);
  for (const pair of pairs) {
    await assertOriginal(page,path,headers,id,pair.id,pair.sha256);
    await openOriginal(page,pair.filename,pair.sha256);
  }
  if (!await button(page,'Đọc nội dung bằng chứng').isVisible())
    await page.getByText('01 · Đọc tiêu chí & bổ sung bằng chứng',{exact:true}).click();
  await button(page,'Đọc nội dung bằng chứng').click();
  const visibleSources=page.locator('pre').filter({hasText:'SYNTHETIC_LAB_RESTORE_PAIR'});
  await expect(visibleSources.first()).toBeVisible();
  for (const pair of pairs) await expect(visibleSources.first()).toContainText(pair.backup_id);
  const approval=await page.request.post(path+'/approval',{headers,data:{
    fingerprint:final.fingerprint,note:'DỮ LIỆU THỬ · Yêu cầu bị chặn vì hồ sơ và rubric toàn phạm vi chưa đủ.',
  }});
  expect(approval.status()).toBe(409);
  const history=JSON.parse(await readFile(join(directory,'a8-study',admin.aid,'settings','scope56-reviews.json'),'utf8'));
  const reviews=history.filter(row=>row.control_id===id);
  expect(reviews).toEqual([initial.row.human_review,final.row.human_review]);
  await page.getByRole('region',{name:'Thẩm định đã lưu',exact:true}).screenshot({path:join(directory,'a813-current-review.png')});
  const proof={assessment_id:admin.aid,classification:'SYNTHETIC_ISOLATED_TEST_ONLY',control_id:id,
    sources:[first,originalRestore,second,...pairs],paired_cases:pairs,
    stages:{initial,stale,final},approval_http_status:approval.status(),
    archive:{sha256:sha256(saved),backup_id:backupReceipt.backup_id,restore_id:restoreReceipt.restore_id,
      asset_id:backupReceipt.asset_id,object_id:backupReceipt.object_id,backup_created_at:backupReceipt.created_at,
      restored_at:restoreReceipt.restored_at,data_sha256:backupReceipt.backup_sha256},
    soa_row_opens_records:true,review_history_count:reviews.length};
  await writeFile(join(directory,'a813-review-revalidation-proof.json'),JSON.stringify(proof,null,2)+'\n',{flag:'wx'});
});
