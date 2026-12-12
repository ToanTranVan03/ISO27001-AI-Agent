import {test,expect} from '@playwright/test';
import {readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined});

test('sequential real-model control jobs with resumable checkpoint',async({page,request})=>{
 test.setTimeout(1800000);expect(process.env.ISO_ISOLATED_TEST).toBe('1');expect(process.env.ISO_CLEAN_DEMO_MODEL).toBeTruthy();
 const out=process.env.ISO_ARTIFACT_DIRECTORY,python=process.env.ISO_PYTHON_EXE;
 await page.goto('/');await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
 await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
 const token=await page.evaluate(()=>sessionStorage.getItem('iso_team_token')),headers={Authorization:'Bearer '+token};
 const get=async path=>{const r=await request.get(path,{headers});expect(r.ok(),await r.text()).toBe(true);return r.json();};
 const c=await request.post('/api/clients',{headers,data:{name:'DỮ LIỆU THỬ · tuần tự 56 profile',sector:'Lab',contact:'Synthetic operator',data_classification:'synthetic_development',campaign:{name:'Rule-contract batch',isms_scope:'Synthetic rule-contract evidence, not full ISO audit'}}});expect(c.status()).toBe(201);
 const aid=(await c.json()).campaign.assessment_id,base=`/api/assessments/${aid}/enterprise/scope56`,folder=join(out,'batch-input');
 execFileSync(python,['-X','utf8','-m','scripts.control_batch_snapshot','--assessment',aid,'--output',folder],{cwd:'..'});
 const selected=process.env.ISO_RECORD_CONTROLS?.split(',');
 const controls=(await get(base)).controls.filter(c=>!selected||selected.includes(c.control_id));
 for(const control of controls){
  const raw=await readFile(join(folder,control.control_id+'.json'));
  const result=await request.post(base+`/controls/${control.control_id}/sources/upload`,{headers,multipart:{file:{name:'source.json',mimeType:'application/json',buffer:raw},evidence_type:control.expected_evidence_types[0],origin:'DỮ LIỆU THỬ · rule-contract batch'}});
  expect(result.status(),await result.text()).toBe(201);
 }
 const locked=(await get(base)).controls.filter(c=>controls.some(x=>x.control_id===c.control_id)).map(c=>({control_id:c.control_id,sources:c.evidence.filter(e=>!e.is_sample).map(e=>[e.evidence_id,e.sha256_hash]).sort((a,b)=>a[0].localeCompare(b[0]))}));
 const manifestPath=join(out,'batch-manifest.json'),checkpoint=join(out,'batch-checkpoint.json');
 await writeFile(manifestPath,JSON.stringify({synthetic:true,assessment_id:aid,base_url:process.env.UI_BASE_URL,controls:locked},null,2));
 const env={...process.env,ISO_BATCH_TOKEN:token};
 execFileSync(python,['-X','utf8','-m','scripts.run_control_batch','--manifest',manifestPath,'--checkpoint',checkpoint],{cwd:'..',env,timeout:1650000});
 const state=JSON.parse(await readFile(checkpoint,'utf8'));
 const before=await readFile(checkpoint);
 execFileSync(python,['-X','utf8','-m','scripts.run_control_batch','--manifest',manifestPath,'--checkpoint',checkpoint],{cwd:'..',env,timeout:120000});
 const resumed=JSON.parse(await readFile(checkpoint,'utf8'));
 expect(resumed.results).toEqual(state.results);expect(before.length).toBeGreaterThan(0);
 const expected=JSON.parse(await readFile(join(folder,'locked-expected.json'),'utf8')).expected,results=[];
 for(const [cid,r] of Object.entries(state.results)){
  if(r.status!=='SUCCEEDED')continue;
  const report=JSON.parse(await readFile(join(out,r.report),'utf8'));
  expect(createHash('sha256').update(await readFile(join(out,r.report))).digest('hex')).toBe(r.report_sha256);
  results.push({control_id:cid,job_id:report.job_id,assessment_id:aid,evaluation_id:report.evaluation_id,evidence_ids:report.evidence_ids,has_record_report:!!report.control_record_report,conclusion:report.conclusion,matched:report.conclusion===expected[cid],execution_mode:report.execution_mode,source_scope:'supplied rule-contract fields only'});
 }
 expect(results).toHaveLength(controls.length);
 for(const cid of controls.filter(c=>selected||['A.6.2','A.7.2','A.8.28'].includes(c.control_id)).map(c=>c.control_id)){
  const r=results.find(x=>x.control_id===cid);await page.goto(`/?batch=${aid}#view=scope56&assessment=${aid}&control=${cid}&job=${r.job_id}`);
  await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
  await expect(page.getByRole('button',{name:'Tải báo cáo lượt JSON',exact:true})).toBeVisible();
  if(r.has_record_report)await expect(page.getByRole('region',{name:'Kết quả đối chiếu hồ sơ có cấu trúc'})).toBeVisible();
  await page.reload();await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
 }
 await writeFile(join(out,'record-matrix-56.json'),JSON.stringify({assessment_id:aid,exercised_controls:results.length,results,synthetic:true,scope:'Qwen tool selection + deterministic rule-contract smoke, not raw domain coverage'},null,2));
});
