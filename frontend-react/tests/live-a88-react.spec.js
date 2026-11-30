import {test,expect} from '@playwright/test';
import {createHash} from 'node:crypto';
import {readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {performance} from 'node:perf_hooks';

const packageLab=process.env.ISO_A819_REACT_LIVE_READS==='1';
const control=packageLab?'A.8.19':'A.8.8';
const assessment=packageLab?'c84866ac-69b2-46ba-8859-b86789b81901':'781f9732-aab8-46ec-9399-d2f51d201d9e';
const hash=content=>createHash('sha256').update(content).digest('hex');
test.use({baseURL:process.env.UI_BASE_URL,channel:'msedge',headless:true,actionTimeout:12000});
test.setTimeout(180000);

test('React starts the real ReAct job and exports the same report',async({page})=>{
  test.skip(process.env.ISO_ISOLATED_TEST!=='1'||!/^iso_acceptance_[a-f0-9]{12}$/.test(process.env.ISO_ISOLATED_DBNAME||''));
  await page.goto('/');
  await page.getByLabel('Tên đăng nhập').fill(process.env.INITIAL_ADMIN_USERNAME);
  await page.getByLabel('Mật khẩu').fill(process.env.INITIAL_ADMIN_PASSWORD);
  await page.getByRole('button',{name:/đăng nhập hệ thống/i}).click();
  await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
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
  expect(report.rationale).not.toMatch(/chậm hơn 7 ngày/i);
  const reads=report.audit_trail.filter(line=>line.startsWith('REACT OBSERVE ')).map(line=>JSON.parse(line.slice(14)));
  const sources=reads.flatMap(row=>row.sources||[]);
  for(const source of sources){
    expect(hash(source.content)).toBe(source.sha256_hash);
    expect(report.evidence_ids).toContain(source.evidence_id);
    const raw=JSON.parse(source.content);
    expect(raw.asset_id).toMatch(/^08b11382ce92/);
    expect(Date.parse(raw.observed_at)).toBeGreaterThan(0);
  }
  const receipt={job_id,report,reads,collect_seconds:reads.reduce((sum,row)=>sum+row.elapsed_seconds,0),
    graph_seconds:Number(report.audit_trail.find(line=>line.startsWith('GRAPH_ELAPSED_SECONDS '))?.split(' ')[1]),
    export_seconds:(performance.now()-exportStarted)/1000,demo_seconds:(performance.now()-started)/1000};
  await writeFile(join(process.env.ISO_ISOLATED_DIRECTORY,packageLab?'a819-react-ui-report.json':'a88-react-ui-report.json'),JSON.stringify(receipt,null,2));
  expect(sources).toHaveLength(packageLab?1:2);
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
});
