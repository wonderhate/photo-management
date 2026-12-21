import {test,expect} from '@playwright/test';
import {copyFileSync,mkdirSync,mkdtempSync,rmSync,writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {deflateSync} from 'node:zlib';

// Generate a valid synthetic 32x32 RGB PNG in memory (never touches real photos).
function makeSyntheticPng(width=32,height=32){
  const crcTable=new Uint32Array(256);
  for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=(c&1)?(0xedb88320^(c>>>1)):(c>>>1);crcTable[n]=c>>>0;}
  const crc32=buf=>{let c=0xffffffff;for(const b of buf)c=crcTable[(c^b)&0xff]^(c>>>8);return (c^0xffffffff)>>>0;};
  const chunk=(type,data)=>{
    const t=Buffer.from(type,'ascii');
    const len=Buffer.alloc(4);len.writeUInt32BE(data.length,0);
    const crc=Buffer.alloc(4);crc.writeUInt32BE(crc32(Buffer.concat([t,data])),0);
    return Buffer.concat([len,t,data,crc]);
  };
  const ihdr=Buffer.alloc(13);
  ihdr.writeUInt32BE(width,0);ihdr.writeUInt32BE(height,4);ihdr[8]=8;ihdr[9]=2;
  const raw=Buffer.alloc((1+width*3)*height);
  for(let y=0;y<height;y++){
    const row=y*(1+width*3);raw[row]=0;
    for(let x=0;x<width;x++){raw[row+1+x*3]=216;raw[row+2+x*3]=188;raw[row+3+x*3]=134;}
  }
  return Buffer.concat([
    Buffer.from([137,80,78,71,13,10,26,10]),
    chunk('IHDR',ihdr),
    chunk('IDAT',deflateSync(raw)),
    chunk('IEND',Buffer.alloc(0)),
  ]);
}
const SYNTHETIC_PNG=makeSyntheticPng(32,32);

const SHOTS_DIR=process.env.RECOVERY_SHOTS_DIR||'';

test('synthetic E2E: backup -> validate -> preview path rewrite -> restore + onboarding wizard entry',async({page,request})=>{
  const work=mkdtempSync(join(tmpdir(),'lumina-recovery-e2e-'));
  const origA=join(work,'orig-a');
  const origB=join(work,'orig-b');
  const backupPkg=join(work,'backup-pkg');
  mkdirSync(origA,{recursive:true});
  mkdirSync(origB,{recursive:true});
  const fileA=join(origA,'synthetic-01.png');
  const fileB=join(origB,'synthetic-01.png');
  writeFileSync(fileA,SYNTHETIC_PNG);
  copyFileSync(fileA,fileB);

  try{
    // 1. Seed isolated synthetic library via backend import API.
    const imp=await request.post('/api/photos/import',{data:{paths:[fileA],recursive:false}});
    expect(imp.ok()).toBeTruthy();
    const job=await imp.json();
    for(let i=0;i<30;i++){
      const st=await (await request.get('/api/jobs/'+job.id)).json();
      if(['completed','failed','cancelled'].includes(st.status)){
        expect(st.status).toBe('completed');
        expect(st.success).toBeGreaterThanOrEqual(1);
        break;
      }
      await page.waitForTimeout(200);
    }

    // 2. Open Settings page with dark theme and onboarded=1.
    await page.addInitScript(()=>{
      localStorage.setItem('onboarded','1');
      localStorage.setItem('theme','dark');
      localStorage.setItem('lang','zh');
    });
    await page.goto('/?page=settings');
    const section=page.locator('#recovery-settings');
    await expect(section).toBeVisible();

    // Verify not in main nav and settings page max-width is 760px.
    const navText=await page.locator('nav').allTextContents();
    expect(navText.join(' ')).not.toContain('备份与恢复');
    const maxWidth=await page.locator('.settings-page').evaluate(el=>getComputedStyle(el).maxWidth);
    expect(maxWidth).toBe('760px');

    // Verify Plan B large-knob switch geometry inside #recovery-settings.
    const thumbSwitch=section.locator('input[type="checkbox"]').first();
    const swBox=await thumbSwitch.boundingBox();
    expect(swBox).not.toBeNull();
    expect(Math.round(swBox.width)).toBe(48);
    expect(Math.round(swBox.height)).toBe(26);

    // 3. Create backup package.
    await section.getByLabel('备份目标文件夹').fill(backupPkg);
    await thumbSwitch.check();
    await section.getByRole('button',{name:'创建备份包'}).click();
    await expect(section.getByText('备份包已创建并校验通过')).toBeVisible();
    await expect(section.getByText('DPAPI 已排除').first()).toBeVisible();

    // 4. Validate backup package.
    await section.getByRole('button',{name:'校验备份包'}).click();
    await expect(section.getByText('备份包校验通过')).toBeVisible();

    // 5. Fill path rewrite mapping (origA -> origB) and run read-only preview.
    const restoreBtn=section.getByRole('button',{name:'正式恢复…'});
    await expect(restoreBtn).toBeDisabled();
    await section.getByLabel('原路径前缀 1').fill(origA);
    await section.getByLabel('新路径前缀 1').fill(origB);
    await section.getByRole('button',{name:'恢复预演（只读）'}).click();
    await expect(section.getByText('恢复预演结果（只读临时库）')).toBeVisible();
    await expect(restoreBtn).toBeEnabled();

    // Capture Dark & Light screenshots if SHOTS_DIR is set.
    if(SHOTS_DIR){
      mkdirSync(SHOTS_DIR,{recursive:true});
      await page.setViewportSize({width:1280,height:1500});
      const toastClose=page.locator('.toast button');
      if(await toastClose.isVisible().catch(()=>false))await toastClose.click();
      await section.scrollIntoViewIfNeeded();
      await page.waitForTimeout(150);
      await section.screenshot({path:join(SHOTS_DIR,'recovery-settings-dark.png')});
      await page.evaluate(()=>{
        localStorage.setItem('theme','light');
        document.documentElement.dataset.theme='light';
      });
      await page.waitForTimeout(150);
      await section.screenshot({path:join(SHOTS_DIR,'recovery-settings-light.png')});
      await page.evaluate(()=>{
        localStorage.setItem('theme','dark');
        document.documentElement.dataset.theme='dark';
      });
      await page.setViewportSize({width:1280,height:720});
    }

    // 6. Formal restore with two-step confirmation & rollback protection notice.
    await restoreBtn.click();
    const confirmBox=section.getByRole('region',{name:'正式恢复二次确认'});
    await expect(confirmBox).toBeVisible();
    await expect(confirmBox.getByText(/回滚快照/)).toBeVisible();
    const confirmBtn=confirmBox.getByRole('button',{name:'确认正式恢复'});
    await expect(confirmBtn).toBeDisabled();
    await confirmBox.locator('input[type="checkbox"]').check();
    await expect(confirmBtn).toBeEnabled();
    await confirmBtn.click();
    await expect(section.getByText('正式恢复已完成')).toBeVisible();

    // 7. Verify database path was rewritten from origA to origB.
    const idsRes=await (await request.get('/api/photos/ids')).json();
    expect(idsRes.ids.length).toBeGreaterThanOrEqual(1);
    const photosRes=await (await request.post('/api/photos/by-ids',{data:{ids:idsRes.ids}})).json();
    const rewritten=photosRes.photos.some(p=>String(p.file_path||'').toLowerCase().includes('orig-b'));
    expect(rewritten).toBeTruthy();

    // 8. Verify Qwen monthly ledger read-only section is visible.
    await expect(section.getByText('3. Qwen 账本月汇总（只读）')).toBeVisible();

    // 9. Verify first-run onboarding wizard "从备份恢复" entry reuses the exact same flow.
    await page.addInitScript(()=>{localStorage.removeItem('onboarded');});
    await page.evaluate(()=>localStorage.removeItem('onboarded'));
    await page.goto('/');
    const wizardBtn=page.getByRole('button',{name:/从备份恢复/});
    await expect(wizardBtn).toBeVisible();
    await wizardBtn.click();
    const modal=page.locator('.modal');
    await expect(modal).toBeVisible();
    await modal.getByLabel('备份包文件夹路径').fill(backupPkg);
    await modal.getByRole('button',{name:'校验备份包'}).click();
    await expect(modal.getByText('备份包校验通过',{exact:true})).toBeVisible();
  }finally{
    rmSync(work,{recursive:true,force:true});
  }
});
