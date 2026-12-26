import {useEffect,useRef} from 'react';
import DownloadLink from '../media/DownloadLink';
import {api,message} from '../api';
import {bt} from '../browser/text';
import {t} from '../i18n';
import {IS_BROWSER} from '../runtime';
import type {Job} from '../types';
import {jobAutoDismiss,jobProgressMeta} from './core-flow';

interface JobPanelProps {job:Job;expanded:boolean;pollError:string;notify:(text:string)=>void;onToggle:()=>void;onRetryPoll:()=>void;onJob:(job:Job)=>void;onViewImported:()=>void;onRetryImport:()=>void;onClose:()=>void}
const DISMISS_DELAY=6000;
export default function JobPanel({job,expanded,pollError,notify,onToggle,onRetryPoll,onJob,onViewImported,onRetryImport,onClose}:JobPanelProps){
  const panel=useRef<HTMLElement|null>(null),close=useRef(onClose);close.current=onClose;
  const dismiss=jobAutoDismiss(job)&&!pollError;
  // A clean result leaves on its own; problems and downloads wait for the user.
  useEffect(()=>{
    if(!dismiss)return;
    const timer=setInterval(()=>{if(!panel.current?.matches(':hover,:focus-within'))close.current();},DISMISS_DELAY);
    return()=>clearInterval(timer);
  },[job.id,dismiss]);
  const meta=jobProgressMeta(job);
  const counting=IS_BROWSER&&job.kind==='import'&&(job.status==='queued'||job.status==='running'&&job.phase==='scanning');
  return <aside ref={panel} className={'job-panel '+(expanded?'expanded':'')} aria-label={t(job.kind==='import'?'照片导入':'水印导出')}><button className="job-summary" onClick={()=>onToggle()}><span>{t(job.kind==='import'?'照片导入':'水印导出')}{job.phase==='previews'?' · '+t('生成预览'):''} · {t(job.status==='completed'?'已完成':job.status==='failed'?'失败':job.status==='cancelled'?'已取消':job.status==='interrupted'?'已中断':'处理中')}</span><b>{counting?bt('正在统计照片…','Counting photos…'):<>{meta.percent!==null?meta.percent+'% · ':''}{meta.processed} / {meta.total}</>}</b>{meta.percent!==null&&<span className="job-summary-bar" aria-hidden="true"><i style={{width:meta.percent+'%'}}/></span>}</button>{expanded&&<div className="job-body"><progress value={counting||meta.indeterminate?undefined:meta.processed} max={meta.total||1}/><p>{t('成功')} {job.success} · {t('跳过')} {job.skipped} · {t('失败')} {job.failed}</p>{!!job.preview_failed&&<p className="muted">{t('预览失败 {0}；已登记照片保留，可再次导入补齐。',{0:job.preview_failed})}</p>}<small className="job-current">{t(job.current)}</small>{pollError&&<p className="error-box" role="alert">{bt('进度同步中断：','Progress sync interrupted: ')}{pollError}<button type="button" onClick={onRetryPoll}>{bt('重新同步','Sync again')}</button></p>}{job.error&&<p className="error-box" role="alert">{message(job.error)}</p>}{job.errors.length>0&&<details><summary>{t('查看错误')}</summary>{job.errors.map((error,i)=><p key={i} className="muted">{message(error)}</p>)}</details>}{job.results.length>0&&<div className="job-results">{job.results.map(result=><DownloadLink key={result.url} href={result.url} download={result.file_name}>{result.file_name} ↗</DownloadLink>)}</div>}<div className="job-actions">{meta.active?<button className="danger" onClick={()=>api<Job>('/jobs/'+job.id+'/cancel','POST').then(onJob).catch(e=>notify(message(e)))}>{t('取消任务')}</button>:<>{meta.completedImport&&<button className="primary" onClick={onViewImported}>{bt('查看已导入照片','View imported photos')}</button>}{meta.canRetryImport&&<button className="primary" onClick={onRetryImport}>{bt('重试导入','Retry import')}</button>}<button onClick={onClose}>{t('关闭任务')}</button></>}</div></div>}</aside>;
}
