import {test,expect} from './fixtures/native-runtime.mjs';
import {synthetic} from './fixtures/workspace.mjs';

const job=(change={})=>({id:'polish-job',kind:'import',status:'completed',total:3,processed:3,success:3,skipped:0,failed:0,current:'',errors:[],results:[],...change});
async function gallery(page,options={}){
  const fixture=await synthetic(page,options);
  if(options.job)await page.route('**/api/library/scan**',route=>route.fulfill({json:{job:options.job,paths:[]}}));
  await page.goto('/?page=photos');await expect(page.locator('.photo-card').first()).toBeVisible();return fixture;
}

test('photographs start near the top and the toolbar keeps its distance',async({page})=>{
  await page.setViewportSize({width:1440,height:900});await gallery(page,{theme:'dark'});
  const card=await page.locator('.photo-card').first().boundingBox(),toolbar=await page.locator('.library-toolbar').boundingBox();
  expect(card.y).toBeLessThan(320);expect(card.y-toolbar.y-toolbar.height).toBeGreaterThanOrEqual(8);
});

test('narrow navigation and header controls never overlap',async({page})=>{
  for(const lang of ['zh','en']){
    await gallery(page,{theme:'dark',lang,width:390});
    const boxes=await page.locator('.workspace-subnav button:visible').evaluateAll(nodes=>nodes.map(node=>{const r=node.getBoundingClientRect();return [r.left,r.right,node.scrollWidth-node.clientWidth];}));
    boxes.forEach((box,index)=>{expect(box[2]).toBeLessThanOrEqual(1);if(index)expect(box[0]).toBeGreaterThanOrEqual(boxes[index-1][1]-.5);});
    for(const width of await page.locator('.topbar-actions .icon svg').evaluateAll(nodes=>nodes.map(node=>node.getBoundingClientRect().width)))expect(width).toBeGreaterThanOrEqual(15);
    await page.unrouteAll({behavior:'ignoreErrors'});
  }
});

test('a running job sends no blank notification and never prompts by itself',async({page})=>{
  await page.addInitScript(()=>{window.sent=[];window.asked=0;window.Notification=class{static permission='granted';static requestPermission(){window.asked++;return Promise.resolve('granted');}constructor(title,options){window.sent.push([title,options?.body]);}};});
  await gallery(page,{job:job({status:'running',processed:1})});
  await expect(page.locator('.job-panel')).toBeVisible();
  expect(await page.evaluate(()=>[window.sent.filter(item=>!item[0]),window.asked])).toEqual([[],0]);
});

test('clean jobs leave by themselves and stay dismissed; failures wait',async({page})=>{
  await gallery(page,{job:job()});
  const panel=page.locator('.job-panel');await expect(panel).toBeVisible();await page.mouse.move(5,400);
  await expect(panel).toHaveCount(0,{timeout:9000});
  await page.reload();await expect(page.locator('.photo-card').first()).toBeVisible();await expect(panel).toHaveCount(0);
  await page.route('**/api/library/scan**',route=>route.fulfill({json:{job:job({id:'failed-job',failed:1}),paths:[]}}));
  await page.reload();await expect(panel).toBeVisible();await page.waitForTimeout(7000);await expect(panel).toBeVisible();
});

test('selection actions float with the count first and removal last',async({page})=>{
  await page.setViewportSize({width:1440,height:900});await gallery(page,{theme:'light'});
  await page.locator('.photo-card .photo-image').first().click();
  const island=page.getByRole('toolbar',{name:'已选照片操作'});await expect(island).toBeVisible();
  await expect(island).toHaveCSS('position','fixed');await expect(island.locator(':scope>*').first()).toHaveText('已选 1');
  await expect(island.locator(':scope>*').last()).toHaveText('移出图库');
  const box=await island.boundingBox();expect(box.y+box.height).toBeLessThanOrEqual(await page.evaluate(()=>innerHeight));
  await island.getByRole('button',{name:'清空选择'}).click();await expect(island).toHaveCount(0);
});

test('settings open on everyday options and the index reaches backup',async({page})=>{
  await page.setViewportSize({width:1440,height:900});await page.addInitScript(()=>{localStorage.setItem('onboarded','1');localStorage.setItem('lang','zh');});
  await page.goto('/?page=settings');
  await expect(page.locator('.settings-group>h2')).toHaveText(['常规','图库与存储','AI 与扩展','快捷键','备份与迁移']);
  await expect(page.locator('.settings-card').first()).toContainText('界面语言');
  await page.getByRole('navigation',{name:'设置分区'}).getByRole('button',{name:'备份与迁移'}).click();
  await expect(page.locator('#settings-backup')).toBeFocused();await expect(page.locator('#settings-backup>h2')).toBeInViewport();
});

test('analysis code loads only with the statistics page and faint text stays readable',async({page})=>{
  const requests=[];page.on('request',request=>requests.push(request.url()));
  for(const theme of ['dark','light']){
    await gallery(page,{theme});
    const ratios=await page.evaluate(()=>{
      const root=getComputedStyle(document.documentElement),rgb=name=>{const c=document.createElement('canvas').getContext('2d');c.fillStyle=root.getPropertyValue(name).trim();return c.fillStyle.match(/\w\w/g).map(v=>parseInt(v,16)/255);};
      const light=name=>{const [r,g,b]=rgb(name).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);return .2126*r+.7152*g+.0722*b;};
      return ['--bg','--surface-1','--surface-2'].map(bg=>{const a=light('--text-3'),b=light(bg);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05);});
    });
    for(const ratio of ratios)expect(ratio).toBeGreaterThanOrEqual(4.5);
    await page.unrouteAll({behavior:'ignoreErrors'});
  }
  expect(requests.filter(url=>url.includes('AnalysisPages')&&url.endsWith('.js'))).toEqual([]);
  await page.goto('/?page=stats');await expect(page.locator('.analysis-range')).toBeVisible();
  expect((await page.locator('.analysis-range').boundingBox()).height).toBeLessThan(40);
  expect(requests.some(url=>url.includes('AnalysisPages'))).toBe(true);
});

test('the full navigation fits its capsule in both languages',async({page})=>{
  for(const [lang,width] of [['en',1090],['en',1200],['en',1440],['zh',1090]]){
    await gallery(page,{theme:'light',lang});await page.setViewportSize({width,height:900});
    const nav=page.locator('.workspace-subnav');await expect(nav.getByRole('button',{name:lang==='en'?'Darkroom':'光影暗房',exact:true})).toBeVisible();
    const box=await nav.boundingBox(),last=await nav.locator('.workspace-more-trigger').boundingBox();
    expect(box.x).toBeGreaterThanOrEqual(0);expect(last.x+last.width).toBeLessThanOrEqual(box.x+box.width);
    await page.unrouteAll({behavior:'ignoreErrors'});
  }
});
