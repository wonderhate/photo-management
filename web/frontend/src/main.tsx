import React from 'react';
import {createRoot} from 'react-dom/client';
import {IS_BROWSER} from './runtime';
import {setStoredLang} from './i18n';
async function start(){
  const url=new URL(location.href),lang=url.searchParams.get('lang');
  if(lang==='zh'||lang==='en'){
    setStoredLang(lang);url.searchParams.delete('lang');history.replaceState(null,'',url);
  }
  if('serviceWorker' in navigator&&import.meta.env.PROD){void navigator.serviceWorker.register('/sw.js').catch(()=>{})}
  const storedTheme=localStorage.getItem('theme');
  document.documentElement.dataset.theme=storedTheme==='dark'||storedTheme==='light'?storedTheme:(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');
  if(IS_BROWSER){
    document.documentElement.dataset.runtime='browser';
    if(import.meta.env.VITE_PUBLIC_SHOWCASE==='true'&&url.searchParams.get('local')!=='1'){
      if(lang==='en'||lang==='zh'){url.pathname=lang==='en'?'/en/':'/';history.replaceState(null,'',url);}
      setStoredLang(url.pathname==='/en'||url.pathname.startsWith('/en/')?'en':'zh');
      const {default:PublicSite}=await import('./browser/PublicSite');createRoot(document.getElementById('root')!).render(<React.StrictMode><PublicSite/></React.StrictMode>);
    }else{const [{default:BrowserStart},{default:App},{installGlassInteractions}]=await Promise.all([import('./browser/Start'),import('./App'),import('./glass-interaction'),import('./liquid-glass.css')]);document.documentElement.dataset.material='liquid-glass';const disposeGlass=installGlassInteractions();if(import.meta.hot)import.meta.hot.dispose(disposeGlass);const zh=(lang==='zh'||lang==='en'?lang:(localStorage.getItem('lang')||'zh'))!=='en';const app=<BrowserStart><App/></BrowserStart>;createRoot(document.getElementById('root')!).render(<React.StrictMode>{import.meta.env.VITE_PUBLIC_SHOWCASE==='true'?<div className="showcase-local-frame"><nav className="showcase-return-bar" aria-label={zh?'返回官网':'Back to website'}><a className="showcase-return-brand" href={zh?'/':'/en/'}><span className="brand-dot" aria-hidden="true"/><b>Wonder</b><span>{zh?'光影集 / Lumina':'Lumina'}</span></a><div className="showcase-return-actions"><a className="showcase-return-home" href={zh?'/':'/en/'}>← {zh?'返回官网首页':'Back to home'}</a><a className="showcase-return-dl" href="/windows.html">{zh?'Windows 下载':'Windows download'}</a></div></nav>{app}</div>:app}</React.StrictMode>);}
  }else{const {default:App}=await import('./App');createRoot(document.getElementById('root')!).render(<React.StrictMode><App/></React.StrictMode>);}
}
void start();
