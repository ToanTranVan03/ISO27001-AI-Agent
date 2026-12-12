import {test,expect} from '@playwright/test';
import {readFile,readdir,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined});

test('source-bound physical entry and Docker restore remediation loops',async({page,request})=>{
 test.setTimeout(900000);expect(process.env.ISO_ISOLATED_TEST).toBe('1');
 const out=process.env.ISO_ARTIFACT_DIRECTORY,python=process.env.ISO_PYTHON_EXE,results=[];
 const command=(module,args)=>execFileSync(python,['-X','utf8','-m',module,...args],{cwd:'..'});
 await page.goto('/');await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
 await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
 const token=await page.evaluate(()=>sessionStorage.getItem('iso_team_token')),headers={Authorization:'Bearer '+token};
 const call=async(method,url,data,auth=headers.Authorization)=>{
  const response=await request.fetch(url,{method,headers:{Authorization:auth},data});expect(response.ok(),await response.text()).toBe(true);return response.json();
 };
 for(const [index,cid] of ['A.7.2','A.8.13'].entries()){
  const client=await call('POST','/api/clients',{name:'DỮ LIỆU THỬ · nguồn '+index,sector:'Lab',contact:'Synthetic operator',data_classification:'synthetic_development',campaign:{name:'Source loop '+index,isms_scope:'Synthetic scoped source verification, not operational company evidence'}});
  const aid=client.campaign.assessment_id,scope=`/api/assessments/${aid}/enterprise/scope56`,path=`/api/assessments/${aid}/remediation`,root=join(out,cid);
  const getControl=async()=> (await call('GET',scope)).controls.find(c=>c.control_id===cid);
  const fixture=phase=>cid==='A.7.2'?command('scripts.physical_entry_fixtures',['--root',root,'--assessment',aid,'--phase',phase]):command('scripts.a813_source_lab',[phase==='before'?'begin':'repair','--folder',root,'--assessment',aid]);
  let dockerCreated=false;
  try{
   fixture('before');dockerCreated=cid==='A.8.13';
   const upload=async phase=>{
    await page.goto(`/?operational=${aid}#view=scope56&assessment=${aid}&control=${cid}`);
    for(const file of await readdir(join(root,phase))){
     await page.getByLabel('Xuất xứ / đơn vị cung cấp').fill('DỮ LIỆU THỬ · '+(cid==='A.8.13'?'Docker network none, same backup/container':'CSV mô phỏng quyền và nhật ký, không thao tác cửa vật lý'));
     await page.getByLabel('Chọn bản gốc bằng chứng').setInputFiles(join(root,phase,file));
     await page.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();await expect(page.getByText('Đã lưu nguồn mới',{exact:true})).toBeVisible();
    }
   };
   const evaluate=async()=>{
    const pending=page.waitForResponse(r=>r.request().method()==='POST'&&r.url().includes('/controls/'+cid+'/run'));
    await page.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();
    const job=await(await pending).json();await expect.poll(async()=> (await call('GET','/api/jobs/'+job.job_id)).status,{timeout:180000}).toBe('SUCCEEDED');
    return call('GET','/api/jobs/'+job.job_id+'/report');
   };
   await upload('before');const before=await evaluate();expect(before.conclusion).toBe('Partially Compliant');
   const initial=await getControl(),actors={};
   for(const role of ['operator','verifier']){
    const username='source_'+index+'_'+role,password=process.env.ISO_ASSESSOR_PASSWORD;
    const person=await call('POST',`/api/clients/${client.client_id}/campaigns/${aid}/members`,{username,password,display_name:'DỮ LIỆU THỬ · '+role,role});
    const login=await request.post('/api/auth/login',{data:{username,password}});expect(login.ok()).toBe(true);actors[role]={id:person.user_id,token:'Bearer '+(await login.json()).access_token};
   }
   let record=await call('POST',path+'/findings',{control_id:cid,criterion_index:1,expected_review_token:initial.review_token,description:'DỮ LIỆU THỬ: đối chiếu nguồn trước cho thấy sai khác cần xử lý trong lab.',location:cid==='A.7.2'?'SITE-A / SERVER-A':JSON.parse(await readFile(join(root,'state.json'),'utf8')).asset_id,root_cause:'Nguồn thử đã ghi sai khác; giữ nguyên bản gốc để đối chiếu.'});
   const rid=record.record_id,baseline=structuredClone(record.document.baseline);
   record=await call('POST',path+`/findings/${rid}/actions`,{expected_version:record.version,title:'Xử lý sai khác đúng hồ sơ nguồn thử '+cid,steps:cid==='A.7.2'?'Thu hồi quyền ngoài phạm vi trong CSV thử và lập nhật ký kiểm tra lại mới. Không thay đổi cửa vật lý.':'Khôi phục lại /trial/backup sang /trial/restored trên chính container thử đã tạo; đọc hash sau.',acceptance:'Thu bằng chứng mới cùng đích, đối chiếu độc lập và chuyển người xác minh thử.',department:'Lab owner',resources:'Disposable sandbox and synthetic roles',tasks:['Thực hiện đúng phạm vi thử đã duyệt','Thu nguồn mới và chuyển xác minh']});
   const act=record.document.actions.at(-1).action_id;
   const event=async(command,data={},role)=>{record=await call('POST',path+`/findings/${rid}/actions/${act}/events`,{command,expected_version:record.version,note:'DỮ LIỆU THỬ: vai trò thử xử lý đúng tài sản và giữ nguồn trước; không xác nhận vận hành.',...data},role?actors[role].token:headers.Authorization);};
   await event('approve',{assignee:actors.operator.id,due_date:'2099-12-31'});await event('start',{},'operator');
   fixture('after');await upload('after');const after=await evaluate();expect(after.conclusion).toBe('Compliant');
   const current=await getControl(),fresh=current.evidence.filter(e=>!initial.evidence.some(x=>x.evidence_id===e.evidence_id));
   for(const task of record.document.actions.at(-1).tasks)await event('task',{task_id:task.task_id,done:true},'operator');
   for(const source of fresh.filter(e=>e.source.endsWith('.csv')||e.source.endsWith('.txt')))await event('attach',{evidence_id:source.evidence_id},'operator');
   await event('submit',{},'operator');const submitted=structuredClone(record),ids=current.evidence.map(e=>e.evidence_id);
   const review=await call('POST',scope+'/reviews',{control_id:cid,review_token:current.review_token,conclusion:'Compliant',rationale:'DỮ LIỆU THỬ: nguồn mới đúng đích và phạm vi phép kiểm đã khớp, chỉ xác minh trên hồ sơ/lab thử.',evidence_ids:ids,criteria_reviews:current.pass_criteria.map((_,i)=>({criterion_index:i,verdict:'met',rationale:cid==='A.7.2'?'Đối chiếu nhật ký đúng thẻ và danh mục quyền của vùng thử.':'Tệp bản sao khớp seal; biên nhận khôi phục cùng mã/tài sản và hash bytes sau khớp.',evidence_ids:ids}))},actors.verifier.token);
   await event('verify',{outcome:'accepted'},'verifier');await event('close',{},'verifier');expect(record.document.baseline).toEqual(baseline);
   await call('POST',scope+'/decisions',{control_id:cid,applicable:true,reason:'DỮ LIỆU THỬ: có tài sản thuộc phạm vi phép kiểm lab.',treatment:'Theo dõi hồ sơ mới trên đúng tài sản và giữ phạm vi lab, chưa thay hồ sơ vận hành.'});
   await page.goto(`/?operational=${aid}#view=scope56&assessment=${aid}&control=${cid}&job=${after.job_id}`);await page.reload();
   await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();await expect(page.getByRole('region',{name:'Kết quả đối chiếu hồ sơ có cấu trúc'})).toBeVisible();
   const reportPath=join(out,cid+'-after-report.json');await writeFile(reportPath,JSON.stringify(after,null,2));
   for(const [ext,label] of [['pdf','PDF'],['xlsx','Excel']]){const pending=page.waitForEvent('download');await page.getByRole('button',{name:'Tải báo cáo '+label,exact:true}).click();await(await pending).saveAs(reportPath.replace('.json','.'+ext));}
   command('scripts.check_training_exports',[reportPath]);
   await page.getByText('Quản lý nguồn, tiêu chí và hồ sơ bàn giao',{exact:true}).click();const pending=page.waitForEvent('download');await page.getByRole('button',{name:'Xuất SoA JSON',exact:true}).click();const soaPath=join(out,cid+'-source-soa.json');await(await pending).saveAs(soaPath);
   const soa=JSON.parse(await readFile(soaPath,'utf8')),row=soa.entries.find(r=>r.control_id===cid);expect(row.human_review_current).toBe(true);expect(row.human_review.reviewed_by).toBe(actors.verifier.id);expect(row.applicability_recorded_by).not.toBe(actors.verifier.id);
   await writeFile(join(out,cid+'-source-loop-proof.json'),JSON.stringify({synthetic:true,assessment_id:aid,before,after,baseline,submitted,record,review,soa,actors:Object.fromEntries(Object.entries(actors).map(([r,a])=>[r,a.id]))},null,2));
   results.push({control_id:cid,assessment_id:aid,job_id:after.job_id,evaluation_id:after.evaluation_id,evidence_id:after.evidence_ids[0],before:before.conclusion,after:after.conclusion,record_id:rid,state:record.document.actions.at(-1).state,route:`/#view=scope56&assessment=${aid}&control=${cid}&job=${after.job_id}`});
  }finally{if(dockerCreated)command('scripts.a813_source_lab',['finish','--folder',root]);}
 }
 await writeFile(join(out,'record-matrix-56.json'),JSON.stringify({assessment_id:results[0].assessment_id,exercised_controls:2,results,synthetic:true},null,2));
});
