import {test} from 'node:test';
import assert from 'node:assert/strict';
import {nativeDemoURL,validateDemoSession} from '../src/browser/native-demo.ts';

const valid = {
  schema_version: 1,
  session_id: 'a'.repeat(32),
  synthetic_assets: [{name: 'lumina-generated-demo.png', sha256: 'b'.repeat(64), illustration: true, url: `/api/demo/sessions/${'a'.repeat(32)}/assets/lumina-generated-demo.png`}],
  steps: ['adjust', 'watermark', 'export'],
  exports: {mode: 'download', directory: 'exports'},
  dispose: {method: 'DELETE', url: `/api/demo/sessions/${'a'.repeat(32)}`},
  proxy_base: `/api/demo/proxy/${'a'.repeat(32)}`,
};

test('demo session response requires the complete isolated workspace contract', () => {
  assert.equal(validateDemoSession(valid).proxy_base, valid.proxy_base);
  for (const broken of [
    {...valid, session_id: '../outside'},
    {...valid, proxy_base: 'https://remote.example/api'},
    {...valid, proxy_base: `/api/demo/proxy/${'c'.repeat(32)}`},
    {...valid, steps: ['adjust']},
    {...valid, exports: {mode: 'upload', directory: 'exports'}},
    {...valid, synthetic_assets: [{...valid.synthetic_assets[0], sha256: 'bad'}]},
  ]) assert.throws(() => validateDemoSession(broken), /demo session/);
});

test('native API URLs stay same-origin under their registered demo proxy', () => {
  const base = valid.proxy_base;
  assert.equal(nativeDemoURL(base, '/api/photos/p1/thumbnail'), `${base}/photos/p1/thumbnail`);
  assert.equal(nativeDemoURL(base, '/api/exports/a.png?pc_session=child'), `${base}/exports/a.png?pc_session=child`);
  assert.equal(nativeDemoURL(base, 'https://remote.example/a.png'), 'https://remote.example/a.png');
  assert.throws(() => nativeDemoURL('https://remote.example/proxy', '/api/photos'));
});
