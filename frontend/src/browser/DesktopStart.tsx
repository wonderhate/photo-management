import {lazy,Suspense,useEffect,useState} from 'react';
import type {ReactNode} from 'react';
import {Aperture,ArchiveRestore,FolderOpen,Images} from 'lucide-react';
import {Modal} from '../components';
import {RestoreFlow} from '../workspace/RecoverySettings';
import {bt} from './text';
import './browser.css';

const DemoExperience=lazy(()=>import('./DemoExperience'));

export default function DesktopStart({children}:{children:ReactNode}){
  const requested=new URLSearchParams(location.search).get('demo')==='1';
  const [demo,setDemo]=useState(requested);
  const [restoreOpen,setRestoreOpen]=useState(false);
  const [restoreNotice,setRestoreNotice]=useState('');
  const [entered,setEntered]=useState(()=>!!localStorage.getItem('onboarded')&&!requested);
  // App owns system theme changes only after the welcome screen closes.
  useEffect(()=>{
    if(entered)return;
    const media=matchMedia('(prefers-color-scheme: light)');
    const sync=()=>{
      const stored=localStorage.getItem('theme');
      if(stored!=='dark'&&stored!=='light')document.documentElement.dataset.theme=media.matches?'light':'dark';
    };
    media.addEventListener('change',sync);
    sync();
    return()=>media.removeEventListener('change',sync);
  },[entered]);
  function clearDemoQuery(){
    const url=new URL(location.href);url.searchParams.delete('demo');history.replaceState(null,'',url);
  }
  function enter(importNow:boolean){
    localStorage.setItem('onboarded','1');
    if(importNow)sessionStorage.setItem('lumina:auto-import','1');
    clearDemoQuery();setDemo(false);setRestoreOpen(false);setEntered(true);
  }
  function closeDemo(){
    clearDemoQuery();setDemo(false);setEntered(!!localStorage.getItem('onboarded'));
  }
  if(demo)return <Suspense fallback={<main className="browser-start"><p role="status">{bt('正在准备隔离的示例…','Preparing the isolated sample…')}</p></main>}><DemoExperience onClose={closeDemo} onCreate={()=>enter(true)}/></Suspense>;
  if(entered)return children;
  return <main className="browser-start"><section className="browser-start-card desktop-start-card">
    <Aperture size={48} aria-hidden="true"/>
    <h1>{bt('光影集 · 从一张示例开始','Lumina · Start with one sample')}</h1>
    <p>{bt('四种开始方式都由你选择。示例体验不会打开、扫描或写入已有图库。','You choose how to begin. The sample experience never opens, scans or writes an existing library.')}</p>
    <div className="desktop-start-choices">
      <button className="primary" onClick={()=>setDemo(true)}><Images size={22} aria-hidden="true"/><b>{bt('用示例体验','Try the sample')}</b><small>{bt('4 个画面完成调整、水印与导出，无需建库','Four screens: adjust, watermark, export · no library')}</small></button>
      <button onClick={()=>enter(true)}><FolderOpen size={22} aria-hidden="true"/><b>{bt('整理照片','Organize my photos')}</b><small>{bt('打开现有图库或建立长期图库','Open an existing library or set one up')}</small></button>
      <button onClick={()=>setRestoreOpen(true)}><ArchiveRestore size={22} aria-hidden="true"/><b>{bt('从备份恢复','Restore from backup')}</b><small>{bt('导入单文件夹备份包，先预演路径重写再安全恢复','Validate a backup package, preview path rewrites, then restore')}</small></button>
      <button onClick={()=>enter(false)}><Aperture size={22} aria-hidden="true"/><b>{bt('先看看','Look around first')}</b><small>{bt('直接进入工作区，不自动导入或迁移','Enter the workspace without importing or migrating')}</small></button>
    </div>
    <p className="muted">{bt('原片只读，零默认上传。已有用户会直接进入原来的工作区。','Originals stay read-only and nothing uploads by default. Existing users continue straight to their workspace.')}</p>
  </section>{restoreOpen&&<Modal title={bt('从备份恢复','Restore from backup')} onClose={()=>setRestoreOpen(false)}><div className="import-content">{restoreNotice&&<p role="status" className="muted">{restoreNotice}</p>}<RestoreFlow compact notify={setRestoreNotice} onRestored={()=>enter(false)}/></div></Modal>}</main>;
}
