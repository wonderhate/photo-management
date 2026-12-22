import {test} from 'node:test';
import assert from 'node:assert/strict';
import {pageFromURL,pageTitle,documentTitleForPage,NAV_GROUPS,primaryNavIds} from '../src/routes.ts';
import type {Page} from '../src/routes.ts';
test('navigation survives refresh and rejects unknown pages',()=>{
  assert.equal(pageFromURL('/',''),'home');
  assert.equal(pageFromURL('/','?lang=en'),'home');
  for(const page of ['home','photos','albums','smart','stats','reports','settings','ai-studio','watercolor'] as const)assert.equal(pageFromURL('/',`?page=${page}`),page);
  assert.equal(pageFromURL('/photos',''),'photos');
  assert.equal(pageFromURL('/ai-studio',''),'ai-studio');
  assert.equal(pageFromURL('/watercolor',''),'watercolor');
  assert.equal(pageFromURL('/compare','?ids=a,b'),'compare');
  assert.equal(pageFromURL('/watermark/workshop','?draft=123'),'watermark');
  assert.equal(pageFromURL('/watermark/gallery',''),'watermark-gallery');
  assert.equal(pageFromURL('/collage/gallery',''),'collage-gallery');
  assert.equal(pageFromURL('/collage',''),'collage-gallery');
  assert.equal(pageFromURL('/','?page=collage-gallery'),'collage-gallery');
  assert.equal(pageFromURL('/','?page=unknown'),'home');
  for(const tool of ['darkroom','analyze','raw','edit']){
    assert.equal(pageFromURL('/tools/'+tool,''),'darkroom');
    assert.equal(pageFromURL('/',`?page=${tool}`),'darkroom');
  }
});
test('S2 information architecture nav order, D7a/D7b placement and narrow overflow rules',()=>{
  const wide=primaryNavIds('wide'),medium=primaryNavIds('medium'),narrow=primaryNavIds('narrow');
  assert.deepEqual(wide,['photos','favorite','timeline','albums','tools','watermark-gallery','watercolor','ai-studio']);
  assert.equal(wide.length,8);
  assert.ok(wide.includes('favorite')&&wide.includes('timeline'),'D7a=B retains favorite and timeline in primary nav');
  assert.ok(wide.includes('watercolor')&&wide.includes('ai-studio'),'D7b=B keeps watercolor and AI Studio as independent primary entries');
  assert.deepEqual(medium,['photos','favorite','timeline','albums','tools','ai-studio']);
  assert.deepEqual(narrow,['photos','favorite','albums','ai-studio']);
  for(const list of [wide,medium,narrow]){
    assert.ok(!list.includes('settings'),'Settings must not occupy primary nav');
    assert.ok(!list.includes('recovery'),'Recovery must not occupy primary nav');
  }
  const photosGroup=NAV_GROUPS.find(g=>g.id==='photos');
  assert.ok(photosGroup&&photosGroup.ids.indexOf('photos')<photosGroup.ids.indexOf('favorite')&&photosGroup.ids.indexOf('favorite')<photosGroup.ids.indexOf('timeline'));
  const prefsGroup=NAV_GROUPS.find(g=>g.id==='preferences');
  assert.deepEqual(prefsGroup?.ids,['settings']);
});
test('all pages expose consistent localized page titles and document titles',()=>{
  const allPages:Page[]=['ai-studio','home','locations','videos','photos','albums','smart','stats','reports','watermark','watermark-gallery','watercolor','timeline','compare','faces','settings','tools','darkroom','collage-gallery'];
  for(const page of allPages){
    const zh=pageTitle(page,'zh'),en=pageTitle(page,'en');
    assert.ok(zh.length>0,`zh title missing for ${page}`);
    assert.ok(en.length>0,`en title missing for ${page}`);
    assert.ok(!/[\u3400-\u9fff]/u.test(en),`Chinese leaked into en title for ${page}: ${en}`);
    const docZh=documentTitleForPage(page,'zh'),docEn=documentTitleForPage(page,'en');
    assert.ok(docZh.includes('光影集'));
    assert.ok(docEn.includes('Lumina')&&!/[\u3400-\u9fff]/u.test(docEn));
    if(page!=='home'){
      assert.ok(docZh.startsWith(zh));
      assert.ok(docEn.startsWith(en));
    }
  }
  assert.equal(pageTitle('photos','zh',{favorite:true}),'我的收藏');
  assert.equal(pageTitle('photos','en',{favorite:true}),'Favorites');
  assert.equal(documentTitleForPage('photos','zh',{favorite:true}),'我的收藏 · 光影集');
  assert.equal(documentTitleForPage('photos','en',{favorite:true}),'Favorites · Lumina');
});
