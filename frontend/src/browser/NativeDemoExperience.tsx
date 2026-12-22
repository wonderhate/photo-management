import GlassSelect from '../GlassSelect';
import {useEffect,useRef,useState} from 'react';
import {ArrowLeft,Download,FolderOpen,ImagePlus,RotateCcw} from 'lucide-react';
import {bt,browserError} from './text';
import MediaImage from '../media/MediaImage';
import DownloadLink from '../media/DownloadLink';
import {EditSession} from './edit-session';
import {renderFrameV2} from './frame-v2-render';
import {demoFrame,demoRecipe} from './demo-image';
import type {DemoFrame} from './demo-image';
import {createTemporaryLibrary,importTemporaryPhoto,saveDemoExport} from './native-temporary-library';
import type {ExportResult} from '../types';
import './demo-experience.css';
import './native-demo.css';

type Stage=1|2|3|4;
type NativeSession=Awaited<ReturnType<typeof createTemporaryLibrary>>;
let sessionTail:Promise<unknown>=Promise.resolve();

export default function NativeDemoExperience({onClose,onCreate}:{onClose:()=>void;onCreate:()=>void}){
  const [ready,setReady]=useState(false),[stage,setStage]=useState<Stage>(1),[busy,setBusy]=useState(false);
  const [exposure,setExposure]=useState(0),[saturation,setSaturation]=useState(0),[frame,setFrame]=useState<Exclude<DemoFrame,'none'>>('paper');
  const [sampleURL,setSampleURL]=useState(''),[preview,setPreview]=useState(''),[previewBlob,setPreviewBlob]=useState<Blob|null>(null),[size,setSize]=useState<{width:number;height:number}|null>(null);
  const [result,setResult]=useState<ExportResult|null>(null),[error,setError]=useState(''),[exporting,setExporting]=useState(false),[attempt,setAttempt]=useState(0),[exportAttempt,setExportAttempt]=useState(0);
  const session=useRef<NativeSession|null>(null),editor=useRef<EditSession|null>(null),outputURL=useRef(''),sampleRef=useRef('');
  useEffect(()=>{
    let alive=true,release!:()=>void;
    setReady(false);setError('');
    const released=new Promise<void>(resolve=>{release=resolve;});
    const opening=sessionTail.then(()=>createTemporaryLibrary());
    sessionTail=opening.then(async value=>{await released;await value.dispose();}).catch(()=>{});
    void opening.then(async value=>{
      if(!alive)return;session.current=value;
      const url=URL.createObjectURL(value.sampleFile);sampleRef.current=url;setSampleURL(url);
      await importTemporaryPhoto(value.sampleFile);
      if(!alive||!value.active())return;
      const instance=new EditSession();editor.current=instance;await instance.open(value.sampleFile);
      if(alive&&value.active())setReady(true);
    }).catch(reason=>{if(alive)setError(browserError(reason));});
    return()=>{
      alive=false;session.current=null;editor.current?.dispose();editor.current=null;
      if(sampleRef.current){URL.revokeObjectURL(sampleRef.current);sampleRef.current='';}
      if(outputURL.current){URL.revokeObjectURL(outputURL.current);outputURL.current='';}
      release();
    };
  },[attempt]);
  const activeStage=stage>=2,framed=stage>=3;
  useEffect(()=>{
    if(!ready||!editor.current||!activeStage)return;
    let alive=true;const timer=setTimeout(()=>{void(async()=>{
      try{
        const rendered=await editor.current!.export(demoRecipe(exposure,saturation),0,'png',100);
        const blob=framed?await renderFrameV2(rendered.blob,demoFrame(frame),undefined,0,'png',100):rendered.blob;
        const bitmap=await createImageBitmap(blob),dimensions={width:bitmap.width,height:bitmap.height};bitmap.close();
        if(!alive)return;
        const url=URL.createObjectURL(blob);
        if(outputURL.current)URL.revokeObjectURL(outputURL.current);
        outputURL.current=url;setPreview(url);setPreviewBlob(blob);setSize(dimensions);setError('');
      }catch(reason){if(alive)setError(browserError(reason));}
    })();},100);
    return()=>{alive=false;clearTimeout(timer);};
  },[ready,activeStage,framed,exposure,saturation,frame]);
  useEffect(()=>{
    if(stage!==4||!previewBlob||!size)return;
    let alive=true;setExporting(true);setResult(null);setError('');
    void saveDemoExport(previewBlob,size.width,size.height).then(value=>{if(alive)setResult(value);}).catch(reason=>{if(alive)setError(browserError(reason));}).finally(()=>{if(alive)setExporting(false);});
    return()=>{alive=false;};
  },[stage,previewBlob,size,exportAttempt]);
  async function exit(create=false){
    if(busy)return;
    if(stage>1&&!confirm(bt('退出会清空本次临时作品。需要保留请先在第 4 步下载，确定退出？','Leaving clears this temporary session. Download your image in step 4 to keep it. Leave now?')))return;
    setBusy(true);await session.current?.dispose();(create?onCreate:onClose)();
  }
  const titles=[bt('开始体验','Start'),bt('光影暗房','Lumina Darkroom'),bt('水印装裱','Watermark & Frame'),bt('下载作品','Download your image')];
  const details=[bt('内置合成示例，无需建库','Built-in synthetic sample, no library'),bt('亮度与色彩调整','Exposure and color'),bt('原创装裱与 GENERATED DEMO 标识','Original frame with a GENERATED DEMO mark'),bt('保存到临时会话并下载','Saved in the temporary session for download')];
  return <main className="demo-experience native-demo">
    <header><button disabled={busy} onClick={()=>void exit()}><ArrowLeft size={17}/>{bt('返回开始页','Back to start')}</button><span className="demo-badge">{bt('本机临时体验 · 旧图库零改动','LOCAL TRYOUT · EXISTING LIBRARY UNTOUCHED')}</span></header>
    <div className="demo-intro"><h1>{bt('从一张合成示例，完成一次创作。','Create a finished image from one synthetic sample.')}</h1><p>{bt('4 个画面即可完成。临时 SQLite、素材与导出都在独立目录，退出自动清理；不会读取或写入你的真实图库。','Four screens are enough. The temporary SQLite, sample and exports stay isolated and are removed on exit. Your real library is never read or changed.')}</p></div>
    <ol className="demo-steps native-demo-steps" aria-label={bt('四个创作画面','Four creation screens')}>{titles.map((title,index)=><li key={index} data-liquid-glass="panel" aria-current={stage===index+1?'step':undefined}><span>{title}</span><small>{details[index]}</small></li>)}</ol>
    <section className="demo-workspace" aria-labelledby="native-demo-title">
      <div className="demo-step-heading"><h2 id="native-demo-title">{titles[stage-1]}</h2><span className="muted">{bt('常规路径约 5 次点击或按键（不含悬停、滚动）','Typical path: about 5 clicks or keys, excluding hover and scrolling')}</span></div>
      {!ready&&!error&&<p role="status">{bt('正在准备隔离的临时工作区…','Preparing the isolated temporary workspace…')}</p>}
      {error&&<div role="alert" className="error-box native-demo-error"><span>{error}</span><button type="button" disabled={busy||exporting} onClick={()=>stage===4&&ready?setExportAttempt(v=>v+1):setAttempt(v=>v+1)}>{bt('重试','Retry')}</button></div>}
      {ready&&stage===1&&<div className="native-demo-stage">
        {sampleURL&&<MediaImage data-glass-exclude src={sampleURL} alt={bt('程序绘制的山景合成示例','Procedural mountain synthetic sample')} mediaPriority={0}/>}
        <div className="native-demo-actions"><button className="primary" onClick={()=>setStage(2)}><ImagePlus size={17}/>{bt('用示例开始','Start with the sample')}</button></div>
        <p className="muted">{bt('示例是程序生成的插画，不是摄影作品，也不是你的照片。','The sample is a generated illustration, not a photograph or one of your files.')}</p>
      </div>}
      {ready&&stage===2&&<div className="demo-layout native-demo-layout">
        <div className="demo-stage" data-liquid-glass="panel" aria-label={bt('调整预览','Adjustment preview')}>{preview?<MediaImage data-glass-exclude src={preview} alt={bt('示例调整预览','Adjusted sample preview')} mediaPriority={0}/>:<p role="status">{bt('正在更新预览…','Updating preview…')}</p>}{size&&<p>{size.width} × {size.height}</p>}</div>
        <div className="native-demo-controls" data-liquid-glass="panel">
          <label>{bt('亮度','Exposure')} <output>{exposure>0?'+':''}{exposure.toFixed(1)} EV</output><input aria-label={bt('示例亮度','Demo exposure')} type="range" min={-1.5} max={1.5} step={.1} value={exposure} onChange={event=>setExposure(Number(event.target.value))}/></label>
          <label>{bt('饱和度','Saturation')} <output>{saturation>0?'+':''}{saturation}</output><input aria-label={bt('示例饱和度','Demo saturation')} type="range" min={-100} max={60} value={saturation} onChange={event=>setSaturation(Number(event.target.value))}/></label>
          <div className="native-demo-actions"><button type="button" disabled={exposure===0&&saturation===0} onClick={()=>{setExposure(0);setSaturation(0);}}><RotateCcw size={16}/>{bt('重置调整','Reset')}</button><button className="primary" disabled={!preview} onClick={()=>setStage(3)}>{bt('下一步：水印装裱','Next: Watermark and frame')}</button></div>
        </div>
      </div>}
      {ready&&stage===3&&<div className="demo-layout native-demo-layout">
        <div className="demo-stage" data-liquid-glass="panel" aria-label={bt('水印装裱预览','Watermark preview')}>{preview?<MediaImage data-glass-exclude src={preview} alt={bt('带装裱的示例预览','Framed sample preview')} mediaPriority={0}/>:<p role="status">{bt('正在更新预览…','Updating preview…')}</p>}{size&&<p>{size.width} × {size.height}</p>}</div>
        <div className="native-demo-controls" data-liquid-glass="panel">
          <label>{bt('装裱样式','Frame style')}<GlassSelect aria-label={bt('装裱样式','Frame style')} value={frame} onChange={event=>setFrame(event.target.value as Exclude<DemoFrame,'none'>)}><option value="paper">{bt('米白相框','Paper frame')}</option><option value="dark">{bt('深色相框','Dark frame')}</option></GlassSelect></label>
          <p className="muted">{bt('装裱包含可见的 GENERATED DEMO 水印，导出保留该标识。','The frame includes a visible GENERATED DEMO watermark that remains in the export.')}</p>
          <div className="native-demo-actions"><button className="primary" disabled={!preview} onClick={()=>setStage(4)}>{bt('下一步：导出作品','Next: Export image')}</button></div>
        </div>
      </div>}
      {ready&&stage===4&&<div className="native-demo-stage">
        {preview&&<MediaImage data-glass-exclude src={preview} alt={bt('最终导出作品预览','Final exported image preview')} mediaPriority={0}/>}
        <div className="native-demo-result" data-liquid-glass="panel" aria-live="polite">
          {exporting&&<p role="status">{bt('正在保存到临时会话…','Saving to the temporary session…')}</p>}
          {result&&<><p>{result.width} × {result.height} · {result.format?.toUpperCase() || 'PNG'}</p><p className="native-demo-name">{result.file_name}</p><DownloadLink className="primary" href={result.url} download={result.file_name}><Download size={17}/>{bt('下载作品','Download image')}</DownloadLink></>}
          <p className="muted">{bt('下载文件来自临时会话的 exports 目录。未完成下载前退出会清空它；不会写入真实图库或改动原片。','The download comes from the temporary session exports directory. Leaving before downloading clears it; your real library and originals are untouched.')}</p>
        </div>
      </div>}
    </section>
    <footer className="demo-privacy">
      {stage>1&&<button disabled={busy} onClick={()=>setStage(stage===2?1:stage===3?2:3)}><ArrowLeft size={16}/>{bt('上一步','Previous')}</button>}
      <p>{bt('建立长期图库是显式动作，不会自动接管或迁移本次示例。','Creating a lasting library is explicit and never silently adopts or migrates this demo.')}</p>
      <button disabled={busy} onClick={()=>void exit(true)}><FolderOpen size={17}/>{bt('建立我的图库','Set up my library')}</button>
    </footer>
  </main>;
}
