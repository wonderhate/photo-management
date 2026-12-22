import {useEffect,useMemo,useState} from 'react';
import {ArchiveRestore,CheckCircle2,FolderOpen,Plus,RefreshCw,RotateCcw,ShieldCheck,Trash2} from 'lucide-react';
import {api,message} from '../api';
import {bt} from '../browser/text';
import {buildPathMap,formatMonthlyCost,previewSignature} from './recovery-helpers';
import type {PathMapRow,QwenMonthlySummary} from './recovery-helpers';

export interface BackupManifest {
  schema_version:number;
  package_version:number;
  created_at:string;
  source_data_dir:string;
  external_originals_policy:string;
  dpapi_excluded:boolean;
  included_categories:string[];
  files:{path:string;size:number;sha256:string}[];
}

export interface BackupValidateResult {
  valid:boolean;
  package:string;
  manifest:BackupManifest;
  file_count:number;
}

export interface RestorePreviewResult {
  valid:boolean;
  preview:boolean;
  package:string;
  target_data_dir:string;
  path_rewrites:number;
  target_database:string;
}

export interface RestoreExecuteResult {
  valid:boolean;
  restored:boolean;
  package:string;
  path_rewrites:number;
  target_database:string;
  rollback_path:string|null;
}

export type {PathMapRow,QwenMonthlySummary};

function defaultBackupSubfolder(parent:string):string{
  const now=new Date();
  const pad=(n:number)=>String(n).padStart(2,'0');
  const stamp=`${now.getFullYear()}${pad(now.getMonth()+1)}${pad(now.getDate())}-${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}`;
  const clean=parent.replace(/[\\/]+$/,'');
  const sep=clean.includes('\\')?'\\':'/';
  return `${clean}${sep}lumina-backup-${stamp}`;
}

export function RestoreFlow({
  initialPackage='',
  notify,
  onRestored,
  compact=false,
}:{
  initialPackage?:string;
  notify:(text:string)=>void;
  onRestored?:(result:RestoreExecuteResult)=>void;
  compact?:boolean;
}){
  const [pkg,setPkg]=useState(initialPackage);
  const [targetDataDir,setTargetDataDir]=useState('');
  const [rows,setRows]=useState<PathMapRow[]>([{from:'',to:''}]);
  const [busy,setBusy]=useState<''|'validate'|'preview'|'restore'>('');
  const [error,setError]=useState('');
  const [validated,setValidated]=useState<BackupValidateResult|null>(null);
  const [preview,setPreview]=useState<RestorePreviewResult|null>(null);
  const [previewKey,setPreviewKey]=useState('');
  const [confirmOpen,setConfirmOpen]=useState(false);
  const [confirmAck,setConfirmAck]=useState(false);
  const [restored,setRestored]=useState<RestoreExecuteResult|null>(null);

  useEffect(()=>{
    if(initialPackage)setPkg(initialPackage);
  },[initialPackage]);

  const parsedMap=useMemo(()=>buildPathMap(rows),[rows]);
  const currentKey=useMemo(()=>previewSignature(pkg,targetDataDir,parsedMap.map),[pkg,targetDataDir,parsedMap.map]);
  const previewReady=!!preview&&previewKey===currentKey&&!parsedMap.error;

  useEffect(()=>{
    if(previewKey&&previewKey!==currentKey){
      setConfirmOpen(false);
      setConfirmAck(false);
    }
  },[currentKey,previewKey]);

  async function pickDirectory(target:'package'|'target'){
    try{
      const result=await api<{paths:string[]}>('/dialog/directory','POST');
      const chosen=result.paths?.[0];
      if(!chosen)return;
      if(target==='package')setPkg(chosen);
      else setTargetDataDir(chosen);
    }catch(e){
      notify(message(e));
    }
  }

  async function runValidate(){
    const trimmed=pkg.trim();
    if(!trimmed){setError(bt('请填写备份包文件夹路径。','Enter the backup package folder path.'));return;}
    setBusy('validate');setError('');
    try{
      const res=await api<BackupValidateResult>('/recovery/backups/validate','POST',{package:trimmed});
      setValidated(res);
      notify(bt('备份包校验通过：共 '+res.file_count+' 个文件','Backup package valid: '+res.file_count+' files'));
    }catch(e){
      setValidated(null);
      const msg=message(e);
      setError(msg);
      notify(msg);
    }finally{setBusy('');}
  }

  async function runPreview(){
    const trimmed=pkg.trim();
    if(!trimmed){setError(bt('请填写备份包文件夹路径。','Enter the backup package folder path.'));return;}
    if(parsedMap.error){setError(parsedMap.error);return;}
    setBusy('preview');setError('');setRestored(null);
    try{
      const payload:{package:string;target_data_dir?:string;path_map:Record<string,string>}={
        package:trimmed,
        path_map:parsedMap.map,
      };
      if(targetDataDir.trim())payload.target_data_dir=targetDataDir.trim();
      const res=await api<RestorePreviewResult>('/recovery/restore/preview','POST',payload);
      setPreview(res);
      setPreviewKey(currentKey);
      setConfirmOpen(false);
      setConfirmAck(false);
      notify(bt('恢复预演完成：预计重写 '+res.path_rewrites+' 条路径（只读，未修改当前图库）','Restore preview complete: '+res.path_rewrites+' path rewrites (read-only)'));
    }catch(e){
      setPreview(null);setPreviewKey('');
      const msg=message(e);
      setError(msg);
      notify(msg);
    }finally{setBusy('');}
  }

  async function runRestore(){
    if(!previewReady||!confirmAck)return;
    setBusy('restore');setError('');
    try{
      const payload:{package:string;target_data_dir?:string;path_map:Record<string,string>}={
        package:pkg.trim(),
        path_map:parsedMap.map,
      };
      if(targetDataDir.trim())payload.target_data_dir=targetDataDir.trim();
      const res=await api<RestoreExecuteResult>('/recovery/restore','POST',payload);
      setRestored(res);
      setConfirmOpen(false);
      setConfirmAck(false);
      notify(bt('正式恢复完成：已重写 '+res.path_rewrites+' 条路径，回滚快照已保留','Restore complete: '+res.path_rewrites+' path rewrites applied; rollback snapshot retained'));
      onRestored?.(res);
    }catch(e){
      const msg=message(e);
      setError(msg);
      notify(msg);
    }finally{setBusy('');}
  }

  function updateRow(index:number,key:'from'|'to',value:string){
    setRows(current=>current.map((row,i)=>i===index?{...row,[key]:value}:row));
  }

  return <div className={'recovery-flow'+(compact?' compact':'')}>
    <div className="recovery-field-group">
      <label>
        {bt('备份包文件夹路径','Backup package folder path')}
        <div className="row">
          <input
            aria-label={bt('备份包文件夹路径','Backup package folder path')}
            placeholder="C:/Backups/photo-2026-12-21"
            value={pkg}
            disabled={!!busy}
            onChange={e=>setPkg(e.target.value)}
            style={{minWidth:0,flex:1}}
          />
          <button type="button" disabled={!!busy} onClick={()=>void pickDirectory('package')}>
            <FolderOpen size={15}/>{bt('选择目录','Browse')}
          </button>
        </div>
      </label>

      <label>
        {bt('目标数据目录（留空则恢复到当前图库）','Target data directory (leave blank for current library)')}
        <div className="row">
          <input
            aria-label={bt('目标数据目录','Target data directory')}
            placeholder={bt('留空使用当前照片库数据目录','Leave blank to use current library data dir')}
            value={targetDataDir}
            disabled={!!busy}
            onChange={e=>setTargetDataDir(e.target.value)}
            style={{minWidth:0,flex:1}}
          />
          <button type="button" disabled={!!busy} onClick={()=>void pickDirectory('target')}>
            <FolderOpen size={15}/>{bt('选择目录','Browse')}
          </button>
        </div>
      </label>
    </div>

    <div className="recovery-path-map">
      <div className="recovery-subhead">
        <div>
          <strong>{bt('原片路径重写映射（可选）','Original path rewrite mapping (optional)')}</strong>
          <small className="muted">{bt('换盘或换机时，将旧原片目录前缀映射为新前缀；仅改数据库引用，不搬动原片。','Remap old original folder prefixes to new ones. Only updates DB references; originals are untouched.')}</small>
        </div>
        <button type="button" className="quiet" disabled={!!busy||rows.length>=20} onClick={()=>setRows(r=>[...r,{from:'',to:''}])}>
          <Plus size={14}/>{bt('添加映射','Add mapping')}
        </button>
      </div>
      {rows.map((row,index)=><div className="recovery-map-row" key={index}>
        <input
          aria-label={bt('原路径前缀 '+(index+1),'Original prefix '+(index+1))}
          placeholder="C:/Pictures"
          value={row.from}
          disabled={!!busy}
          onChange={e=>updateRow(index,'from',e.target.value)}
        />
        <span className="recovery-arrow" aria-hidden="true">→</span>
        <input
          aria-label={bt('新路径前缀 '+(index+1),'Target prefix '+(index+1))}
          placeholder="D:/Pictures"
          value={row.to}
          disabled={!!busy}
          onChange={e=>updateRow(index,'to',e.target.value)}
        />
        <button
          type="button"
          className="icon"
          aria-label={bt('移除映射 '+(index+1),'Remove mapping '+(index+1))}
          disabled={!!busy}
          onClick={()=>setRows(current=>current.length>1?current.filter((_,i)=>i!==index):[{from:'',to:''}])}
        >
          <Trash2 size={14}/>
        </button>
      </div>)}
    </div>

    <div className="button-row">
      <button type="button" disabled={!!busy} onClick={()=>void runValidate()}>
        <CheckCircle2 size={15}/>{busy==='validate'?bt('校验中…','Validating…'):bt('校验备份包','Validate package')}
      </button>
      <button type="button" className="primary" disabled={!!busy} onClick={()=>void runPreview()}>
        <RotateCcw size={15}/>{busy==='preview'?bt('预演中…','Previewing…'):bt('恢复预演（只读）','Preview restore (read-only)')}
      </button>
      <button
        type="button"
        disabled={!!busy||!previewReady}
        onClick={()=>{setConfirmOpen(true);setConfirmAck(false);}}
      >
        <ArchiveRestore size={15}/>{bt('正式恢复…','Restore now…')}
      </button>
    </div>

    {!previewReady&&<p className="muted">{bt('安全顺序：请先执行「恢复预演（只读）」确认路径重写条数，再解锁正式恢复。','Safety step: run Preview restore first to verify path rewrites before unlocking Restore.')}</p>}
    {error&&<p className="error-box" role="alert">{error}</p>}

    {validated&&<div className="recovery-summary" role="status">
      <div className="recovery-summary-head">
        <CheckCircle2 size={15}/>
        <strong>{bt('备份包校验通过','Backup package validated')}</strong>
        <span className="recovery-badge">{bt('DPAPI 已排除','DPAPI excluded')}</span>
        <span className="recovery-badge">{bt('原片仅引用','Originals reference-only')}</span>
      </div>
      <dl className="recovery-kv">
        <div><dt>{bt('文件数','Files')}</dt><dd>{validated.file_count}</dd></div>
        <div><dt>{bt('包含内容','Included')}</dt><dd>{validated.manifest.included_categories.join(' · ')}</dd></div>
        <div><dt>{bt('创建时间','Created')}</dt><dd>{validated.manifest.created_at}</dd></div>
        <div><dt>{bt('来源目录','Source dir')}</dt><dd>{validated.manifest.source_data_dir}</dd></div>
      </dl>
    </div>}

    {preview&&<div className="recovery-summary" role="status">
      <div className="recovery-summary-head">
        <RotateCcw size={15}/>
        <strong>{bt('恢复预演结果（只读临时库）','Restore preview (read-only temp DB)')}</strong>
        {!previewReady&&<span className="recovery-badge warn">{bt('参数已变更，请重新预演','Inputs changed — re-run preview')}</span>}
      </div>
      <dl className="recovery-kv">
        <div><dt>{bt('预计路径重写','Planned path rewrites')}</dt><dd><strong>{preview.path_rewrites}</strong></dd></div>
        <div><dt>{bt('目标数据目录','Target data dir')}</dt><dd>{preview.target_data_dir}</dd></div>
      </dl>
      <p className="muted">{bt('预演未修改当前图库、原片或配置。确认路径重写数量无误后，可点击「正式恢复…」。','Preview made no changes to your library, originals, or config.')}</p>
    </div>}

    {confirmOpen&&previewReady&&<div className="recovery-confirm" role="region" aria-label={bt('正式恢复二次确认','Restore confirmation')}>
      <p><strong>{bt('二次确认：即将执行正式恢复','Confirm restore')}</strong></p>
      <p className="muted">{bt('回滚保护：恢复前会自动生成数据库、设置和缩略图的回滚快照并暂停扫描监视；若写入失败将自动恢复快照并报错。外部原片不复制、不删除、不覆盖。','Rollback protection: database, settings, and thumbnails are snapshotted before writing and restored automatically on failure. External originals are never copied, deleted, or overwritten.')}</p>
      <dl className="recovery-kv">
        <div><dt>{bt('备份包','Package')}</dt><dd>{pkg.trim()}</dd></div>
        <div><dt>{bt('路径重写条数','Path rewrites')}</dt><dd>{preview?.path_rewrites??0}</dd></div>
      </dl>
      <label className="check">
        <input type="checkbox" checked={confirmAck} onChange={e=>setConfirmAck(e.target.checked)}/>
        {bt('我已核对预演结果与路径重写映射，确认执行正式恢复（失败自动回滚）','I have verified the preview and path mapping, and confirm restoring now')}
      </label>
      <div className="button-row">
        <button type="button" className="primary" disabled={!!busy||!confirmAck} onClick={()=>void runRestore()}>
          {busy==='restore'?bt('正在恢复…','Restoring…'):bt('确认正式恢复','Confirm restore')}
        </button>
        <button type="button" disabled={!!busy} onClick={()=>{setConfirmOpen(false);setConfirmAck(false);}}>
          {bt('取消','Cancel')}
        </button>
      </div>
    </div>}

    {restored&&<div className="recovery-summary success" role="status">
      <div className="recovery-summary-head">
        <CheckCircle2 size={15}/>
        <strong>{bt('正式恢复已完成','Restore succeeded')}</strong>
      </div>
      <dl className="recovery-kv">
        <div><dt>{bt('已重写路径','Paths rewritten')}</dt><dd>{restored.path_rewrites}</dd></div>
        <div><dt>{bt('数据库路径','Database')}</dt><dd>{restored.target_database}</dd></div>
        <div><dt>{bt('回滚快照','Rollback snapshot')}</dt><dd>{restored.rollback_path||bt('无（目标目录原无数据库）','None (target had no database)')}</dd></div>
      </dl>
    </div>}
  </div>;
}

export default function RecoverySettings({
  notify,
  onRestored,
}:{
  notify:(text:string)=>void;
  onRestored:()=>void;
}){
  const [destination,setDestination]=useState('');
  const [includeThumbnails,setIncludeThumbnails]=useState(false);
  const [creating,setCreating]=useState(false);
  const [createError,setCreateError]=useState('');
  const [created,setCreated]=useState<BackupValidateResult|null>(null);
  const [restoreSeed,setRestoreSeed]=useState('');

  const [months,setMonths]=useState<QwenMonthlySummary[]>([]);
  const [ledgerLoading,setLedgerLoading]=useState(false);
  const [ledgerError,setLedgerError]=useState('');

  async function loadLedger(){
    setLedgerLoading(true);setLedgerError('');
    try{
      const res=await api<{months:QwenMonthlySummary[]}>('/qwen/ledger/monthly');
      setMonths(Array.isArray(res?.months)?res.months:[]);
    }catch(e){
      setLedgerError(message(e));
    }finally{setLedgerLoading(false);}
  }

  useEffect(()=>{void loadLedger();},[]);

  async function pickBackupParent(){
    try{
      const result=await api<{paths:string[]}>('/dialog/directory','POST');
      const chosen=result.paths?.[0];
      if(chosen)setDestination(defaultBackupSubfolder(chosen));
    }catch(e){notify(message(e));}
  }

  async function createBackup(){
    const trimmed=destination.trim();
    if(!trimmed){setCreateError(bt('请填写新的备份包目标文件夹路径。','Enter a new destination folder path.'));return;}
    setCreating(true);setCreateError('');
    try{
      const res=await api<BackupValidateResult>('/recovery/backups','POST',{
        destination:trimmed,
        include_thumbnails:includeThumbnails,
      });
      setCreated(res);
      setRestoreSeed(res.package);
      notify(bt('备份包已创建并通过校验（'+res.file_count+' 个文件）','Backup package created and validated ('+res.file_count+' files)'));
    }catch(e){
      const msg=message(e);
      setCreateError(msg);
      notify(msg);
    }finally{setCreating(false);}
  }

  return <section className="settings-card recovery-settings" id="recovery-settings">
    <header>
      <ShieldCheck size={20}/>
      <div>
        <h3>{bt('备份与恢复','Backup & Recovery')}</h3>
        <p>{bt('单文件夹完整备份包、只读恢复预演与路径重写、自动回滚保护及 Qwen 账本月汇总。原片只读不复制，DPAPI 凭据永不入包。','Single-folder backup packages, read-only restore preview with path rewrites, rollback safety, and read-only Qwen monthly ledger. Originals stay read-only; DPAPI keys never enter backups.')}</p>
      </div>
    </header>

    <div className="recovery-subsection">
      <h4>{bt('1. 创建备份包','1. Create backup package')}</h4>
      <label>
        {bt('备份目标文件夹（必须为尚不存在的新目录）','Backup destination folder (must be a new folder)')}
        <div className="row">
          <input
            aria-label={bt('备份目标文件夹','Backup destination folder')}
            placeholder="C:/Backups/photo-2026-12-21"
            value={destination}
            disabled={creating}
            onChange={e=>setDestination(e.target.value)}
            style={{minWidth:0,flex:1}}
          />
          <button type="button" disabled={creating} onClick={()=>void pickBackupParent()}>
            <FolderOpen size={15}/>{bt('选择父目录','Pick parent')}
          </button>
        </div>
      </label>
      <label className="check">
        <input type="checkbox" checked={includeThumbnails} disabled={creating} onChange={e=>setIncludeThumbnails(e.target.checked)}/>
        {bt('包含缩略图缓存（可选；不含外部原片与 DPAPI 凭据）','Include thumbnail cache (optional; excludes originals & DPAPI keys)')}
      </label>
      <div className="button-row">
        <button type="button" className="primary" disabled={creating} onClick={()=>void createBackup()}>
          <ShieldCheck size={15}/>{creating?bt('正在创建备份…','Creating backup…'):bt('创建备份包','Create backup package')}
        </button>
      </div>
      {createError&&<p className="error-box" role="alert">{createError}</p>}
      {created&&<div className="recovery-summary success" role="status">
        <div className="recovery-summary-head">
          <CheckCircle2 size={15}/>
          <strong>{bt('备份包已创建并校验通过','Backup created & validated')}</strong>
          <span className="recovery-badge">{bt('DPAPI 已排除','DPAPI excluded')}</span>
        </div>
        <dl className="recovery-kv">
          <div><dt>{bt('包路径','Package')}</dt><dd>{created.package}</dd></div>
          <div><dt>{bt('文件数','Files')}</dt><dd>{created.file_count}</dd></div>
          <div><dt>{bt('包含内容','Included')}</dt><dd>{created.manifest.included_categories.join(' · ')}</dd></div>
        </dl>
      </div>}
    </div>

    <div className="recovery-subsection">
      <h4>{bt('2. 校验、预演与正式恢复','2. Validate, preview & restore')}</h4>
      <RestoreFlow initialPackage={restoreSeed} notify={notify} onRestored={onRestored}/>
    </div>

    <div className="recovery-subsection">
      <div className="recovery-subhead">
        <div>
          <h4>{bt('3. Qwen 账本月汇总（只读）','3. Qwen Monthly Ledger (Read-only)')}</h4>
          <small className="muted">{bt('永久保留月汇总；供应商未返回费用字段时不猜测价格。','Permanent monthly totals; estimated cost stays empty when provider omits billing evidence.')}</small>
        </div>
        <button type="button" className="quiet" disabled={ledgerLoading} onClick={()=>void loadLedger()}>
          <RefreshCw size={14}/>{ledgerLoading?bt('刷新中…','Refreshing…'):bt('刷新','Refresh')}
        </button>
      </div>
      {ledgerError?<p className="error-box" role="alert">{ledgerError}</p>:months.length===0?<p className="muted">{bt('暂无 Qwen 调用月汇总记录（水彩 AI 仅在你主动点击时才产生本地账本记录）。','No Qwen monthly ledger records yet.')}</p>:<div className="recovery-ledger-wrap">
        <table className="recovery-ledger-table">
          <thead>
            <tr>
              <th>{bt('月份','Month')}</th>
              <th>{bt('调用数','Calls')}</th>
              <th>{bt('成功 / 失败 / 未知','OK / Fail / Unk')}</th>
              <th>{bt('模型','Models')}</th>
              <th>{bt('估算费用','Est. Cost')}</th>
            </tr>
          </thead>
          <tbody>
            {months.map(row=><tr key={row.month}>
              <td>{row.month}</td>
              <td>{row.calls}</td>
              <td>{row.succeeded} / {row.failed} / {row.unknown}</td>
              <td>{Object.entries(row.models||{}).map(([m,c])=>`${m}×${c}`).join(', ')||'—'}</td>
              <td>{formatMonthlyCost(row)}</td>
            </tr>)}
          </tbody>
        </table>
      </div>}
    </div>
  </section>;
}
