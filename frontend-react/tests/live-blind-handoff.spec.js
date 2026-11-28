import {test,expect} from '@playwright/test';
import {createHash,randomUUID} from 'node:crypto';
import {mkdir,readFile,writeFile} from 'node:fs/promises';
import {join} from 'node:path';

test.use({baseURL:process.env.UI_BASE_URL,channel:'msedge'});

test('sealed four-case handoff stays blind to a real reviewer account',async({request,page})=>{
 test.skip(process.env.ISO_ISOLATED_TEST!=='1'||!/^iso_acceptance_[a-f0-9]{12}$/.test(process.env.ISO_ISOLATED_DBNAME||''),'Disposable acceptance DB only');
 const login=async(username,password)=>{
  const response=await request.post('/api/auth/login',{data:{username,password}});
  expect(response.ok()).toBe(true);
  return (await response.json()).access_token;
 };
 const admin=await login('release_admin',process.env.INITIAL_ADMIN_PASSWORD);
 const call=(method,url,token,data)=>request.fetch(url,{method,headers:{Authorization:'Bearer '+token},data});
 const me=await (await call('GET','/api/auth/me',admin)).json();
 const assessment=(await (await call('GET','/api/assessments',admin)).json())[0].assessment_id;
 const create=await call('POST','/api/team/users',admin,{username:'blind_handoff_test',
  display_name:'SYNTHETIC test reviewer',password:process.env.ISO_ASSESSOR_PASSWORD});
 expect(create.status()).toBe(201);
 const reviewer=await login('blind_handoff_test',process.env.ISO_ASSESSOR_PASSWORD);
 const file=name=>readFile(join(process.env.ISO_A8_HANDOFF_DIR,name),'utf8').then(JSON.parse);
 const [pack,answers]=await Promise.all([file('candidate-blind.json'),file('candidate-llm.json')]);
 const folder=join(process.env.ISO_ISOLATED_DIRECTORY,'a8-study',assessment);
 await mkdir(folder,{recursive:true});
 const caseUrls=[];
 for(const row of pack.cases){
  const rid=randomUUID(),answer=answers.records.find(r=>r.case_id===row.case_id);
  expect(answer.evidence.source_sha256).toBe(row.evidence.source_sha256);
  const report={mode:'llm',transport:'files',rubric_version:'a8-raw-v2',records:[
   {...answer,name:'Management of technical vulnerabilities',criteria_checks:Object.keys(answer.evidence.facts),
    criteria_details:row.rubric,applicable:true,inclusion_reason:'Synthetic lab',owner:'Lab',
    scope_note:'Synthetic lab only',evidence_ids:[answer.evidence.evidence_id]}]};
  report.sha256=createHash('sha256').update(JSON.stringify(report)).digest('hex');
  await writeFile(join(folder,rid+'.json'),JSON.stringify({run_id:rid,assessment_id:assessment,created_by:me.user_id,
   profile:'synthetic candidate',mode:'llm',state:'finished',created_at:new Date().toISOString(),
   review_protocol:'blind-v3-coordinator-only',reviews:[],designer_reference:[],report}));
  const url='/api/assessments/'+assessment+'/a8/runs/'+rid;
  const owner=await (await call('GET',url,admin)).json();
  expect(owner.report.records[0].status).toBe(answer.status);
  const hidden=await (await call('GET',url,reviewer)).json();
  expect(hidden.blind).toBe(true);
  expect(hidden.report).toBeUndefined();
  expect(hidden.designer_reference).toBeUndefined();
  expect(hidden.evidence_pack[0].evidence).toEqual(row.evidence);
  expect(hidden.submitted_controls).toEqual([]);
  caseUrls.push({rid,url,row,hash:report.sha256});
 }
 await page.goto('/#view=a8&control=A.8.8&assessment='+assessment+'&run='+caseUrls[0].rid);
 await page.getByLabel('Tên đăng nhập',{exact:true}).fill('blind_handoff_test');
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.ISO_ASSESSOR_PASSWORD);
 await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
 await expect(page.getByText(/Gói đánh giá mù/)).toBeVisible();
 await expect(page.getByRole('heading',{name:'Kết quả kiểm tra A.8'})).toHaveCount(0);
 for(const [index,{url,row,hash}] of caseUrls.entries()){
  const wrongHash=caseUrls[(index+1)%caseUrls.length].hash;
  const submission={control_id:'A.8.8',expected:'Insufficient Evidence',
   rationale:'SYNTHETIC TEST ONLY — nguồn '+row.evidence.artifacts[0].artifact+
    ' được dùng để kiểm tra bản ghi nộp và ghép theo phiên bản.',
   assistance:'ai_assisted',prior_exposure:'no',quality_warning_acknowledged:true};
  expect((await call('POST',url+'/reviews',reviewer,{...submission,report_sha256:wrongHash})).status()).toBe(409);
  expect((await call('POST',url+'/reviews',reviewer,{...submission,report_sha256:hash})).ok()).toBe(true);
  expect((await call('POST',url+'/reviews',reviewer,{...submission,report_sha256:hash})).status()).toBe(409);
  const after=await (await call('GET',url,admin)).json();
  expect(after.reviews).toHaveLength(1);
  expect(after.reviews[0]).toMatchObject({case_id:row.case_id,report_sha256:hash,
   evidence_sha256:row.evidence.source_sha256,rationale:submission.rationale});
  expect(after.report.records[0].criteria_details).toEqual(row.rubric);
  expect(after.review_analysis.rejected_labels).toBe(0);
  expect(after.review_analysis.complete_independent_reviewers).toEqual([]);
 }
});
