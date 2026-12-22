import {api,nativeFetch,scopeNativeResult} from '../api';
import {createNativeDemoSession} from './native-demo';
import type {ExportResult,Job} from '../types';

/** Create a real isolated backend session; the active library is never opened. */
export async function createTemporaryLibrary(){
  const session=await createNativeDemoSession();
  return {...session,generation:0};
}

/** Use the real upload/import job pipeline inside the registered temporary session. */
export async function importTemporaryPhoto(file:File):Promise<string>{
  const body=new FormData();
  body.append('files',file,file.name);
  const response=await nativeFetch('/api/photos/upload',{method:'POST',body});
  if(!response.ok){
    const error=await response.json().catch(()=>({detail:'示例照片导入失败。'})) as {detail?:unknown};
    throw new Error(typeof error.detail==='string'?error.detail:'示例照片导入失败。');
  }
  const submitted=await response.json() as Job,started=performance.now();
  for(;;){
    const latest=await api<Job>('/jobs/'+submitted.id);
    if(latest.status==='completed'){
      const photoId=latest.new_photo_ids?.[0];
      if(!photoId)throw new Error('示例照片未能登记到临时工作区。');
      return photoId;
    }
    if(latest.status==='failed')throw new Error(latest.error||latest.errors?.[0]||'示例照片导入失败。');
    if(latest.status==='cancelled')throw new DOMException('示例导入已取消。','AbortError');
    if(performance.now()-started>180000)throw new Error('示例准备超时，请重试。');
    await new Promise<void>(resolve=>setTimeout(resolve,100));
  }
}

export async function saveDemoExport(blob:Blob,width:number,height:number):Promise<ExportResult>{
  const body=new FormData();
  body.append('file',blob,'lumina-demo-edited.png');
  body.append('width',String(width));
  body.append('height',String(height));
  body.append('format','png');
  const response=await nativeFetch('/api/demo-session/exports',{method:'POST',body});
  if(!response.ok){
    const error=await response.json().catch(()=>({detail:'示例导出失败。'})) as {detail?:unknown};
    throw new Error(typeof error.detail==='string'?error.detail:'示例导出失败。');
  }
  return scopeNativeResult(await response.json() as ExportResult);
}
