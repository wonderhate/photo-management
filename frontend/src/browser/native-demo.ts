export type DemoSyntheticAsset = {name:string;sha256:string;illustration:boolean;url:string};
export type DemoSessionContract = {
  schema_version:1;
  session_id:string;
  synthetic_assets:DemoSyntheticAsset[];
  steps:string[];
  exports:{mode:'download';directory:string};
  dispose:{method:'DELETE';url:string};
  proxy_base:string;
};

function record(value:unknown):value is Record<string,unknown>{
  return !!value&&typeof value==='object'&&!Array.isArray(value);
}

export function validateDemoSession(value:unknown):DemoSessionContract{
  const fail=():never=>{throw new Error('Invalid isolated demo session.');};
  if(!record(value))fail();
  const candidate=value as Record<string,unknown>;
  if(candidate.schema_version!==1||typeof candidate.session_id!=='string'||!/^[0-9a-f]{32}$/.test(candidate.session_id))fail();
  const id=(candidate as {session_id:string}).session_id;
  if(candidate.proxy_base!==`/api/demo/proxy/${id}`)fail();
  if(!Array.isArray(candidate.steps)||JSON.stringify(candidate.steps)!==JSON.stringify(['adjust','watermark','export']))fail();
  if(!record(candidate.exports)||candidate.exports.mode!=='download'||candidate.exports.directory!=='exports')fail();
  if(!record(candidate.dispose)||candidate.dispose.method!=='DELETE'||candidate.dispose.url!==`/api/demo/sessions/${id}`)fail();
  if(!Array.isArray(candidate.synthetic_assets)||!candidate.synthetic_assets.length)fail();
  const assets=candidate.synthetic_assets as unknown[];
  for(const asset of assets){
    if(!record(asset)||asset.name!=='lumina-generated-demo.png'||asset.illustration!==true||
       typeof asset.sha256!=='string'||!/^[0-9a-f]{64}$/.test(asset.sha256)||
       asset.url!==`/api/demo/sessions/${id}/assets/${asset.name}`)fail();
  }
  return value as DemoSessionContract;
}

export function nativeDemoURL(base:string,path:string):string{
  if(!/^\/api\/demo\/proxy\/[0-9a-f]{32}$/.test(base))throw new Error('Invalid demo proxy base.');
  if(path===base||path.startsWith(base+'/')||path.startsWith(base+'?'))return path;
  if(!path.startsWith('/api/'))return path;
  if(path.startsWith('/api/demo/proxy/'))return path;
  return base+path.slice(4);
}

type ActiveDemo={id:string;base:string;disposeUrl:string};
let active:ActiveDemo|null=null,binding:{session:string;library:string}|null=null;

export function activeDemoBase():string|null{return active?.base||null;}
export function activeDemoBinding(){return binding;}
export function updateDemoBinding(session:string,library:string){
  if(!active)return;
  if(binding&&(binding.session!==session||binding.library!==library))throw new Error('示例会话已切换，请返回开始页后重试。');
  binding={session,library};
}
export function resolveNativeRequest(url:string):{url:string;demo:boolean}{
  if(!active)return {url,demo:false};
  if(url===active.base||url.startsWith(active.base+'/')||url.startsWith(active.base+'?'))return {url,demo:true};
  if(url.startsWith('/api/demo/sessions'))return {url,demo:false};
  if(!url.startsWith('/api/'))return {url,demo:false};
  return {url:nativeDemoURL(active.base,url),demo:true};
}
export function activeNativeDemoURL(path:string):string{
  return active?nativeDemoURL(active.base,path):path;
}
export async function createNativeDemoSession(){
  const response=await fetch('/api/demo/sessions',{method:'POST',cache:'no-store'});
  if(!response.ok)throw new Error('无法创建本机示例工作区，请稍后重试。');
  const contract=validateDemoSession(await response.json());
  active={id:contract.session_id,base:contract.proxy_base,disposeUrl:contract.dispose.url};binding=null;
  try{
    const assets=contract.synthetic_assets;
    const response=await fetch(assets[0].url,{cache:'no-store',redirect:'error'});
    if(!response.ok)throw new Error('示例素材读取失败，请重试。');
    const bytes=await response.arrayBuffer();
    const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(value=>value.toString(16).padStart(2,'0')).join('');
    if(hash!==assets[0].sha256)throw new Error('示例素材校验失败，请重试。');
    const sampleFile=new File([bytes],assets[0].name,{type:'image/png'});
    let disposed=false;
    const id=contract.session_id;
    return {
      id,proxyBase:contract.proxy_base,sampleFile,steps:contract.steps,exports:contract.exports,
      active(){return !disposed&&active?.id===id;},
      async dispose(){
        if(disposed)return;disposed=true;
        try{await fetch(contract.dispose.url,{method:'DELETE',cache:'no-store'});}
        finally{if(active?.id===id){active=null;binding=null;}}
      },
    };
  }catch(error){active=null;binding=null;await fetch(contract.dispose.url,{method:'DELETE',cache:'no-store'}).catch(()=>{});throw error;}
}
