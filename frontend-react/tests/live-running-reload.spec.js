import {test,expect} from '@playwright/test';
import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';

test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined,actionTimeout:15000});

test('refresh during a running assessment preserves its identity and does not start another run',async({page,request})=>{
 expect(process.env.ISO_ISOLATED_TEST).toBe('1');expect(process.env.ISO_QA_RELOAD_RUNNING).toBe('1');
 const old=process.env.ISO_RETRY_OLD_JOB,aid=process.env.ISO_RETRY_ASSESSMENT,starts=[];
 page.on('request',r=>{if(r.method()==='POST'&&r.url().includes('/controls/A.6.1/run'))starts.push(r.url());});
 await page.goto(`/#view=scope56&assessment=${aid}&control=A.6.1&job=${old}`);
 await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);
 await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);
 await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG',exact:true}).click();
 const region=page.getByRole('region',{name:'Lượt Agent vừa chạy',exact:true});
 await expect(region.getByText(old,{exact:true})).toBeVisible();
 const token=await page.evaluate(()=>sessionStorage.getItem('iso_team_token')),headers={Authorization:'Bearer '+token};
 const read=async()=>{const r=await request.get('/api/jobs/'+old,{headers});expect(r.ok()).toBe(true);return r.json();};
 expect((await read()).status).toBe('RUNNING');
 await page.reload();await expect(region.getByText(old,{exact:true})).toBeVisible();
 expect((await read()).status).toBe('RUNNING');expect(starts).toEqual([]);
 expect(new URLSearchParams(page.url().split('#')[1]).get('job')).toBe(old);
 await page.screenshot({path:join(process.env.ISO_ARTIFACT_DIRECTORY,'running-after-reload.png')});
 await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'running-reload.json'),JSON.stringify({
  job_id:old,assessment_id:aid,states:['RUNNING','RUNNING'],new_run_requests:starts.length,
  mode:'MOCK_TEST_ONLY with an intentionally paused disposable evaluator'},null,2));
});
