/* Main React app, separate synthetic actors, real HTTP and disposable PostgreSQL. */
const {createRequire}=require('node:module');
const path=require('node:path'),fs=require('node:fs/promises'),assert=require('node:assert/strict');
const requireFrontend=createRequire(path.resolve(__dirname,'../frontend-react/package.json'));
const {chromium}=requireFrontend('@playwright/test');
async function main(){
 const url=process.env.ISO_AC11_TRIAL_URL,aid=process.env.ISO_AC11_TRIAL_ASSESSMENT;
 const users=JSON.parse(process.env.ISO_AC11_TRIAL_USERS),out=process.env.ISO_AC11_TRIAL_OUTPUT;
 const browser=await chromium.launch({channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined,headless:process.env.ISO_AC11_TRIAL_HEADED!=='1'});
 const pages={},tokens={},base=url+`/api/assessments/${aid}/ac11`;
 try{
  for(const [role,credential] of Object.entries(users)){
   const page=await browser.newPage({viewport:{width:1440,height:1080}});pages[role]=page;
   await page.goto(url+`/#view=scope56&assessment=${aid}`);
   await page.getByLabel('Tên đăng nhập',{exact:true}).fill(credential.username);
   await page.getByLabel('Mật khẩu',{exact:true}).fill(credential.password);
   await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG',exact:true}).click();
   const panel=page.locator('#ac11-workspace');await panel.waitFor();
   await panel.locator('summary').first().click();
   tokens[role]=await page.evaluate(()=>sessionStorage.getItem('iso_team_token'));
  }
  async function call(role,suffix='',body){
   const r=await fetch(base+suffix,{method:body?'POST':'GET',headers:{Authorization:'Bearer '+tokens[role],'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});
   const value=await r.json();assert.ok(r.ok,JSON.stringify({status:r.status,value}));return value;
  }
  async function refresh(role){const page=pages[role];await page.reload();const panel=page.locator('#ac11-workspace');await panel.waitFor();await panel.locator('summary').first().click();return panel;}
  if(process.env.ISO_AC11_TRIAL_CASES){
   const cases=JSON.parse(process.env.ISO_AC11_TRIAL_CASES),matrix=[];
   for(const c of cases){
    const record=()=>pages.operator.locator(`[data-ac11-id="${c.id}"]`);
    async function act(role,operation,label){
     const panel=await refresh(role);await panel.getByLabel('Nhận xét AC11',{exact:true}).fill('DỮ LIỆU THỬ: rà lỗi có kiểm soát, không có VM thật.');
     const response=pages[role].waitForResponse(r=>r.url().endsWith(`/plans/${c.id}/${operation}`)&&r.request().method()==='POST');
     await panel.locator(`[data-ac11-id="${c.id}"]`).getByRole('button',{name:label,exact:true}).click();
     const r=await response;assert.ok(r.ok(),await r.text());return r.json();
    }
    let doc=(await call('operator')).records.find(d=>d.id===c.id);
    const body={expected_version:doc.version,plan_hash:doc.plan_hash,note:'Thử gate bị chặn'};
    if(['missing_approval','expired'].includes(c.fault)){
     await refresh('operator');assert.equal(await record().getByRole('button',{name:'Thực thi qua transport giả',exact:true}).isDisabled(),true);
     const r=await fetch(base+`/plans/${c.id}/execute`,{method:'POST',headers:{Authorization:'Bearer '+tokens.operator,'Content-Type':'application/json'},body:JSON.stringify(body)});
     assert.equal(r.status,409);
    }else{
     doc=await act('operator','execute','Thực thi qua transport giả');
     if(['measurement_failure','recovery_failure'].includes(c.fault))doc=await act('operator','measure','Đọc lại độc lập');
     if(c.fault==='recovery_failure')doc=await act('approver','recover','Phục hồi thử đã duyệt');
     if(c.fault==='duplicate')assert.deepEqual(await call('operator',`/plans/${c.id}/execute`,body),doc);
    }
    doc=(await call('operator')).records.find(d=>d.id===c.id);assert.equal(doc.state,c.expected);
    await refresh('operator');await record().getByRole('heading').waitFor();
    assert.match(await record().innerText(),/Bước tiếp theo:/);
    await record().screenshot({path:path.join(out,`case-${c.fault}.png`)});
    matrix.push({id:c.id,fault:c.fault,state:doc.state,passed:true,actual_lab_execution:doc.actual_lab_execution,
      apply_calls:doc.transport_snapshot.calls?.filter(x=>x==='apply').length||0,
      trace_operations:doc.transport_trace.map(e=>e.operation)});
   }
   await fs.writeFile(path.join(out,'error-matrix.json'),JSON.stringify(matrix,null,2));
   return;
  }
  const operator=(await call('operator')).user_id;
  let panel=pages.proposer.locator('#ac11-workspace');
  await panel.getByLabel('Người thực hiện AC11',{exact:true}).selectOption(operator);
  await panel.getByRole('button',{name:'Đọc nguồn thử và đề xuất kế hoạch AC11',exact:true}).click();
  await panel.locator('[data-ac11-id]').waitFor();
  let doc=(await call('proposer')).records[0];const id=doc.id;
  let unauthorized=0;
  for(const [suffix,method,body] of [['','GET'],['/plans','POST',{operator,request_key:'unauthorized-123'}],[`/plans/${id}/execute`,'POST',{expected_version:doc.version,plan_hash:doc.plan_hash}],[`/plans/${id}/report.json`,'GET']]){
   const response=await fetch(base+suffix,{method,headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});
   assert.equal(response.status,401);unauthorized++;
  }
  const cross=await fetch(base.replace(aid,'00000000-0000-4000-8000-000000000001'),{headers:{Authorization:'Bearer '+tokens.operator}});
  assert.equal(cross.status,403);
  async function command(role,operation,label){
   const panel=await refresh(role);await panel.getByLabel('Nhận xét AC11',{exact:true}).fill('DỮ LIỆU THỬ: đã rà đúng đích, kế hoạch và nguồn độc lập.');
   const response=pages[role].waitForResponse(r=>r.url().endsWith('/'+operation)&&r.request().method()==='POST');
   await panel.getByRole('button',{name:label,exact:true}).click();const r=await response;
   assert.ok(r.ok(),await r.text());return r.json();
  }
  doc=await command('approver','approve','Duyệt kế hoạch thử');assert.equal(doc.state,'APPROVED');
  const body={expected_version:doc.version,plan_hash:doc.plan_hash,note:'Thử yêu cầu đồng thời'};
  const pair=await Promise.all([call('operator',`/plans/${id}/execute`,body),call('operator',`/plans/${id}/execute`,body)]);
  assert.deepEqual(pair[0],pair[1]);doc=pair[0];assert.equal(doc.state,'WAITING_VERIFICATION');
  assert.equal(doc.history.filter(e=>e.event==='EXECUTE').length,1);
  doc=await command('operator','measure','Đọc lại độc lập');assert.equal(doc.state,'AWAITING_VERIFICATION');assert.equal(doc.measurement.met,true);
  doc=await command('verifier','verify','Xác minh thử theo vai trò');assert.equal(doc.state,'VERIFIED');
  await refresh('verifier');await pages.verifier.screenshot({path:path.join(out,'verified.png'),fullPage:true});
  doc=await command('approver','recover','Phục hồi thử đã duyệt');assert.equal(doc.state,'ROLLED_BACK');
  panel=await refresh('approver');
  for(const ext of ['json','pdf','xlsx']){
   const pending=pages.approver.waitForEvent('download');
   await panel.getByRole('button',{name:'Tải AC11 '+ext.toUpperCase(),exact:true}).click();
   const download=await pending;await download.saveAs(path.join(out,'report.'+ext));
  }
  assert.deepEqual(JSON.parse(await fs.readFile(path.join(out,'report.json'),'utf8')),doc);
  await pages.approver.screenshot({path:path.join(out,'restored.png'),fullPage:true});
  await fs.writeFile(path.join(out,'browser-result.json'),JSON.stringify({passed:true,id,actual_lab_execution:false,
    concurrent_requests_same_result:true,execution_events:1,unauthenticated_routes_blocked:unauthorized,cross_campaign_blocked:true,
    state:doc.state,before:900,target:300,restored:doc.mock_current.seconds},null,2));
 }finally{await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
