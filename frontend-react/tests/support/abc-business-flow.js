import {expect} from '@playwright/test';
import {readFile,readdir,writeFile,mkdir} from 'node:fs/promises';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';

const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const deep=new Set(['A.6.1','A.6.3','A.7.2','A.8.8','A.8.9','A.8.13','A.8.15','A.8.19','A.8.25','A.8.28','A.8.32']);

export async function runABCBusinessFlow({page,request,client,headers,out}){
 const aid=client.campaign.assessment_id,base=`/api/assessments/${aid}`,
  scope=base+'/enterprise/scope56',company=base+'/enterprise/company',results=[],chapters=[];
 const command=(module,args)=>execFileSync(process.env.ISO_PYTHON_EXE,['-B','-X','utf8','-m',module,...args],
  {cwd:'..',timeout:120000,maxBuffer:8*1024*1024});
 const call=async(method,path,data,authorization=headers.Authorization)=>{
  const r=await request.fetch(path,{method,headers:{Authorization:authorization},data,timeout:60000});
  expect(r.ok(),`${method} ${path}: ${await r.text()}`).toBe(true);return r.json();
 };
 const mark=async(name,extra={})=>{
  chapters.push({name,at:new Date().toISOString(),...extra});
  await writeFile(join(out,'abc-chapters.json'),JSON.stringify(chapters,null,2));
 };
 const root=join(out,'abc-sources');
 const cleanup=async()=>{
  try{await readFile(join(root,'A.8.13','state.json'));}catch(error){if(error.code==='ENOENT')return;throw error;}
  command('scripts.a813_source_lab',['finish','--folder',join(root,'A.8.13')]);
 };
 const save=async()=>writeFile(join(out,'record-matrix-56.json'),JSON.stringify({
  protocol:'abc-business-acceptance-v1',assessment_id:aid,synthetic:true,expert_labels:0,
  model_mode:'LOCAL_OLLAMA_SELECTION',exercised_controls:new Set(results.map(r=>r.control_id)).size,
  results,professional_approval:false,partial_progress:true},null,2));
 try{
  await mark('Khóa hồ sơ và đáp án thiết kế trước khi đánh giá');
  command('scripts.abc_acceptance_fixtures',['--assessment',aid,'--output',root]);
  const frozenPath=root+'-locked-design.json',frozenBytes=await readFile(frozenPath),frozen=JSON.parse(frozenBytes);
  expect(hash(frozenBytes)).toBe((await readFile(root+'-locked-design.sha256','utf8')).trim());
  const actors={};
  for(const role of ['consultant','business_admin','operator','verifier']){
   const username='abc_'+role+'_'+aid.slice(0,8);
   const member=await call('POST',`/api/clients/${client.client_id}/campaigns/${aid}/members`,{
    username,password:process.env.ISO_ASSESSOR_PASSWORD,display_name:'MÔ PHỎNG ABC · '+role,role});
   const login=await request.post('/api/auth/login',{data:{username,password:process.env.ISO_ASSESSOR_PASSWORD}});
   expect(login.ok()).toBe(true);actors[role]={id:member.user_id,token:'Bearer '+(await login.json()).access_token};
  }
  await writeFile(join(out,'abc-roles.json'),JSON.stringify({synthetic:true,
   roles:Object.fromEntries(Object.entries(actors).map(([role,a])=>[role,a.id])),
   note:'Admin is the trial approver; verifier is the research reviewer, not an expert label.'},null,2));
  let inventory=await call('GET',company);
  const departments=frozen.departments;
  // The first directory entry is entered on screen; the remaining declared rows use the same API.
  await page.goto(`/#view=company&assessment=${aid}`);
  await page.getByText('Khai báo / sửa danh mục doanh nghiệp — không tự tạo bằng chứng',{exact:true}).click();
  for(const [label,value] of [['Mã danh mục (nhân viên dùng EMP-001)','EMP-001'],
   ['Họ tên nhân viên','Nhân viên mô phỏng 001'],['Phòng ban',departments[0]],
   ['Chức danh','Nhân sự ABC thử nghiệm'],['Lý do tạo/sửa danh mục','MÔ PHỎNG: khai báo danh mục, không tạo bằng chứng tuân thủ.']]){
   await page.getByRole('textbox',{name:label,exact:true}).fill(value);
  }
  await page.getByRole('button',{name:'Lưu danh mục theo snapshot hiện tại',exact:true}).click();
  await expect(page.getByRole('button',{name:'EMP-001 · Nhân viên mô phỏng 001',exact:true})).toBeVisible();
  inventory=await call('GET',company);
  for(let i=2;i<=150;i++){
   const id='EMP-'+String(i).padStart(3,'0');
   const response=await call('PUT',company+'/inventory/person/'+id,{
    name:'Nhân viên mô phỏng '+String(i).padStart(3,'0'),department:departments[(i-1)%8],
    job_title:'Nhân sự ABC thử nghiệm',note:'MÔ PHỎNG: danh mục được khai qua API, không chứng minh tuân thủ.',
    expected_snapshot_hash:inventory.snapshot_hash});inventory=response.snapshot;
  }
  expect(inventory.people).toHaveLength(150);
  const technical=JSON.parse(await readFile(join(root,'A.8.1','configuration-export.json'),'utf8'));
  const assets=technical.records.map((r,i)=>({id:r.asset_id,name:['Máy chủ Linux mô phỏng','Máy tính Windows mô phỏng','Máy chủ cơ sở dữ liệu mô phỏng'][i],kind:'hardware'}));
  for(const [id,name,kind] of [['ABC-IAM','Hệ thống tài khoản','software'],['ABC-GIT','Kho mã nguồn Git','software'],
   ['ABC-CI','Hệ thống CI/CD','software'],['ABC-BACKUP','Dịch vụ sao lưu','software'],['ABC-LOG','Máy thu nhật ký','software'],
   ['ABC-NET','Thiết bị mạng','hardware'],['ABC-ENTRY','Kiểm soát ra vào','physical']])assets.push({id,name,kind});
  for(const asset of assets){
   const response=await call('PUT',company+'/inventory/asset/'+asset.id,{
    name:asset.name,department:departments[4],employee_id:'EMP-001',asset_type:asset.kind,
    note:'MÔ PHỎNG: chỉ khai báo tài sản, chưa xác nhận cấu hình hoặc tuân thủ.',
    expected_snapshot_hash:inventory.snapshot_hash});inventory=response.snapshot;
  }
  for(let i=1;i<=3;i++){
   const response=await call('PUT',company+'/inventory/account/ABC-ACCOUNT-'+i,{
    name:'ABC identity service',department:departments[4],employee_id:'EMP-'+String(i).padStart(3,'0'),active:null,
    note:'MÔ PHỎNG: tài khoản khai báo, không cấp hoặc thu hồi quyền thật.',
    expected_snapshot_hash:inventory.snapshot_hash});inventory=response.snapshot;
  }
  await writeFile(join(out,'abc-inventory.json'),JSON.stringify(inventory,null,2));
  const contextRecord=(await call('GET',base+'/remediation')).records.find(r=>r.kind==='context');
  await call('PUT',base+'/remediation/context',{
   expected_version:contextRecord.version,name:'Công ty TNHH Công nghệ ABC · MÔ PHỎNG',sector:'Phát triển phần mềm và dịch vụ CNTT',
   isms_scope:'150 nhân viên mô phỏng, hai địa điểm; tiêu chí đại diện của 56 control theo rubric nghiên cứu.',
   locations:'SITE-A trụ sở; SITE-B chi nhánh',departments:departments.join(', '),
   assets_systems:assets.map(a=>a.id+' '+a.name).join('; '),obligations:'Hợp đồng và chính sách giả lập; không phải tư vấn pháp lý.',
   risks:'Nguồn thiếu, hết hạn, mâu thuẫn và cấu hình sai trong bộ dữ liệu thử.',contact:'Điều phối viên ABC mô phỏng'});
  const board=await call('GET',scope);
  expect(board.controls).toHaveLength(56);
  await call('POST',base+'/enterprise/assessment-requests',{
   title:'ABC · Yêu cầu hồ sơ 56 control',objective:'Đánh giá nguồn tổng hợp đúng tài sản, kỳ và phạm vi rubric nghiên cứu.',
   control_ids:board.controls.map(c=>c.control_id),note:'MÔ PHỎNG: không gửi email hoặc tạo nghĩa vụ cho người thật.'},actors.business_admin.token);
  await writeFile(join(out,'abc-source-requests.json'),JSON.stringify(board.source_requests,null,2));
  await mark('Bắt đầu đánh giá 56 control từ hồ sơ đã khóa');
  const selected=process.env.ISO_ABC_CONTROLS?.split(',');
  for(const entry of frozen.cases.filter(c=>!selected||selected.includes(c.control_id))){
   const cid=entry.control_id,control=board.controls.find(c=>c.control_id===cid);
   await mark('Nộp nguồn '+cid,{control_id:cid});
   await page.goto(`/#view=scope56&assessment=${aid}&control=${cid}`);
   for(const file of await readdir(entry.folder)){
    await page.getByLabel('Xuất xứ / đơn vị cung cấp',{exact:true}).fill('MÔ PHỎNG · ABC / '+cid+' / nguồn gốc đã khóa');
    await page.getByLabel('Chọn bản gốc bằng chứng',{exact:true}).setInputFiles(join(entry.folder,file));
    await page.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();
    await expect(page.getByText('Đã lưu nguồn mới',{exact:true})).toBeVisible();
   }
   const before=await call('GET',scope),sourceRow=before.controls.find(c=>c.control_id===cid);
   const originalSources=sourceRow.evidence.filter(e=>!e.is_sample);
   expect(originalSources.length).toBeGreaterThan(0);
   await mark('Agent đánh giá '+cid,{control_id:cid});
   const began=Date.now();
   const pending=page.waitForResponse(r=>r.request().method()==='POST'&&r.url().includes('/controls/'+cid+'/run'));
   await page.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();
   const start=await pending;expect(start.status(),await start.text()).toBe(202);
   const job=await start.json();
   await expect.poll(async()=>(await call('GET','/api/jobs/'+job.job_id)).status,{timeout:240000}).toBe('SUCCEEDED');
   const report=await call('GET','/api/jobs/'+job.job_id+'/report');
   expect(report.assessment_id).toBe(aid);expect(report.control_id).toBe(cid);
   const reportPath=join(out,'abc-'+cid+'-report.json');
   await writeFile(reportPath,JSON.stringify(report,null,2));
   await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
   const download=page.waitForEvent('download');
   await page.getByRole('button',{name:'Tải báo cáo lượt JSON',exact:true}).click();
   const downloaded=await download;await downloaded.saveAs(join(out,'abc-'+cid+'-download.json'));
   const loaded=JSON.parse(await readFile(await downloaded.path(),'utf8'));
   expect(loaded.job_id).toBe(job.job_id);expect(loaded.conclusion).toBe(report.conclusion);
   if(deep.has(cid)){
    for(const [ext,label] of [['pdf','PDF'],['xlsx','Excel']]){
     const pending=page.waitForEvent('download');await page.getByRole('button',{name:'Tải báo cáo '+label,exact:true}).click();
     await(await pending).saveAs(reportPath.replace('.json','.'+ext));
    }
    command('scripts.check_abc_exports',[reportPath]);
    const steps=page.getByRole('region',{name:'Các bước thu bằng chứng',exact:true});
    await expect(steps).toBeVisible();await steps.scrollIntoViewIfNeeded();
    await page.screenshot({path:join(out,'abc-'+cid+'.png')});
   }
   await page.reload();await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
   await expect(page.getByRole('button',{name:'Tải báo cáo lượt JSON',exact:true})).toBeVisible();
   const row={...entry,assessment_id:aid,job_id:job.job_id,evaluation_id:report.evaluation_id,
    name:control.name,actual:report.conclusion,matched:entry.expected===report.conclusion,
    evidence_ids:report.evidence_ids,sources:originalSources.map(e=>({id:e.evidence_id,sha256:e.sha256_hash})),
    elapsed_wall_seconds:(Date.now()-began)/1000,started_at:report.started_at,finished_at:report.finished_at,
    route:`/#view=scope56&assessment=${aid}&control=${cid}&job=${job.job_id}`};
   results.push(row);await save();
   await mark('Đã lưu kết quả '+cid,{control_id:cid,actual:row.actual,matched:row.matched});
  }
  await mkdir(join(out,'abc-extras'),{recursive:true});
  if(process.env.ISO_ABC_ACCEPTANCE_PHASE==='remediation'){
   const {remediateABC}=await import('./abc-remediation-flow.js');
   await remediateABC({page,request,aid,clientId:client.client_id,headers,root,out,results});
  }
  for(const width of [1366,1920]){
   await page.setViewportSize({width,height:900});
   await page.goto(`/#view=scope56&assessment=${aid}&control=A.8.13`);
   const dimensions=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth}));
   await writeFile(join(out,'abc-viewport-'+width+'.json'),JSON.stringify(dimensions));
   await page.screenshot({path:join(out,'abc-viewport-'+width+'.png')});
   expect(dimensions.scroll).toBeLessThanOrEqual(width+1);
  }
  await writeFile(join(out,'abc-final-scope.json'),JSON.stringify(await call('GET',scope),null,2));
  for(const [relative,digest] of Object.entries(frozen.file_sha256))
   expect(hash(await readFile(join(root,relative))),relative).toBe(digest);
  await writeFile(join(out,'abc-frozen-source-check.json'),JSON.stringify({
   frozen_design_sha256:hash(frozenBytes),source_files_checked:Object.keys(frozen.file_sha256).length,
   unchanged:hash(await readFile(frozenPath))===hash(frozenBytes)}));
  await mark('Kết thúc lượt đánh giá; giữ cả các ca lệch thiết kế');
  await save();
  const mismatch=results.filter(r=>!r.matched);
  // Keep first outputs and all remaining cases, then report every mismatch rather than selecting winners.
  expect(mismatch.map(r=>({control:r.control_id,expected:r.expected,actual:r.actual}))).toEqual([]);
  }finally{await cleanup();}
 return {results,chapters};
}
