import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
import {readFileSync,readdirSync,existsSync,realpathSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {createHash,randomBytes} from 'node:crypto';
import {emptyPortfolio} from './src/browser/portfolio';
const satellitePaths=['/maps/satellite.html','/maps/satellite.js','/maps/satellite.css'];
function offlineEarthAssets(stamp:ReturnType<typeof createHash>){
  const base=new URL('./public/maps/earth/',import.meta.url);
  const metadata=JSON.parse(readFileSync(new URL('metadata.json',base),'utf8'));
  const images=Object.keys(metadata.files).sort();
  // Never let source/credit URLs or a malformed asset record enter the cache.
  for(const path of images)if(!/^(?:globe\.jpg|\d+\/\d+-\d+\.jpg)$/.test(path))throw new Error('Invalid offline Earth asset path: '+path);
  const paths=[...['metadata.json','SHA256SUMS.txt',...images].map(path=>'/maps/earth/'+path),'/licenses/nasa-blue-marble.json'];
  // Hash the bytes as well as metadata: replacing a tile must update the worker.
  for(const path of paths)stamp.update(path).update(readFileSync(new URL('./public'+path,import.meta.url)));
  return paths;
}
export default defineConfig(({mode,command})=>{
  const showcase=mode==='showcase',browser=true,nonce=command==='serve'?randomBytes(18).toString('base64'):undefined;
  // Match Vite's resolved HTML entry even through a cross-drive Windows junction.
  return {root:realpathSync(new URL('.',import.meta.url)),
    resolve:{conditions:['onnxruntime-web-use-extern-wasm','module','browser','development|production']},html:{cspNonce:nonce},define:{'import.meta.env.VITE_APP_RUNTIME':JSON.stringify(browser?'browser':'desktop'),'import.meta.env.VITE_PUBLIC_SHOWCASE':JSON.stringify(showcase?'true':'false')},plugins:[react(),tailwindcss(),...(browser?[{
    name:'browser-local-assets',
    configureServer(server:any){server.middlewares.use((req:any,res:any,next:any)=>{const path=(req.url||'').split('?')[0],rules=JSON.parse(readFileSync(fileURLToPath(new URL('../edgeone.json',import.meta.url)),'utf8')).headers;for(const rule of rules)if(rule.source.endsWith('*')?path.startsWith(rule.source.slice(0,-1)):path===rule.source)for(const h of rule.headers)res.setHeader(h.key,h.key==='Content-Security-Policy'?h.value.replace("script-src 'self'",`script-src 'self' 'nonce-${nonce}'`).replace("connect-src 'self' blob: wss:",`connect-src 'self' blob: wss: ws://127.0.0.1:9000 ws://localhost:9000 ws://127.0.0.1:${server.config.server.port} ws://localhost:${server.config.server.port}`):h.value);if(showcase&&/^\/portfolio\/(manifest\.json|images\/[a-zA-Z0-9-]{1,100}\.jpg)$/.test(path)){const file=fileURLToPath(new URL('./dist-showcase'+path,import.meta.url));res.setHeader('Cache-Control','no-store');res.setHeader('Content-Type',path.endsWith('.json')?'application/json':'image/jpeg');if(existsSync(file))res.end(readFileSync(file));else if(path.endsWith('/manifest.json'))res.end(JSON.stringify(emptyPortfolio));else{res.statusCode=404;res.end();}return;}if(showcase&&(/^\/(?:en\/)?(?:about|lumina)\/(?:index\.html)?$/.test(path)||/^\/en\/$/.test(path)||/^\/assets\/[\w.-]+\.(?:css|js|mjs|wasm|ttf|woff2?)$/.test(path)||['/robots.txt','/sitemap.xml','/site-notes.js'].includes(path))){const file=fileURLToPath(new URL('./dist-showcase'+path+(path.endsWith('/')?'index.html':''),import.meta.url));if(existsSync(file)){res.setHeader('Content-Type',path.endsWith('/')||path.endsWith('.html')?'text/html; charset=utf-8':path.endsWith('.css')?'text/css':/\.m?js$/.test(path)?'text/javascript':path.endsWith('.wasm')?'application/wasm':path.endsWith('.xml')?'application/xml':path.endsWith('.txt')?'text/plain':'application/octet-stream');res.end(readFileSync(file));return;}}if(satellitePaths.includes(path)){res.end(readFileSync(fileURLToPath(new URL('./public'+path,import.meta.url))));return;}const name=path.replace('/raw-1.6.0/','');if(path.startsWith('/raw-1.6.0/')&&['index.js','worker.js','libraw.js','libraw.wasm'].includes(name)){res.setHeader('Content-Type',name.endsWith('.wasm')?'application/wasm':'text/javascript');res.end(readFileSync(fileURLToPath(new URL('./node_modules/libraw-wasm/dist/'+name,import.meta.url))));return;}next();});},
    generateBundle:{order:'post',handler(_options:any,bundle:Record<string,any>){
      const stamp=createHash('sha256'),earthPaths=offlineEarthAssets(stamp);
      if(showcase)this.emitFile({type:'asset',fileName:'portfolio/manifest.json',source:JSON.stringify(emptyPortfolio)});
      const hosting=JSON.parse(readFileSync(fileURLToPath(new URL('../edgeone.json',import.meta.url)),'utf8'));
      // Static hosts may default .mjs to octet-stream. Pin exact emitted paths;
      // a prefix rule would also catch the neighboring WASM binary.
      for(const file of Object.keys(bundle))if(/\.(mjs|wasm)$/.test(file))hosting.headers.push({source:'/'+file,headers:[{key:'Content-Type',value:file.endsWith('.mjs')?'text/javascript; charset=utf-8':'application/wasm'}]});
      this.emitFile({type:'asset',fileName:'edgeone.json',source:JSON.stringify(hosting,null,2)});
      for(const name of ['index.html','windows.html','public/theme-init.js','public/manifest.webmanifest','public/icon-192.png','public/icon-512.png','public/site-notes.js','public/site-glass.css','public/site-glass.js','scripts/public-pages.mjs','src/browser/public-profile.ts',...satellitePaths.map(path=>'public'+path)])stamp.update(readFileSync(fileURLToPath(new URL('./'+name,import.meta.url))));
      for(const folder of ['signatures','brand_logos']){const base=fileURLToPath(new URL('../assets/'+folder+'/',import.meta.url));for(const file of readdirSync(base)){const source=readFileSync(base+file);stamp.update(folder+'/'+file).update(source);this.emitFile({type:'asset',fileName:'local-assets/'+folder+'/'+file,source});}}
      for(const name of ['index.js','worker.js','libraw.js','libraw.wasm']){const source=readFileSync(fileURLToPath(new URL('./node_modules/libraw-wasm/dist/'+name,import.meta.url)));stamp.update(source);this.emitFile({type:'asset',fileName:'raw-1.6.0/'+name,source});}
      const localWorker=readFileSync(fileURLToPath(new URL('./public/local-file-worker.js',import.meta.url)),'utf8');
      const assets=Object.keys(bundle).filter(file=>/\.(js|mjs|css|wasm)$/.test(file)&&!file.startsWith('raw-')),version=stamp.update(localWorker).update(assets.join('\n')).update(JSON.stringify(hosting)).digest('hex').slice(0,12),precache=['/theme-init.js','/',...satellitePaths,...earthPaths,...(showcase?['/en/','/about/','/en/about/','/lumina/','/en/lumina/','/site-notes.js']:[]),'/windows.html','/local-file-worker.js','/maps/land-110m.json','/site-glass.css','/site-glass.js','/manifest.webmanifest','/icon-192.png','/icon-512.png',...assets.map(file=>'/'+file)];
      this.emitFile({type:'asset',fileName:'sw.js',source:`${localWorker}
const CACHE='photo-browser-${version}',FILES=${JSON.stringify(precache)};
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting?.())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('photo-browser-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method==='GET'&&u.origin===location.origin&&u.pathname.startsWith('/_pc-file/')){e.respondWith(localFile(e));return;}if(r.method!=='GET'||u.origin!==location.origin||(u.pathname.startsWith('/api/')||u.pathname.startsWith('/portfolio/')))return;e.respondWith((async()=>{const cached=await caches.match(r);if(r.mode!=='navigate'&&cached&&/^\\/assets\\/[^/]+-[^/]+\\.(?:js|mjs|css|wasm)$/.test(u.pathname))return cached;try{const response=await fetch(r);if(response.ok&&(FILES.includes(u.pathname)||u.pathname.startsWith('/local-assets/')||u.pathname.startsWith('/raw-1.6.0/'))){const c=await caches.open(CACHE);await c.put(r,response.clone());}return response;}catch{return cached||(r.mode==='navigate'?await caches.match('/'):null)||Response.error();}})());});`});
    }}
  }]:[])],server:{host:'127.0.0.1',port:browser?5175:5173,strictPort:true},build:{outDir:showcase?'dist-showcase':'dist-web',rollupOptions:{input:{main:fileURLToPath(new URL('./index.html',import.meta.url)),windows:fileURLToPath(new URL('./windows.html',import.meta.url))},output:{minifyInternalExports:false}}}};
});
