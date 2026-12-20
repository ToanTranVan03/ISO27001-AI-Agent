import {test,expect} from '@playwright/test';
import {completeDefenseFlow} from './support/a88-defense-flow.js';
import {createHash} from 'node:crypto';
import {readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {performance} from 'node:perf_hooks';
import {randomUUID} from 'node:crypto';

const packageLab=process.env.ISO_A819_REACT_LIVE_READS==='1';
const remediation=process.env.ISO_TEST_A88_REACT_LINK==='1';
const control=packageLab?'A.8.19':'A.8.8';
const assessment=packageLab?'c84866ac-69b2-46ba-8859-b86789b81901':'781f9732-aab8-46ec-9399-d2f51d201d9e';
const hash=content=>createHash('sha256').update(content).digest('hex');
test.use({baseURL:process.env.UI_BASE_URL,channel:'msedge',headless:true,actionTimeout:12000});
test.setTimeout(180000);

test('React starts the real ReAct job and exports the same report',async({page,request})=>{
  test.skip(process.env.ISO_ISOLATED_TEST!=='1'||!/^iso_acceptance_[a-f0-9]{12}$/.test(process.env.ISO_ISOLATED_DBNAME||''));
  await page.goto(remediation?`/#view=scope56&control=${control}&assessment=${assessment}`:'/');
  await page.getByLabel('Tên đăng nhập').fill(process.env.INITIAL_ADMIN_USERNAME);
  await page.getByLabel('Mật khẩu').fill(process.env.INITIAL_ADMIN_PASSWORD);
  await page.getByRole('button',{name:/đăng nhập hệ thống/i}).click();
  await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
  const base=`/api/assessments/${assessment}/remediation`;
  let baselineId,headers;
  if(remediation){
    const login=await request.post('/api/auth/login',{data:{username:process.env.INITIAL_ADMIN_USERNAME,password:process.env.INITIAL_ADMIN_PASSWORD}});
    expect(login.ok()).toBe(true);
    headers={Authorization:`Bearer ${(await login.json()).access_token}`};
    const context=await request.put(base+'/context',{headers,data:{
      expected_version:0,name:'ABC Lab',sector:'Dịch vụ phần mềm quy mô nhỏ giả lập',
      isms_scope:'Lab cô lập, một đích Linux và ứng dụng mẫu iso-demo-inventory.',
      locations:'Linux lab',departments:'Vận hành lab',assets_systems:'iso-demo-inventory',
      obligations:'Phạm vi minh họa',risks:'Phiên bản ứng dụng mẫu',contact:'Vai trò thử nghiệm',
    }});
    expect(context.ok(),await context.text()).toBe(true);
    await page.goto(`/#view=scope56&control=${control}&assessment=${assessment}`);
    await page.getByText('Tư vấn & khắc phục · từ phát hiện đến xác minh',{exact:true}).click();
    await page.getByRole('combobox',{name:'Môi trường thu nguồn đầu',exact:true}).selectOption('linux_lab');
    const measured=page.waitForResponse(r=>r.url().endsWith(base+'/software-lab/baseline')&&r.request().method()==='POST');
    await page.getByRole('button',{name:'Thu phiên bản ứng dụng mẫu từ lab',exact:true}).click();
    const response=await measured;
    expect(response.status(),await response.text()).toBe(201);
    const measuredSource=await response.json();
    baselineId=measuredSource.evidence_id;
    expect(measuredSource.software_target.environment_id).toBe(assessment+':linux_lab');
  }
  const started=performance.now();
  await page.goto(`/#view=scope56&control=${control}&assessment=${assessment}`);
  const claimed=page.waitForResponse(r=>r.request().method()==='POST'&&r.url().endsWith(`/controls/${control}/run?evidence_only=true`));
  await page.getByRole('button',{name:/Agent đánh giá hồ sơ đã thu/}).click();
  const {job_id}=await (await claimed).json();
  expect(job_id).toMatch(/^[a-f0-9-]{36}$/);
  const section=page.getByRole('region',{name:'Lượt Agent vừa chạy'});
  const open=section.getByRole('button',{name:'Mở báo cáo lượt này'});
  await expect(open).toBeVisible({timeout:110000});
  const exportStarted=performance.now();
  await open.click();
  await expect(section).toContainText('Chưa đủ bằng chứng');
  const [download]=await Promise.all([
    page.waitForEvent('download'),section.getByRole('button',{name:'Tải báo cáo lượt JSON'}).click(),
  ]);
  const report=JSON.parse(await readFile(await download.path(),'utf8'));
  expect(report.job_id).toBe(job_id);
  expect(report.assessment_id).toBe(assessment);
  expect(report.control_id).toBe(control);
  const reads=report.audit_trail.filter(line=>line.startsWith('REACT OBSERVE ')).map(line=>JSON.parse(line.slice(14)));
  const sources=reads.flatMap(row=>row.sources||[]);
  const receipt={job_id,report,reads,collect_seconds:reads.reduce((sum,row)=>sum+row.elapsed_seconds,0),
    graph_seconds:Number(report.audit_trail.find(line=>line.startsWith('GRAPH_ELAPSED_SECONDS '))?.split(' ')[1]),
    export_seconds:(performance.now()-exportStarted)/1000,demo_seconds:(performance.now()-started)/1000};
  await writeFile(join(process.env.ISO_ISOLATED_DIRECTORY,packageLab?'a819-react-ui-report.json':'a88-react-ui-report.json'),JSON.stringify(receipt,null,2));
  const steps=section.getByRole('region',{name:'Các bước thu bằng chứng'});
  const toolRows=steps.locator('li[data-tool]');
  await expect(toolRows).toHaveCount(reads.length);
  const resultLabels={new_sources:'Có nguồn mới',no_new_sources:'Không có nguồn mới',
    tool_error:'Lỗi khi đọc nguồn'};
  for(const [index,row] of reads.entries()){
    const line=toolRows.nth(index);
    await expect(line).toHaveAttribute('data-tool',row.tool);
    await expect(line.locator('time')).toHaveAttribute('datetime',row.observed_at);
    await expect(line).toContainText(resultLabels[row.status]);
    for(const id of row.evidence_ids)await expect(line).toContainText(id);
  }
  if(packageLab)await expect(steps).toContainText('Đo phiên bản gói base-files · A.8.19');
  const resumes=report.audit_trail.filter(line=>line.startsWith('REACT RESUME '))
    .map(line=>JSON.parse(line.slice('REACT RESUME '.length)));
  const resumed=resumes.some(row=>row.event==='started');
  if(resumed){
    await expect(steps).toContainText('VERIFY · Quay lại thu bằng chứng');
    await expect(steps).toContainText('VERIFY vẫn kết luận chưa đủ bằng chứng.');
  }
  await section.screenshot({path:join(process.env.ISO_ISOLATED_DIRECTORY,'evidence-steps.png')});
  expect(report.rationale).not.toMatch(/chậm hơn 7 ngày/i);
  if(!packageLab){
    const criteria=report.criterion_report;
    expect(criteria.rubric_version).toBe('a88-collab-rubric-v1');
    expect(criteria.asset_id).toMatch(/^08b11382ce92/);
    expect(criteria.criteria.map(row=>[row.criterion_id,row.conclusion,row.gate])).toEqual([
      ['periodic_vulnerability_scan','Insufficient Evidence','rubric_direct'],
      ['os_patch_verification','Insufficient Evidence','rubric_direct'],
    ]);
    for(const [index,label] of ['Quét lỗ hổng định kỳ','Xác minh bản vá hệ điều hành'].entries()){
      const panel=section.getByRole('article',{name:label});
      const row=criteria.criteria[index];
      await expect(panel).toContainText('Chưa đủ bằng chứng');
      await expect(panel).toContainText(row.rationale);
      await expect(panel).toContainText(row.missing_evidence[0]);
      for(const id of row.evidence_ids)await expect(panel).toContainText(id);
    }
  }
  for(const source of sources){
    expect(hash(source.content)).toBe(source.sha256_hash);
    expect(report.evidence_ids).toContain(source.evidence_id);
    const raw=JSON.parse(source.content);
    expect(raw.asset_id).toMatch(/^08b11382ce92/);
    expect(Date.parse(raw.observed_at)).toBeGreaterThan(0);
  }
  if(!packageLab&&(resumed||remediation)){
    expect(sources.length).toBeGreaterThanOrEqual(1);
    expect(sources.length).toBeLessThanOrEqual(2);
    if(remediation){
      // One indexed bucket can contain both historical inventory and baseline.
      // Assert budget and actual coverage, not a fixed model-selected tool order.
      expect(reads).toHaveLength(3);
      const stored=reads.filter(r=>r.source_kind==='stored_dossier');
      expect(stored.length).toBeGreaterThanOrEqual(1);
      expect(stored.length+sources.length).toBe(3);
      expect(stored.flatMap(r=>r.evidence_ids)).toContain(baselineId);
    }
  }else{
    expect(sources).toHaveLength(packageLab?1:2);
  }
  expect(download.suggestedFilename()).toBe(`iso27001-${job_id}.json`);
  const decisions=report.audit_trail.filter(line=>line.startsWith('REACT DECISION ')).map(line=>JSON.parse(line.slice(15)));
  expect(decisions.filter(row=>row.outcome==='selected').map(row=>row.returned_tool)).toEqual(reads.map(row=>row.tool));
  expect(decisions.every(row=>row.attempt<=2&&(row.outcome!=='selected'||row.allowed_tools.includes(row.returned_tool)))).toBe(true);
  if(packageLab){
    expect(reads.map(row=>row.tool)).toEqual(['read_configuration','live_a819_package']);
    expect(report.audit_trail).toContain('A819 PACKAGE CRITERION Compliant');
    expect(report.evidence_ids.some(id=>id.startsWith('WEB-'))).toBe(true);
    expect(JSON.parse(sources[0].content)).toMatchObject({
      assessment_id:assessment, package:'base-files', installed_version:'12.4+deb12u15',
      catalog_version:'a819-package-admission-lab-v1',
    });
  }
  if(!packageLab&&!remediation){
    const legacy=JSON.parse(await readFile(join(process.cwd(),'../docs/a8-results/a88-react-ui-acceptance-2911.json'),'utf8')).report;
    // Fixture only for the legacy response. The newly created job and download above use the real API.
    await page.route(`**/api/jobs/${job_id}/report`,route=>route.fulfill({
      json:{...legacy,job_id,assessment_id:assessment},
    }));
    await page.reload();
    await open.click();
    await expect(section).toContainText('Lượt này lưu kết luận cấp control.');
    await expect(section).toContainText(legacy.rationale);
    await expect(section.getByRole('article',{name:'Quét lỗ hổng định kỳ'})).toHaveCount(0);
    await page.unrouteAll();
    const withoutTrace={...legacy};
    delete withoutTrace.audit_trail;
    await page.route(`**/api/jobs/${job_id}/report`,route=>route.fulfill({
      json:{...withoutTrace,job_id,assessment_id:assessment},
    }));
    await page.reload();
    await open.click();
    await expect(section).toContainText(legacy.rationale);
    await expect(steps).toHaveCount(0);
    await expect(section.getByText('Nguồn viện dẫn và dấu vết gọi công cụ')).toBeVisible();
  }
  if(remediation){
    const path=base+'/react-runs/'+job_id;
    const before=await request.get(path,{headers});
    expect(before.ok(),await before.text()).toBe(true);
    const proof=(await before.json()).baseline;
    expect(proof).toMatchObject({evidence_id:baselineId,decision:{observed_version:'1.0.0',decision:'PROPOSE_UPDATE'}});
    expect((await request.post(base+'/react-runs/'+randomUUID()+'/finding',{headers})).status()).toBe(404);
    const campaigns=await (await request.get('/api/assessments',{headers})).json();
    const other=campaigns.find(row=>row.assessment_id!==assessment);
    if(other){
      const crossed=await request.post(`/api/assessments/${other.assessment_id}/remediation/react-runs/${job_id}/finding`,{headers});
      expect(crossed.status()).toBe(404);
    }
    const created=page.waitForResponse(r=>r.url().endsWith(path+'/finding')&&r.request().method()==='POST');
    await section.getByRole('button',{name:'Tạo nháp khắc phục từ lượt này'}).click();
    const response=await created;
    expect(response.status(),await response.text()).toBe(201);
    const record=await response.json();
    const findingId=record.record_id;
    const action=record.document.actions[0];
    expect(record.document.react_run.job_id).toBe(job_id);
    expect(action.state).toBe('PENDING_APPROVAL');
    const repeat=await request.post(path+'/finding',{headers});
    expect((await repeat.json()).record_id).toBe(findingId);
    const blocked=await request.post(base+`/findings/${findingId}/actions/${action.action_id}/software-lab`,{headers,data:{
      expected_version:record.version,operation:'replace_disposable_application',platform_target:'linux_lab',
    }});
    expect(blocked.status()).toBe(409);
    await expect(page).toHaveURL(new RegExp('finding='+findingId));
    await page.reload();
    await page.getByRole('link',{name:'Mở lượt ReAct '+job_id}).click();
    await expect(page).toHaveURL(new RegExp('job='+job_id));
    await page.getByRole('button',{name:'Mở báo cáo lượt này'}).click();
    await expect(page.getByRole('button',{name:'Mở phát hiện của lượt này'})).toBeVisible();
    for(const format of ['pdf','xlsx']){
      const exported=await request.get(base+'/report.'+format,{headers});
      expect(exported.ok(),await exported.text()).toBe(true);
      await writeFile(join(process.env.ISO_ISOLATED_DIRECTORY,'a88-react-remediation-draft.'+format),await exported.body());
    }
    let finalState=action.state;
    if(process.env.ISO_DEFENSE_ACCEPTANCE==='1'){
      finalState=await completeDefenseFlow({page,request,base,headers,record,assessment,job_id});
    }
    await writeFile(join(process.env.ISO_ISOLATED_DIRECTORY,'a88-react-remediation-link.json'),JSON.stringify({
      job_id,finding_id:findingId,action_id:action.action_id,baseline_id:baselineId,
      status:finalState,unauthorized_execution_status:blocked.status(),report_receipt:receipt,
    },null,2));
  }
});
