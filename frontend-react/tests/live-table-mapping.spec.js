import {test,expect} from '@playwright/test';
import {readdir,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined,actionTimeout:20000});

test('source header review: unconfirmed, confirmed and conflicting raw records',async({page,request})=>{
 test.setTimeout(360000);expect(process.env.ISO_ISOLATED_TEST).toBe('1');const out=process.env.ISO_ARTIFACT_DIRECTORY,results=[];
 const cases=[['unreviewed','Insufficient Evidence'],['reviewed','Compliant'],['conflicting','Insufficient Evidence']];
 await writeFile(join(out,'mapping-locked-reference.json'),JSON.stringify({cases,scope:'Synthetic record expectations locked before jobs; not expert labels'}));
 await page.goto('/');await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
 await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
 const token=await page.evaluate(()=>sessionStorage.getItem('iso_team_token')),headers={Authorization:'Bearer '+token};
 const get=async path=>{const r=await request.get(path,{headers});expect(r.ok(),await r.text()).toBe(true);return r.json();};
 for(const [name,expected] of cases){
  const r=await request.post('/api/clients',{headers,data:{name:'NOVA37 SYNTHETIC '+name,sector:'Lab',contact:'Synthetic reviewer',data_classification:'synthetic_development',campaign:{name:'Header review '+name,isms_scope:'Synthetic source interpretation, not expert grading'}}});expect(r.status(),await r.text()).toBe(201);
  const client=await r.json(),aid=client.campaign.assessment_id,folder=join(out,'nova-'+name);
  execFileSync(process.env.ISO_PYTHON_EXE,['-m','scripts.atypical_source_fixtures','--assessment',aid,'--output',folder],{cwd:'..'});
  if(name==='conflicting')execFileSync(process.env.ISO_PYTHON_EXE,['-c',"import csv,sys;from pathlib import Path;p=Path(sys.argv[1]);rows=list(csv.reader(p.open(encoding='utf8')));from evidence_collectors.table_mapping import normalize;header=next(r for r in rows if 'status' in [normalize(v) for v in r]);target=next(r.copy() for r in reversed(rows) if len(r)==len(header));target[[normalize(v) for v in header].index('status')]='not_completed';rows.append(target);f=p.open('w',encoding='utf8',newline='');csv.writer(f).writerows(rows);f.close()",join(folder,'courses.csv')],{cwd:'..'});
  await page.goto('/?mapping='+aid+'#view=scope56&assessment='+aid+'&control=A.6.3');
  let sourceId;
  for(const file of await readdir(folder)){
   await page.getByLabel('Xuất xứ / đơn vị cung cấp').fill('MÔ PHỎNG · NOVA37 new layout');await page.getByLabel('Chọn bản gốc bằng chứng').setInputFiles(join(folder,file));
   if(file.endsWith('.xlsx')&&name!=='unreviewed'){
    const pending=page.waitForResponse(r=>r.url().endsWith('/sources/validate'));await page.getByRole('button',{name:'Kiểm tra trước — chưa lưu',exact:true}).click();const preview=await(await pending).json();
    if(name==='reviewed'){
     const proposed=page.waitForResponse(r=>r.url().endsWith('/sources/suggest-mapping'));await page.getByRole('button',{name:'Qwen đề xuất ánh xạ tiêu đề',exact:true}).click();const proposal=await(await proposed).json();await writeFile(join(out,'mapping-qwen-first-proposal.json'),JSON.stringify(proposal,null,2));
    }
    for(const table of preview.table_preview){
     await page.getByLabel('Dòng tiêu đề '+table.scope,{exact:true}).selectOption(String(table.header_row));
     for(const [column,header] of Object.entries(table.columns))if(header.original==='Employee reference')await page.getByLabel(table.scope+' cột '+column,{exact:true}).selectOption('employee_id');
    }
    await page.getByRole('checkbox',{name:'Tôi xác nhận dòng tiêu đề và ánh xạ trường với bản gốc'}).check();
    await page.getByRole('region',{name:'Rà ánh xạ trường dữ liệu'}).screenshot({path:join(out,name+'-mapping.png')});
   }
   const uploaded=page.waitForResponse(r=>r.url().endsWith('/sources/upload')&&r.request().method()==='POST');await page.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();const upload=await uploaded;expect(upload.status(),await upload.text()).toBe(201);const item=await upload.json();if(file.endsWith('.xlsx'))sourceId=item.evidence_id;
  }
  const pending=page.waitForResponse(r=>r.url().includes('/controls/A.6.3/run')&&r.request().method()==='POST');await page.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();const job=await(await pending).json();
  await expect.poll(async()=>(await get('/api/jobs/'+job.job_id)).status,{timeout:120000}).toBe('SUCCEEDED');const report=await get('/api/jobs/'+job.job_id+'/report');await writeFile(join(out,name+'-report.json'),JSON.stringify(report,null,2));
  expect(report.conclusion).toBe(expected);if(name==='reviewed')expect(report.control_record_report.total_subjects).toBe(37);
  await page.reload();await page.getByRole('button',{name:'Xem văn bản đã đọc · '+sourceId,exact:true}).click();
  const source=await get('/api/assessments/'+aid+'/enterprise/scope56/controls/A.6.3/sources/'+sourceId+'/reading');
  if(name!=='unreviewed'){expect(source.field_mappings.confirmed_by).toBeTruthy();expect(source.field_mappings.tables.length).toBe(2);}
  await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
  for(const [ext,label] of [['pdf','PDF'],['xlsx','Excel']]){const download=page.waitForEvent('download');await page.getByRole('button',{name:'Tải báo cáo '+label,exact:true}).click();await(await download).saveAs(join(out,name+'-report.'+ext));}
  execFileSync(process.env.ISO_PYTHON_EXE,['-m','scripts.check_training_exports',join(out,name+'-report.json')],{cwd:'..'});
  results.push({control_id:'A.6.3',assessment_id:aid,job_id:job.job_id,evaluation_id:report.evaluation_id,evidence_ids:report.evidence_ids,expected,actual:report.conclusion,case:name,mapped:true,matched:report.conclusion===expected});
 }
 await writeFile(join(out,'record-matrix-56.json'),JSON.stringify({assessment_id:results[0].assessment_id,exercised_controls:1,results,synthetic:true}));
});
