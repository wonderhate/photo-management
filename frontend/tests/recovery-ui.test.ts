import assert from 'node:assert/strict';
import test from 'node:test';
import {buildPathMap,formatMonthlyCost,previewSignature} from '../src/workspace/recovery-helpers.ts';

test('buildPathMap trims valid pairs and rejects half-filled rows',()=>{
  const ok=buildPathMap([{from:' C:/Pictures ',to:' D:/Pictures '},{from:'',to:''}]);
  assert.equal(ok.error,'');
  assert.deepEqual(ok.map,{'C:/Pictures':'D:/Pictures'});

  const bad=buildPathMap([{from:'C:/Pictures',to:''}]);
  assert.ok(bad.error.length>0);
  assert.deepEqual(bad.map,{});
});

test('previewSignature is order-independent for path_map and sensitive to changes',()=>{
  const a=previewSignature('C:/Backups/p1','D:/Data',{b:'2',a:'1'});
  const b=previewSignature(' C:/Backups/p1 ',' D:/Data ',{a:'1',b:'2'});
  const c=previewSignature('C:/Backups/p1','D:/Data',{a:'1',b:'3'});
  assert.equal(a,b);
  assert.notEqual(a,c);
});

test('formatMonthlyCost never guesses price when cost evidence is missing',()=>{
  assert.equal(formatMonthlyCost({estimated_cost:null}),'费用未知（不估算）');
  assert.equal(formatMonthlyCost({estimated_cost:0}),'0（明确零费用）');
  assert.equal(formatMonthlyCost({estimated_cost:0.125}),'0.125');
});
