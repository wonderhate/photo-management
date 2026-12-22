import GlassSelect from '../GlassSelect';
import SettingsLayout from '../workspace/SettingsLayout';
import SettingsTransfer from '../workspace/SettingsTransfer';
import AgentSettings from '../workspace/AgentSettings';
import DerivedRecycle from '../workspace/DerivedRecycle';
import SourceScanSettings from '../workspace/SourceScanSettings';
import RemovedPhotos from '../workspace/RemovedPhotos';
import CameraNameSettings from '../workspace/CameraNameSettings';
import {useShortcutBindings} from '../workspace/useCommands';
import DisplayCacheSettings from '../workspace/DisplayCacheSettings';
import {useState} from 'react';
import {current,selectDirectory,connectSource,backup,sourceHandle} from './storage';
import {api} from '../api';
import {bt,browserError} from './text';
import {getLang,t} from '../i18n';
import type {Lang} from '../i18n';
import type {Settings} from '../types';
import {getBindings,ACTION_LABELS,displayKey,saveBinding,eventKey,resetBindings} from '../shortcuts';
import {closeLocalLibrary} from './library-session';
import {recentTasks} from './task-service';
import type {Job} from '../types';
import CapabilitiesPanel from '../workspace/CapabilitiesPanel';
import type {Page} from '../routes';
export default function BrowserSettings({notify,onSaved,onLang,onBindings,onPage}:{notify:(text:string)=>void;onSaved:()=>void;onLang?:(lang:Lang)=>void;onBindings?:(b:Record<string,string>)=>void;onPage?:(page:Page)=>void}){
  const [settings,setSettings]=useState<Settings>(current().settings),[bands,setBands]=useState(settings.focal_bands.join(', ')),[busy,setBusy]=useState(false),[revision,setRevision]=useState(0);
  const keys=useShortcutBindings();
  async function perform(fn:()=>Promise<unknown>){setBusy(true);try{await fn();setRevision(n=>n+1);}catch(e){notify(browserError(e));}finally{setBusy(false);}}
  function confirmClose(){const active=(recentTasks() as Job[]).filter(j=>['queued','running'].includes(j.status)),submitted=active.some(j=>j.billable&&(['submitted','responded','unknown'].includes(j.billing_state||'')||j.billing_uncertain));return confirm(submitted?bt('关闭图库会取消后台任务。已提交的云请求仍可能计费，已完成作品保留。继续关闭？','Closing the library cancels background tasks. Submitted cloud requests may still be billed; completed artworks are kept. Close?'):active.length?bt(`关闭图库会取消 ${active.length} 个后台任务，已完成结果保留。继续关闭？`,`Closing the library cancels ${active.length} background tasks. Completed results are kept. Close?`):bt('关闭图库并返回启动页？请先保存正在编辑的内容。','Close the library and return to the start screen? Save pending edits first.'));}
  return <SettingsLayout revision={revision} groups={[
    {id:'general',content:<><section className="settings-card"><h3>{bt('界面语言','Interface language')}</h3><GlassSelect value={getLang()} onChange={e=>onLang?.(e.target.value as Lang)}><option value="zh">中文</option><option value="en">English</option></GlassSelect></section>
      <section className="settings-card"><h3>{bt('浏览与导出','Browsing and export')}</h3><p>{bt('JPEG、PNG、WebP、AVIF 与本地 RAW 解码；HEIC/HEIF/TIFF 取决于浏览器解码支持，不支持时请使用桌面版或 JPEG/PNG 副本。人脸和语义搜索需桌面版。','JPEG, PNG, WebP, AVIF and local RAW decoding. HEIC/HEIF/TIFF depend on browser support; use desktop or a JPEG/PNG copy if unsupported. Faces and semantic search require desktop.')}</p><label>{bt('报告焦段分界（五个递增数字）','Report focal boundaries (five increasing values)')}<input value={bands} onChange={e=>setBands(e.target.value)}/></label><div className="three-columns"><label>{bt('导出格式','Export format')}<GlassSelect value={settings.export_format} onChange={e=>setSettings({...settings,export_format:e.target.value as 'jpg'|'png'|'webp'})}><option value="jpg">JPG</option><option value="png">PNG</option><option value="webp">WebP</option></GlassSelect></label><label>{bt('质量','Quality')}<input type="number" min={1} max={100} value={settings.export_quality} onChange={e=>setSettings({...settings,export_quality:Number(e.target.value)})}/></label><label>{bt('导出长边','Export long edge')}<input type="number" min={0} max={16000} value={settings.export_long_edge} onChange={e=>setSettings({...settings,export_long_edge:Number(e.target.value)})}/></label></div><p className="muted">{bt('导出文件保存在图库 exports 子目录，同名自动编号。预览和导出使用相同的本地渲染器。','Exports are saved in the library exports directory with unique names. Preview and export use the same local renderer.')}</p><button className="primary" disabled={busy} onClick={()=>void perform(async()=>{await api('/settings','PUT',{...settings,focal_bands:bands.split(/[,，]/).map(Number)});onSaved();notify(bt('已保存','Saved'));})}>{bt('保存偏好','Save preferences')}</button></section>
      <CameraNameSettings notify={notify}/></>},
    {id:'library',content:<><section className="settings-card"><h3>{bt('本地图库','Local library')}</h3><p>{current().settings.data_dir}</p><p className="muted">{bt('影集、草稿和作品保存在此目录。清除网站数据后，重新打开这个目录并授权原片即可恢复。','Albums, drafts and artworks are stored here. After clearing site data, reopen this directory and reconnect originals.')}</p><button disabled={busy} onClick={()=>void perform(async()=>{const name=await backup();notify(bt('完整图库备份已保存：','Library backup saved: ')+name);})}>{bt('备份图库（含导入副本与派生作品）','Back up library (imported copies and artworks)')}</button><p className="muted">{bt('恢复时在启动页打开备份目录。文件选择导入的副本随图库备份；关联目录中的原片请另行备份。请勿在不同浏览器中同时编辑同一图库。','Open the backup directory from the start screen to restore. Imported file copies are included; back up linked source folders separately. Edit a library in one browser at a time.')}</p><button disabled={busy} onClick={()=>{if(confirmClose()){void perform(closeLocalLibrary);}}}>{bt('关闭图库','Close library')}</button></section>
      <section className="settings-card"><h3>{bt('原片目录（只读）','Original directories (read only)')}</h3><p className="muted">{bt('图库数据目录保存照片记录和预览，原片目录需要单独授权。请为下列目录选择原来存放照片的文件夹，不要选择图库数据目录。无需重新导入照片。','The library data directory stores records and previews; original folders need separate permission. Select the original photo folder for each entry below, not the library data directory. Reimporting is not required.')}</p>{current().sources.map(source=><div className="plugin-row" key={source.id}><span>{source.name} · {sourceHandle(source.id)?bt('已连接','Connected'):bt('需重新授权','Reconnect required')}</span><button disabled={busy} onClick={()=>void perform(async()=>{const h=await selectDirectory('read');await connectSource(h,source.id);onSaved();})}>{bt('重新选择并授权','Select and reconnect')}</button></div>)}<p className="muted">{bt('移动原片后重新选择目录，并再次导入；内容哈希相同的缺失照片会重新关联，标签和影集保留。','After moving originals, reconnect and import again. Missing photos with the same content hash are relinked, keeping tags and albums.')}</p></section>
      <SourceScanSettings notify={notify}/>
      <DisplayCacheSettings notify={notify}/>
      <RemovedPhotos notify={notify} onRestored={onSaved}/>
      <DerivedRecycle notify={notify}/></>},
    {id:'ai',content:<><AgentSettings notify={notify}/>
      <CapabilitiesPanel onPage={onPage}/></>},
    {id:'shortcuts',content:<><section className="settings-card"><h3>{bt('键盘快捷键','Keyboard shortcuts')}</h3>{Object.keys(ACTION_LABELS).map(action=><label key={action}>{t(ACTION_LABELS[action])}<input data-shortcut-recorder readOnly value={keys[action]?displayKey(keys[action]):t('未绑定')} onKeyDown={e=>{if(e.key==='Tab'||e.nativeEvent.isComposing)return;e.preventDefault();e.stopPropagation();if(['Escape','Control','Meta','Alt','Shift'].includes(e.key))return;if(e.altKey){notify(t('快捷键未能保存'));return;}const result=saveBinding(action,eventKey(e));if(!result.ok){notify(result.conflict?t('快捷键已用于：{0}',{0:t(ACTION_LABELS[result.conflict])}):t('快捷键未能保存'));return;}const b=getBindings();onBindings?.(b);}}/></label>)}<button onClick={()=>{resetBindings();const b=getBindings();onBindings?.(b);}}>{bt('恢复默认','Reset shortcuts')}</button></section></>},
    {id:'backup',content:<><SettingsTransfer notify={notify}/></>},
  ]}/>;
}
