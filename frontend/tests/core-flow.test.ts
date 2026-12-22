import test from 'node:test';
import assert from 'node:assert/strict';
import {galleryEmptyState,importStep,jobAutoDismiss,jobProgressMeta,jobTerminalOutcome} from '../src/workspace/core-flow.ts';

test('importStep advances cleanly from source selection to submission',()=>{
  assert.equal(importStep({hasSelection:false,submitting:false}),1);
  assert.equal(importStep({hasSelection:true,submitting:false}),2);
  assert.equal(importStep({hasSelection:true,submitting:true}),3);
  assert.equal(importStep({hasSelection:false,submitting:true}),3);
});

test('galleryEmptyState classifies library, favorite, and filtered empty states',()=>{
  assert.equal(galleryEmptyState({hasTemporary:false,hasBase:false,isFavorite:false}),'library-empty');
  assert.equal(galleryEmptyState({hasTemporary:false,hasBase:true,isFavorite:true}),'favorite-empty');
  assert.equal(galleryEmptyState({hasTemporary:true,hasBase:true,isFavorite:true}),'filter-empty');
  assert.equal(galleryEmptyState({hasTemporary:true,hasBase:false,isFavorite:false}),'filter-empty');
  assert.equal(galleryEmptyState({hasTemporary:false,hasBase:true,isFavorite:false}),'filter-empty');
});

test('jobTerminalOutcome marks interrupted as terminal and keeps in-flight statuses open',()=>{
  assert.equal(jobTerminalOutcome('completed'),'completed');
  assert.equal(jobTerminalOutcome('failed'),'failed');
  assert.equal(jobTerminalOutcome('cancelled'),'cancelled');
  assert.equal(jobTerminalOutcome('interrupted'),'interrupted');
  assert.equal(jobTerminalOutcome('running'),null);
  assert.equal(jobTerminalOutcome('queued'),null);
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

  const previews=jobProgressMeta({kind:'import',status:'running',phase:'previews',processed:10,total:10,failed:0,preview_processed:4,preview_total:8});
  assert.equal(previews.percent,50);
  assert.equal(previews.active,true);
  assert.equal(previews.canRetryImport,false);

  const interrupted=jobProgressMeta({kind:'import',status:'interrupted',phase:'indexing',processed:3,total:10,failed:0});
  assert.equal(interrupted.active,false);
  assert.equal(interrupted.canRetryImport,true);
  assert.equal(interrupted.completedImport,false);
  assert.equal(interrupted.percent,30);

  const interruptedScanning=jobProgressMeta({kind:'import',status:'interrupted',phase:'scanning',processed:0,total:0,failed:0});
  assert.equal(interruptedScanning.indeterminate,true);
  assert.equal(interruptedScanning.percent,null);
  assert.equal(interruptedScanning.canRetryImport,true);

  const exportFailed=jobProgressMeta({kind:'export',status:'failed',processed:1,total:2,failed:1});
  assert.equal(exportFailed.canRetryImport,false);
  assert.equal(exportFailed.completedImport,false);
});

test('only clean finished jobs close their own panel',()=>{
  const job={status:'completed',failed:0,results:[]};
  assert.equal(jobAutoDismiss(job),true);assert.equal(jobAutoDismiss({...job,status:'cancelled'}),true);
  assert.equal(jobAutoDismiss({...job,failed:1}),false);assert.equal(jobAutoDismiss({...job,preview_failed:1}),false);
  assert.equal(jobAutoDismiss({...job,results:[{file_name:'a.jpg',url:'/a.jpg'}] as never}),false);
  for(const status of ['running','queued','failed','interrupted'])assert.equal(jobAutoDismiss({...job,status}),false);
});
