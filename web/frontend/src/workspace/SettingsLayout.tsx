import type {ReactNode} from 'react';
import {bt} from '../browser/text';

export interface SettingsGroup {id:'general'|'library'|'ai'|'shortcuts'|'backup';content:ReactNode}
const labels:Record<SettingsGroup['id'],[string,string]>={
  general:['常规','General'],library:['图库与存储','Library and storage'],ai:['AI 与扩展','AI and extensions'],
  shortcuts:['快捷键','Shortcuts'],backup:['备份与迁移','Backup and transfer'],
};
export default function SettingsLayout({groups,revision}:{groups:SettingsGroup[];revision?:number}){
  function show(id:string){
    const section=document.getElementById('settings-'+id);if(!section)return;
    section.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth',block:'start'});
    section.focus({preventScroll:true});
  }
  return <div className="settings-layout"><nav className="settings-nav" aria-label={bt('设置分区','Settings sections')}>{groups.map(group=><button type="button" className="quiet" key={group.id} onClick={()=>show(group.id)}>{bt(...labels[group.id])}</button>)}</nav>
    <div className="settings-page" data-revision={revision}>{groups.map(group=><section className="settings-group" key={group.id} id={'settings-'+group.id} tabIndex={-1} aria-labelledby={'settings-'+group.id+'-title'}><h2 id={'settings-'+group.id+'-title'}>{bt(...labels[group.id])}</h2>{group.content}</section>)}</div></div>;
}
