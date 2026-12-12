import {expect} from '@playwright/test';
import {join} from 'node:path';
import {writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';

// Independent synthetic actors; this adds missing records, never completes a real course.
export async function repairTraining({page,request,headers,aid,clientId,before,out,seed=101}){
 const base=`/api/assessments/${aid}`,path=base+'/remediation',scope=base+'/enterprise/scope56';
 const call=async(method,url,data,token=headers.Authorization)=>{
  const response=await request.fetch(url,{method,headers:{Authorization:token},data});
  expect(response.ok(),await response.text()).toBe(true);return response.json();
 };
 const getControl=async()=> (await call('GET',scope)).controls.find(c=>c.control_id==='A.6.3');
 const actors={};
 for(const role of ['operator','verifier']){
  const username='training_'+role+'_'+aid.slice(0,8),password=process.env.ISO_ASSESSOR_PASSWORD;
  const person=await call('POST',`/api/clients/${clientId}/campaigns/${aid}/members`,{username,password,display_name:'DỮ LIỆU THỬ · '+role,role});
  const login=await request.post('/api/auth/login',{data:{username,password}});expect(login.ok()).toBe(true);
  actors[role]={id:person.user_id,token:'Bearer '+(await login.json()).access_token};
 }
 const initial=await getControl();
 let record=await call('POST',path+'/findings',{control_id:'A.6.3',criterion_index:0,expected_review_token:initial.review_token,
  description:'DỮ LIỆU THỬ: thiếu ba hồ sơ đào tạo đúng kỳ trong danh sách 50 nhân viên.',location:'ABC / 2026-Q4',root_cause:'Thiếu chứng từ, chưa kết luận người học chưa hoàn thành.'});
 const baseline=structuredClone(record.document.baseline),rid=record.record_id;
 record=await call('POST',path+`/findings/${rid}/actions`,{expected_version:record.version,title:'Bổ sung ba chứng từ đào tạo còn thiếu',
  steps:'Người vận hành thử bổ sung đúng ba hồ sơ đã có trong bộ dữ liệu tổng hợp; chạy lại Agent và chuyển xác minh.',
  acceptance:'Đối chiếu đủ 50 mã nhân viên trên cùng kỳ; không suy ra hành vi người thật.',department:'Lab training',resources:'Synthetic CSV records',tasks:['Bổ sung ba hồ sơ đúng kỳ','Đọc lại kết quả và chuyển xác minh']});
 const act=record.document.actions.at(-1).action_id;
 const event=async(command,data={},role)=>{record=await call('POST',path+`/findings/${rid}/actions/${act}/events`,
  {command,expected_version:record.version,note:'DỮ LIỆU THỬ: vai trò thử thực hiện trong DB cô lập, không phải xác nhận chuyên gia.',...data},role?actors[role].token:headers.Authorization);};
 await event('approve',{assignee:actors.operator.id,due_date:'2099-12-31'});await event('start',{},'operator');
 const folder=join(out,'source-repair');
 execFileSync(process.env.ISO_PYTHON_EXE,['-X','utf8','-m','scripts.training_source_fixtures','--case','repair','--assessment',aid,'--output',folder,'--seed',String(seed)],{cwd:'..'});
 await page.goto(`/#view=scope56&assessment=${aid}&control=A.6.3`);await page.reload();
 await page.getByLabel('Xuất xứ / đơn vị cung cấp').fill('DỮ LIỆU THỬ · bổ sung chứng từ, không hoàn thành khóa học thay người học');
 await page.getByLabel('Chọn bản gốc bằng chứng').setInputFiles(join(folder,'details.csv'));
 await page.getByRole('button',{name:'Lưu nguồn và bản gốc',exact:true}).click();
 await expect(page.getByText('Đã lưu nguồn mới',{exact:true})).toBeVisible();
 const current=await getControl(),fresh=current.evidence.filter(e=>!initial.evidence.some(old=>old.evidence_id===e.evidence_id));expect(fresh).toHaveLength(1);
 const pending=page.waitForResponse(r=>r.request().method()==='POST'&&r.url().includes('/controls/A.6.3/run'));
 await page.getByRole('button',{name:'Agent đánh giá hồ sơ đã thu (không dùng preset)',exact:true}).click();
 const job=await(await pending).json();await expect.poll(async()=> (await call('GET','/api/jobs/'+job.job_id)).status,{timeout:180000}).toBe('SUCCEEDED');
 const after=await call('GET','/api/jobs/'+job.job_id+'/report');expect(after.control_record_report.counts.Compliant).toBe(50);
 const awarenessAvailable=after.control_record_report.protocol==='training-awareness-source-join-v2'&&after.control_record_report.criteria.length===2&&after.control_record_report.criteria.every(c=>c.conclusion==='Compliant');
 const wholeConclusion=awarenessAvailable?'Compliant':'Insufficient Evidence';
 await event('task',{task_id:record.document.actions.at(-1).tasks[0].task_id,done:true},'operator');
 await event('task',{task_id:record.document.actions.at(-1).tasks[1].task_id,done:true},'operator');
 await event('attach',{evidence_id:fresh[0].evidence_id},'operator');await event('submit',{},'operator');
 const submitted=structuredClone(record),reviewControl=await getControl(),ids=reviewControl.evidence.map(e=>e.evidence_id);
 const review=await call('POST',scope+'/reviews',{control_id:'A.6.3',review_token:reviewControl.review_token,conclusion:wholeConclusion,
  rationale:awarenessAvailable?'DỮ LIỆU THỬ: đủ hồ sơ50 người cùng bộ đề và bài làm gốc; chỉ thẩm định hồ sơ mô phỏng, không phải chuyên gia AC06.':'DỮ LIỆU THỬ: đã đối chiếu đủ chứng từ50 người; chưa có bài kiểm tra nhận thức gốc để xác nhận toàn control.',evidence_ids:ids,
  criteria_reviews:reviewControl.pass_criteria.map((_,i)=>({criterion_index:i,verdict:i===0||awarenessAvailable?'met':'unknown',rationale:i===0?'Đã liên kết47 hồ sơ trước với ba chứng từ mới đúng người/kỳ.':awarenessAvailable?'Đã đọc bộ đề DOCX và bài làm CSV đúng người/kỳ, không thay kiểm ngữ nghĩa chuyên gia.':'Chưa có nội dung bài kiểm tra và câu trả lời gốc của người học.',evidence_ids:i===0||awarenessAvailable?ids:[]}))},actors.verifier.token);
 await event('verify',{outcome:'accepted'},'verifier');await event('close',{},'verifier');
 expect(record.document.baseline).toEqual(baseline);expect(record.document.actions.at(-1).state).toBe('CLOSED');
 await call('POST',scope+'/decisions',{control_id:'A.6.3',applicable:true,reason:'DỮ LIỆU THỬ: có nhân sự thuộc phạm vi chính sách đào tạo.',treatment:awarenessAvailable?'Đủ chứng từ và bài làm trong hồ sơ thử; giữ giới hạn mô phỏng.':'Chứng từ đủ50 người; giữ thiếu bằng chứng bài kiểm tra nhận thức.',treatment_owner:'Synthetic admin role',treatment_due:'2099-12-31',verification_plan:awarenessAvailable?'Người phụ trách xác thực hồ sơ thật trước khi áp dụng ngoài lab.':'Thu bài kiểm tra gốc trước khi kết luận toàn control.'});
 const finalScope=await call('GET',scope);expect(finalScope.soa.approval).toBe('DRAFT_NOT_APPROVED');
 await writeFile(join(out,'training-source-repair-proof.json'),JSON.stringify({synthetic:true,assessment_id:aid,before,after,baseline,submitted,record,review,scope:finalScope,actors:Object.fromEntries(Object.entries(actors).map(([r,a])=>[r,a.id]))},null,2));
 await page.goto(`/#view=scope56&assessment=${aid}&control=A.6.3&job=${job.job_id}`);await page.reload();
 await page.getByRole('button',{name:'Mở báo cáo lượt này',exact:true}).click();
 await expect(page.getByText('Đối chiếu từng nhân viên · 50',{exact:true})).toBeVisible();
 return {job_id:job.job_id,record_id:rid,criterion:0,state:'CLOSED',whole_control_review:wholeConclusion};
}
