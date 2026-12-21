import test from 'node:test';
import assert from 'node:assert/strict';
import {galleryEmptyState,importStep,jobProgressMeta} from '../src/workspace/core-flow.ts';

test('importStep advances cleanly from source selection to submission',()=>{
  assert.equal(importStep({hasSelection:false,busy:false}),1);
  assert.equal(importStep({hasSelection:true,busy:false}),2);
  assert.equal(importStep({hasSelection:true,busy:true}),3);
  assert.equal(importStep({hasSelection:false,busy:true}),3);
});

test('galleryEmptyState classifies library, favorite, and filtered empty states',()=>{
  assert.equal(galleryEmptyState({hasTemporary:false,hasBase:false,isFavorite:false}),'library-empty');
  assert.equal(galleryEmptyState({hasTemporary:false,hasBase:true,isFavorite:true}),'favorite-empty');
  assert.equal(galleryEmptyState({hasTemporary:true,hasBase:true,isFavorite:true}),'filter-empty');
  assert.equal(galleryEmptyState({hasTemporary:true,hasBase:false,isFavorite:false}),'filter-empty');
  assert.equal(galleryEmptyState({hasTemporary:false,hasBase:true,isFavorite:false}),'filter-empty');
});

test('jobProgressMeta computes percent, retryability, and completion',()=>{
  const running=jobProgressMeta({kind:'import',status:'running',phase:'indexing',processed:6,total:10,failed:0});
  assert.equal(running.percent,60);
  assert.equal(running.active,true);
  assert.equal(running.canRetryImport,false);
  assert.equal(running.completedImport,false);

  const scanning=jobProgressMeta({kind:'import',status:'running',phase:'scanning',processed:0,total:0,failed:0});
  assert.equal(scanning.indeterminate,true);
  assert.equal(scanning.percent,null);

  const failed=jobProgressMeta({kind:'import',status:'failed',phase:'indexing',processed:3,total:10,failed:7});
  assert.equal(failed.active,false);
  assert.equal(failed.canRetryImport,true);
  assert.equal(failed.completedImport,false);

  const partial=jobProgressMeta({kind:'import',status:'completed',phase:'previews',processed:10,total:10,failed:2,preview_processed:8,preview_total:8});
  assert.equal(partial.percent,100);
  assert.equal(partial.canRetryImport,true);
  assert.equal(partial.completedImport,true);

  const exportFailed=jobProgressMeta({kind:'export',status:'failed',processed:1,total:2,failed:1});
  assert.equal(exportFailed.canRetryImport,false);
  assert.equal(exportFailed.completedImport,false);
});
