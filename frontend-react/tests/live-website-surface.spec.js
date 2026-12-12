import {test,expect} from '@playwright/test';
import {writeFile} from 'node:fs/promises';
import {join} from 'node:path';
test.use({baseURL:process.env.UI_BASE_URL,channel:process.env.ISO_PLAYWRIGHT_CHANNEL||undefined});
test('navigation, current status counts and responsive header use real campaign data',async({page,request})=>{
 test.setTimeout(180000);expect(process.env.ISO_ISOLATED_TEST).toBe('1');
 await page.goto('/');await page.getByLabel('Tên đăng nhập',{exact:true}).fill(process.env.INITIAL_ADMIN_USERNAME);await page.getByLabel('Mật khẩu',{exact:true}).fill(process.env.INITIAL_ADMIN_PASSWORD);await page.getByRole('button',{name:'ĐĂNG NHẬP HỆ THỐNG'}).click();
 await expect(page.getByRole('heading',{name:'Tổng quan đánh giá tuân thủ',exact:true})).toBeVisible();
 const token=await page.evaluate(()=>sessionStorage.getItem('iso_team_token')),aid=await page.evaluate(()=>sessionStorage.getItem('iso_team_assessment'));
 const r=await request.get(`/api/assessments/${aid}/enterprise/scope56`,{headers:{Authorization:'Bearer '+token}});expect(r.ok()).toBe(true);const scope=await r.json();
 const statistics=page.getByRole('list',{name:'Thống kê kết luận hiện hành'});await expect(statistics).toBeVisible();
 const counts=await statistics.getByRole('button').allTextContents();expect(counts.map(s=>Number(s.split(':').at(-1))).reduce((a,b)=>a+b)).toBe(scope.controls.length);
 await page.locator('.assessment-overview').getByLabel('Tìm control theo mã hoặc tên',{exact:true}).fill('A.8.19');await expect(page.locator('.control-tile')).toHaveCount(1);await page.locator('.assessment-overview').getByLabel('Tìm control theo mã hoặc tên',{exact:true}).fill('no-matching-control');await expect(page.locator('.control-tile')).toHaveCount(0);await page.locator('.assessment-overview').getByLabel('Tìm control theo mã hoặc tên',{exact:true}).fill('');
 const viewports=[];
 for(const width of [390,768,1366]){
  await page.setViewportSize({width,height:900});await page.evaluate(()=>window.scrollTo(0,0));await page.waitForTimeout(250);
  const dimensions=await page.evaluate(()=>({header:document.querySelector('[data-app-header]').getBoundingClientRect().bottom,content:document.querySelector('main')?.getBoundingClientRect().top,scroll:document.documentElement.scrollWidth,width:innerWidth}));
  await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,`overflow-${width}.json`),JSON.stringify(await page.evaluate(()=>[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,30).map(e=>({tag:e.tagName,class:e.className,text:e.textContent.slice(0,90),right:e.getBoundingClientRect().right})))));
  await page.screenshot({path:join(process.env.ISO_ARTIFACT_DIRECTORY,`overview-${width}.png`)});expect(dimensions.scroll).toBeLessThanOrEqual(width+1);viewports.push({width,...dimensions});
 }
 const opened=[];await page.setViewportSize({width:1366,height:900});
 for(const control of scope.controls){
  await page.locator('.control-tile').filter({hasText:new RegExp('^'+control.control_id.replaceAll('.','\\.')+'$')}).click();
  await expect.poll(()=>new URLSearchParams(page.url().split('#')[1]).get('control')).toBe(control.control_id);opened.push(control.control_id);
 }
 const inventory=[];
 for(const view of ['scope56','a8','company','dossier']){
  await page.goto('/#view='+view+'&assessment='+aid);await page.waitForTimeout(400);await expect(page.locator('[data-app-header]')).toBeVisible();
  inventory.push({view,buttons:await page.getByRole('button').allTextContents(),headings:await page.getByRole('heading').allTextContents()});
 }
 await writeFile(join(process.env.ISO_ARTIFACT_DIRECTORY,'website-surface.json'),JSON.stringify({assessment_id:aid,counts,viewports,opened,inventory,scope:'56 control links exercised; other buttons inventoried, not proof every button was executed'}));
});
