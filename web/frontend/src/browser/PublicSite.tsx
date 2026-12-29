import {useEffect,useMemo,useRef,useState} from 'react';
import {Aperture,ArrowLeft,ArrowRight,ArrowUpRight,Check,Copy,Download,Github,Info,Moon,Pause,Play,Search,Sun,X,ZoomIn,ZoomOut} from 'lucide-react';
import {getLang,setStoredLang,type Lang} from '../i18n';
import {loadPortfolio,type Portfolio,type PortfolioSections,type PublicPhoto,type SectionKey} from './portfolio';
import {publicProfile} from './public-profile';
import release from './windows-release.json';
import './public-site.css';
import './public-home.css';

type Translate=(zh:string,en:string)=>string;
type RatioFilter='all'|'land'|'port'|'sq';
const HOME_SECTIONS=['works','lumina','download','about'];

function readRoute(){
  const hash=location.hash.slice(1)||'/',index=hash.indexOf('?');
  const path=index<0?hash:hash.slice(0,index),anchor=path.replace(/^\/#/,'');
  const section=HOME_SECTIONS.includes(anchor)?anchor:'';
  return {
    path:section?'/':path,
    section,
    photo:new URLSearchParams(index<0?'':hash.slice(index+1)).get('photo')||new URLSearchParams(location.search).get('photo')||'',
  };
}
function photoTitle(photo:PublicPhoto,t:Translate){return photo.title||t('未命名作品','Untitled photograph');}
function classifyRatio(photo:PublicPhoto):Exclude<RatioFilter,'all'>{
  const r=photo.width/Math.max(1,photo.height);
  if(r>1.05)return 'land';
  if(r<0.95)return 'port';
  return 'sq';
}
const pad=(n:number)=>String(n).padStart(2,'0');

function Picture({photo,t,full=false,eager=false}:{photo:PublicPhoto;t:Translate;full?:boolean;eager?:boolean}){
  const [failed,setFailed]=useState(0);
  const first=full?photo.src:photo.thumbnail,second=full?photo.thumbnail:photo.src;
  return <span className="public-image" style={{aspectRatio:`${photo.width} / ${photo.height}`}}>
    {failed<2?<img src={failed?second:first} width={photo.width} height={photo.height} alt={photoTitle(photo,t)} loading={eager?'eager':'lazy'} fetchPriority={eager?'high':'auto'} decoding="async" onError={()=>setFailed(n=>first===second?2:n+1)}/>:<span className="public-image-error" role="img" aria-label={`${photoTitle(photo,t)} — ${t('图片暂不可用','Image unavailable')}`}><Aperture size={32}/><span>{t('图片暂不可用','Image unavailable')}</span></span>}
  </span>;
}

function Lightbox({photo,photos,t,onSelect,onClose}:{photo:PublicPhoto;photos:PublicPhoto[];t:Translate;onSelect:(id:string)=>void;onClose:()=>void}){
  const dialog=useRef<HTMLDialogElement>(null),closeButton=useRef<HTMLButtonElement>(null),strip=useRef<HTMLDivElement>(null);
  const [zoom,setZoom]=useState(false),[info,setInfo]=useState(false),[revision,setRevision]=useState(0);
  const index=photos.findIndex(p=>p.id===photo.id);
  const step=(delta:number)=>onSelect(photos[(index+delta+photos.length)%photos.length].id);
  useEffect(()=>{
    const node=dialog.current!,previous=document.activeElement as HTMLElement|null,overflow=document.body.style.overflow;
    node.showModal();closeButton.current?.focus();document.body.style.overflow='hidden';
    return()=>{node.close();document.body.style.overflow=overflow;if(previous?.isConnected)previous.focus({preventScroll:true});};
  },[]);
  useEffect(()=>{setZoom(false);setRevision(0);strip.current?.querySelector('[aria-current="true"]')?.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});},[photo.id]);
  return <dialog ref={dialog} className="public-lightbox" aria-labelledby="public-photo-title" aria-describedby="public-lightbox-help" onCancel={e=>{e.preventDefault();onClose();}} onKeyDown={e=>{
    if(e.key==='Tab'){
      const controls=Array.from(dialog.current!.querySelectorAll<HTMLElement>('button:not(:disabled), [tabindex="0"]')).filter(node=>node.getClientRects().length>0);
      const first=controls[0],last=controls[controls.length-1];
      if(e.shiftKey&&document.activeElement===first){e.preventDefault();last?.focus();}
      else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first?.focus();}
    }
    if(!e.altKey&&!e.ctrlKey&&!e.metaKey&&(e.key==='ArrowLeft'||e.key==='ArrowRight')){e.preventDefault();if(photos.length>1)step(e.key==='ArrowLeft'?-1:1);}
  }}>
    <header className="public-lightbox-bar"><div><h2 id="public-photo-title">{photoTitle(photo,t)}</h2><span aria-live="polite">{index+1} / {photos.length}</span></div><div className="public-actions">
      <button onClick={()=>setZoom(v=>!v)} aria-pressed={zoom} aria-label={t(zoom?'缩小至适合窗口':'放大照片',zoom?'Fit photograph':'Zoom photograph')}>{zoom?<ZoomOut/>:<ZoomIn/>}</button>
      <button onClick={()=>setInfo(v=>!v)} aria-expanded={info} aria-controls="public-photo-info" aria-label={t('照片信息','Photo information')}><Info/></button>
      <button ref={closeButton} onClick={onClose} aria-label={t('关闭照片','Close photograph')}><X/></button>
    </div></header>
    <p id="public-lightbox-help" className="public-sr-only">{t('左右方向键切换照片，Escape 关闭。放大后可滚动查看。','Use left and right arrows to change photographs, Escape to close. Scroll to explore when zoomed.')}</p>
    <div className={'public-lightbox-body'+(info?' has-info':'')}>
      <div className={'public-lightbox-stage'+(zoom?' is-zoomed':'')} tabIndex={0} aria-label={t('照片画布','Photograph canvas')}><Picture key={`${photo.id}-${revision}`} photo={photo} t={t} full eager/></div>
      {info&&<aside id="public-photo-info" className="public-photo-info"><h3>{photoTitle(photo,t)}</h3>{photo.description&&<p>{photo.description}</p>}<dl><dt>{t('尺寸','Dimensions')}</dt><dd>{photo.width} × {photo.height}</dd></dl>{photo.tags.length>0&&<ul aria-label={t('标签','Tags')}>{photo.tags.map((tag,i)=><li key={i}>{tag}</li>)}</ul>}<button onClick={()=>setRevision(n=>n+1)}>{t('重新加载图片','Reload image')}</button></aside>}
    </div>
    <div className="public-lightbox-navigation"><button disabled={photos.length<2} onClick={()=>step(-1)} aria-label={t('上一张照片','Previous photograph')}><ArrowLeft/></button><span>{t('左右方向键浏览 · Esc 关闭','Arrow keys to browse · Esc to close')}</span><button disabled={photos.length<2} onClick={()=>step(1)} aria-label={t('下一张照片','Next photograph')}><ArrowRight/></button></div>
    <div ref={strip} className="public-thumbnails" aria-label={t('照片缩略图','Photo thumbnails')}>{photos.map((p,i)=><button key={p.id} aria-label={`${i+1}. ${photoTitle(p,t)}`} aria-current={p.id===photo.id?'true':undefined} onClick={()=>onSelect(p.id)}><Picture photo={p} t={t}/>{p.id===photo.id&&<Check size={14}/>}</button>)}</div>
  </dialog>;
}

export default function PublicSite(){
  const [portfolio,setPortfolio]=useState<Portfolio|null>(null),[status,setStatus]=useState<'loading'|'ready'|'error'>('loading'),[revision,setRevision]=useState(0);
  const [route,setRoute]=useState(readRoute),[search,setSearch]=useState(''),[ratioFilter,setRatioFilter]=useState<RatioFilter>('all');
  const [active,setActive]=useState(0),[playing,setPlaying]=useState(()=>!matchMedia('(prefers-reduced-motion: reduce)').matches);
  const [lang,setLang]=useState<Lang>(()=>{try{return getLang();}catch{return 'zh';}});
  const [theme,setTheme]=useState<'light'|'dark'>(()=>{try{const s=localStorage.getItem('theme');return s==='light'||s==='dark'?s:(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');}catch{return 'dark';}});
  const [reduced,setReduced]=useState(()=>matchMedia('(prefers-reduced-motion: reduce)').matches);
  const [stuck,setStuck]=useState(false),[copied,setCopied]=useState(false);

  const main=useRef<HTMLElement>(null),openedHere=useRef(false),previousPath=useRef(route.path);
  const heroRef=useRef<HTMLElement>(null),filmScrollRef=useRef<HTMLDivElement>(null),filmTrackRef=useRef<HTMLDivElement>(null),filmFillRef=useRef<HTMLElement>(null),filmIdxRef=useRef<HTMLSpanElement>(null);

  const t:Translate=(zh,en)=>lang==='en'?en:zh;
  const profile=publicProfile[lang],creator=release.developer;
  const version=release.displayVersion||release.version;
  const installer=release.files.find(f=>f.kind==='installer')!;
  const zip=release.files.find(f=>f.kind==='zip')!;
  const downloadBase=release.baseUrl;
  const aboutHref=lang==='en'?'/en/about/':'/about/',projectHref=lang==='en'?'/en/lumina/':'/lumina/';
  const localHref=(path='/')=>'/?local=1&lang='+lang+'#'+path;
  const demoHref='/?local=1&demo=1&lang='+lang+'#/';

  useEffect(()=>{let alive=true;setStatus('loading');loadPortfolio().then(value=>{if(alive){setPortfolio(value);setStatus('ready');setActive(0);}}).catch(()=>{if(alive)setStatus('error');});return()=>{alive=false};},[revision]);
  useEffect(()=>{const change=()=>setRoute(readRoute());window.addEventListener('hashchange',change);window.addEventListener('popstate',change);return()=>{window.removeEventListener('hashchange',change);window.removeEventListener('popstate',change);};},[]);
  useEffect(()=>{document.documentElement.dataset.theme=theme;const mq=matchMedia('(prefers-color-scheme: light)');const onChange=()=>{try{if(!localStorage.getItem('theme'))setTheme(mq.matches?'light':'dark');}catch{}};mq.addEventListener('change',onChange);return()=>mq.removeEventListener('change',onChange);},[theme]);
  useEffect(()=>{document.documentElement.lang=lang;setStoredLang(lang);document.title=profile.title;for(const [selector,value]of [['meta[name="description"]',profile.description],['meta[property="og:title"]',profile.title],['meta[property="og:description"]',profile.description]])document.querySelector(selector)?.setAttribute('content',value);document.querySelector('link[rel="canonical"]')?.setAttribute('href','https://photomanagement.online'+(lang==='en'?'/en/':'/'));},[lang]);
  useEffect(()=>{const media=matchMedia('(prefers-reduced-motion: reduce)'),change=()=>{setReduced(media.matches);if(media.matches)setPlaying(false);};media.addEventListener('change',change);return()=>media.removeEventListener('change',change);},[]);
  useEffect(()=>{if(previousPath.current!==route.path){previousPath.current=route.path;setSearch('');setRatioFilter('all');openedHere.current=false;window.scrollTo({top:0,behavior:'instant'});main.current?.focus({preventScroll:true});}},[route.path]);

  const sec:PortfolioSections|undefined=portfolio?.sections;
  const copy=(key:SectionKey,zh:string,en:string)=>lang==='en'?en:(sec?.[key]?.trim()||zh);
  const heroCustomTitle=lang==='en'?'':sec?.heroTitle?.trim()||'';
  const heroIntroText=lang==='en'?profile.bio:(sec?.heroBio?.trim()||(portfolio?.intro?.trim()&&portfolio.intro.trim()!=='追光，也收藏时光。'?portfolio.intro.trim():profile.bio));
  const photos=portfolio?.photos||[];
  const byId=useMemo(()=>new Map(photos.map(p=>[p.id,p])),[portfolio]);
  const featured=useMemo(()=>{const selected=(portfolio?.featuredIds||[]).flatMap(id=>byId.get(id)?[byId.get(id)!]:[]);return selected.length||portfolio?.coverIds!==undefined?selected:photos.slice(0,12);},[portfolio,byId]);
  const reelPhotos=useMemo(()=>featured.slice(0,12),[featured]);
  const allOrdered=useMemo(()=>{
    const seen=new Set<string>(),out:PublicPhoto[]=[];
    for(const id of [...(portfolio?.featuredIds||[]),...photos.map(p=>p.id)]){
      const p=byId.get(id);if(p&&!seen.has(id)){seen.add(id);out.push(p);}
    }
    return out;
  },[portfolio,photos,byId]);
  const bentoOrder=useMemo(()=>{
    const explicit=(portfolio?.galleryIds||[]).flatMap(id=>byId.get(id)?[byId.get(id)!]:[]);
    if(explicit.length)return explicit.slice(0,10);
    if(allOrdered.length<=3)return allOrdered;
    const land=allOrdered.filter(p=>p.width>=p.height),port=allOrdered.filter(p=>p.height>p.width);
    const chosen=[land[0],port[0],land[1],land[2],land[3],land[4],land[5],port[1],land[6],port[2]].filter((p):p is PublicPhoto=>!!p);
    const used=new Set(chosen.map(p=>p.id));
    for(const p of allOrdered){if(chosen.length>=10)break;if(!used.has(p.id)){chosen.push(p);used.add(p.id);}}
    return chosen.slice(0,10);
  },[portfolio,allOrdered,byId]);
  const marqueePhotos=useMemo(()=>{
    const explicit=(portfolio?.marqueeIds||[]).flatMap(id=>byId.get(id)?[byId.get(id)!]:[]);
    return explicit.length?explicit:photos;
  },[portfolio,photos,byId]);
  const covers=portfolio?.coverIds?.flatMap(id=>byId.get(id)?[byId.get(id)!]:[])??featured.slice(0,6);
  const hero=covers[active%Math.max(covers.length,1)];

  const home=route.path==='/';
  const isGallery=route.path==='/gallery'||route.path==='/albums';
  const album=portfolio?.albums.find(a=>route.path===`/albums/${encodeURIComponent(a.id)}`);
  const isPhotos=route.path==='/photos'||!!album;
  const validPage=home||isGallery||isPhotos;
  const staticFilm=reelPhotos.length<=3;

  useEffect(()=>{
    const onScroll=()=>{
      if(!home||!heroRef.current){setStuck(true);return;}
      setStuck(heroRef.current.getBoundingClientRect().bottom<=84);
    };
    onScroll();window.addEventListener('scroll',onScroll,{passive:true});window.addEventListener('resize',onScroll,{passive:true});
    return()=>{window.removeEventListener('scroll',onScroll);window.removeEventListener('resize',onScroll);};
  },[home,status]);

  useEffect(()=>{if(!playing||reduced||covers.length<2||!home||route.photo)return;const timer=setInterval(()=>{if(!document.hidden)setActive(n=>(n+1)%covers.length);},6500);return()=>clearInterval(timer);},[playing,reduced,covers.length,home,route.photo]);
  useEffect(()=>{if(status!=='ready'||!route.section)return;const frame=requestAnimationFrame(()=>document.getElementById(route.section)?.scrollIntoView({block:'start',behavior:reduced?'instant':'smooth'}));return()=>cancelAnimationFrame(frame);},[status,route.section,reduced]);

  useEffect(()=>{
    if(status!=='ready')return;
    const nodes=Array.from(document.querySelectorAll<HTMLElement>('.public-showcase .rv'));if(!nodes.length)return;
    if(reduced||!('IntersectionObserver'in window)){nodes.forEach(node=>node.classList.add('in'));return;}
    const io=new IntersectionObserver(entries=>{for(const entry of entries)if(entry.isIntersecting){entry.target.classList.add('in');io.unobserve(entry.target);}},{rootMargin:'0px 0px -6% 0px',threshold:.08});
    nodes.forEach(node=>io.observe(node));
    return()=>io.disconnect();
  },[status,reduced,route.path]);

  useEffect(()=>{
    if(!home||status!=='ready'||staticFilm)return;
    const scrollWrap=filmScrollRef.current,track=filmTrackRef.current;if(!scrollWrap||!track)return;
    let ticking=false;
    const update=()=>{
      ticking=false;
      if(reduced||window.innerWidth<768){track.style.transform='';return;}
      const rect=scrollWrap.getBoundingClientRect();
      const total=Math.max(1,scrollWrap.offsetHeight-window.innerHeight);
      const prog=Math.min(1,Math.max(0,-rect.top/total));
      const maxShift=Math.max(0,track.scrollWidth-window.innerWidth);
      track.style.transform=`translate3d(${-prog*maxShift}px,0,0)`;
      if(filmFillRef.current)filmFillRef.current.style.transform=`scaleX(${prog})`;
      if(filmIdxRef.current){
        const cur=Math.min(reelPhotos.length,Math.max(1,Math.round(prog*(reelPhotos.length-1))+1));
        filmIdxRef.current.textContent=`${pad(cur)} / ${pad(reelPhotos.length)}`;
      }
    };
    const onScroll=()=>{if(!ticking){ticking=true;requestAnimationFrame(update);}};
    update();window.addEventListener('scroll',onScroll,{passive:true});window.addEventListener('resize',onScroll,{passive:true});
    return()=>{window.removeEventListener('scroll',onScroll);window.removeEventListener('resize',onScroll);};
  },[home,status,reduced,staticFilm,reelPhotos.length]);

  const source=album?album.photoIds.flatMap(id=>byId.get(id)?[byId.get(id)!]:[]):photos;
  const query=search.trim().toLocaleLowerCase();
  const searched=source.filter(p=>[p.title,p.description,...p.tags].some(value=>value.toLocaleLowerCase().includes(query)));
  const ratioCounts=useMemo(()=>({
    all:source.length,
    land:source.filter(p=>classifyRatio(p)==='land').length,
    port:source.filter(p=>classifyRatio(p)==='port').length,
    sq:source.filter(p=>classifyRatio(p)==='sq').length,
  }),[source]);
  const visible=ratioFilter==='all'?searched:searched.filter(p=>classifyRatio(p)===ratioFilter);
  const selected=byId.get(route.photo);
  const lightboxPhotos=selected&&visible.some(p=>p.id===selected.id)?visible:photos;

  function navigatePhoto(id:string,replace=false){
    const url=new URL(location.href);url.searchParams.delete('photo');url.hash=route.path+(id?'?'+new URLSearchParams({photo:id}).toString():'');
    if(replace)history.replaceState(null,'',url);else history.pushState(null,'',url);
    setRoute(readRoute());
  }
  function switchLanguage(){const next=lang==='zh'?'en':'zh';setLang(next);const url=new URL(location.href);url.pathname=next==='en'?'/en/':'/';history.replaceState(null,'',url);}
  function openPhoto(id:string){openedHere.current=true;navigatePhoto(id);}
  function closePhoto(){if(openedHere.current){openedHere.current=false;history.back();}else navigatePhoto('',true);}
  function pageHref(path:string){const url=new URL(location.href);url.searchParams.delete('photo');url.hash=path;return url.pathname+url.search+url.hash;}
  function sectionHref(id:string){const url=new URL(location.href);url.searchParams.delete('photo');url.hash=id;return url.pathname+url.search+url.hash;}
  async function copyQQ(){
    try{await navigator.clipboard.writeText(creator.qq);}
    catch{const field=document.createElement('textarea');field.value=creator.qq;document.body.appendChild(field);field.select();try{document.execCommand('copy');}catch{}field.remove();}
    setCopied(true);setTimeout(()=>setCopied(false),2000);
  }
  function tilt(e:React.PointerEvent<HTMLButtonElement>){
    if(reduced)return;
    const node=e.currentTarget,r=node.getBoundingClientRect();
    const x=(e.clientX-r.left)/r.width-0.5,y=(e.clientY-r.top)/r.height-0.5;
    node.style.setProperty('--rx',`${(-y*5.5).toFixed(2)}deg`);
    node.style.setProperty('--ry',`${(x*5.5).toFixed(2)}deg`);
  }
  function untilt(e:React.PointerEvent<HTMLButtonElement>){
    e.currentTarget.style.setProperty('--rx','0deg');
    e.currentTarget.style.setProperty('--ry','0deg');
  }
  function collections(){
    const albums=portfolio?.albums||[];
    return albums.length?<div className="public-collections">{albums.map((a,i)=>{const cover=a.photoIds.map(id=>byId.get(id)).find(Boolean);return <a className="public-collection" key={a.id} href={pageHref('/albums/'+encodeURIComponent(a.id))}>{cover?<Picture photo={cover} t={t}/>:<div className="public-collection-placeholder"><Aperture size={64}/></div>}<span className="public-collection-index num">{pad(i+1)}</span><div className="public-collection-copy"><h3>{a.title||t('未命名影集','Untitled collection')}</h3>{a.description&&<p>{a.description}</p>}<small className="num">{a.photoIds.filter(id=>byId.has(id)).length} {t('张照片','photographs')}</small></div><ArrowUpRight className="public-collection-arrow"/></a>;})}</div>:<div className="public-empty"><p>{t('影集正在酝酿中，先去看看作品吧。','Collections are on their way. Explore the photographs meanwhile.')}</p><a href={pageHref('/photos')}>{t('浏览作品','Explore photographs')} <ArrowUpRight size={16}/></a></div>;
  }

  const mqHalf=Math.max(1,Math.ceil(marqueePhotos.length/2));
  const mqTop=marqueePhotos.slice(0,mqHalf),mqBottom=marqueePhotos.slice(mqHalf).length?marqueePhotos.slice(mqHalf):marqueePhotos;
  const ratioButtons=([
    ['all',t(`全部 ${ratioCounts.all}`,`All ${ratioCounts.all}`)],
    ['land',t(`横幅 ${ratioCounts.land}`,`Landscape ${ratioCounts.land}`)],
    ['port',t(`竖幅 ${ratioCounts.port}`,`Portrait ${ratioCounts.port}`)],
    ['sq',t(`方幅 ${ratioCounts.sq}`,`Square ${ratioCounts.sq}`)],
  ] as [RatioFilter,string][]).filter(([id])=>id==='all'||ratioCounts[id]>0);

  return <div className={'public-site public-showcase'+(home?' public-home':'')} data-theme={theme} lang={lang}>
    <a className="public-skip" href="#public-main" onClick={e=>{e.preventDefault();main.current?.focus();main.current?.scrollIntoView();}}>{t('跳到主要内容','Skip to content')}</a>
    <header className="hdr" data-stuck={(!home||stuck)||undefined}>
      <div className="hdr-in">
        <a className="home-brand" href={pageHref('/')} aria-label={t('Wonder · 光影集 — 回到首页','Wonder · Lumina — back to the homepage')}><span className="brand-dot" aria-hidden="true"/><b>Wonder</b><span>{t('光影集 / Lumina','Lumina')}</span></a>
        <nav className="nav" aria-label={t('主导航','Main navigation')}>
          <a href={pageHref('/')} aria-current={home?'page':undefined}>{t('首页','Home')}</a>
          <a href={pageHref('/gallery')} aria-current={isGallery?'page':undefined}>{t('精选画廊','Gallery')}</a>
          <a href={pageHref('/photos')} aria-current={isPhotos?'page':undefined}>{t('全部作品','All Photos')}</a>
        </nav>
        <div className="tools">
          <button className="icon-btn" type="button" onClick={()=>{const next=theme==='dark'?'light':'dark';try{localStorage.setItem('theme',next);}catch{}setTheme(next);}} aria-label={t(theme==='dark'?'切换到亮色主题':'切换到暗色主题',theme==='dark'?'Switch to light theme':'Switch to dark theme')}>{theme==='dark'?<Sun size={17}/>:<Moon size={17}/>}</button>
          <button className="lang" type="button" onClick={switchLanguage} aria-label={t('切换到英文','Switch to English')}>{lang==='zh'?'EN':'中文'}</button>
        </div>
      </div>
    </header>

    <main id="public-main" ref={main} tabIndex={-1} className={home?'':'inner-main'}>
      {status==='loading'?<section className="public-state" role="status" aria-live="polite"><Aperture size={44}/><h1>{t('正在展开光影…','Opening the journal…')}</h1><p>{t('作品即将呈现。','The photographs will be here in a moment.')}</p></section>:status==='error'?<section className="public-state" role="alert"><Aperture size={44}/><h1>{t('暂时无法读取作品','Unable to load the photographs')}</h1><p>{t('请检查网络连接，或稍后重试。','Check your connection or try again in a moment.')}</p><button onClick={()=>setRevision(n=>n+1)}>{t('重试','Try again')}</button></section>:<>
        {home&&<>
          <section className={'hero'+(playing?'':' is-paused')} id="hero" ref={heroRef} aria-labelledby="hero-title">
            <div className="hero-slides" aria-hidden="true">
              {covers.length>0?covers.map((p,i)=><div key={p.id} className={'hero-slide'+(i===active%covers.length?' is-active':'')}><img src={p.src} alt={photoTitle(p,t)} width={p.width} height={p.height} fetchPriority={i===0?'high':'auto'} loading={i<2?'eager':'lazy'} decoding="async"/></div>):<span className="hero-placeholder"><Aperture size={200} strokeWidth={.4}/></span>}
            </div>
            <div className="hero-grain" aria-hidden="true"/>
            <div className="hero-in">
              <p className="hero-eyebrow">{t('WONDER · 摄影与光影集','WONDER · PHOTOGRAPHY & LUMINA')}{covers.length>0&&<span className="num"> · {pad(active%covers.length+1)} / {pad(covers.length)}</span>}</p>
              <h1 id="hero-title">{heroCustomTitle?heroCustomTitle:<>{t('追光，也收藏','Chasing light, ')}<em>{t('时光','keeping time')}</em>{t('。','.')}</>}</h1>
              <p className="lede">{heroIntroText}</p>
              <div className="cta-row">
                <a className="btn btn-primary btn-shine" href={pageHref('/gallery')}>{t('进入精选画廊','Explore gallery')}<ArrowRight size={16}/></a>
                <a className="btn btn-beam" href={pageHref('/photos')}><span className="btn-beam-in">{t(`浏览全部作品 (${photos.length})`,`All ${photos.length} photographs`)}<ArrowRight size={15}/></span></a>
                <a className="btn btn-ghost" href={localHref()}>{t('打开浏览器工具','Open browser tools')}<ArrowUpRight size={16}/></a>
              </div>
              <p className="entry-support">{t('管理自己的照片：电脑 Chrome / Edge · 本地处理 · 首次需选择数据目录。','For your own photos: desktop Chrome / Edge · local processing · choose a data folder to begin.')} <a href={demoHref}>{t('用示例体验','Try the sample')}<ArrowUpRight size={14}/></a> · <a href={sectionHref('download')}>{t(`Windows ${version} 下载`,`Download Windows ${version}`)}</a></p>
              <div className="hero-stats">
                <div><div className="stat-b num">{t(`${photos.length} 张`,`${photos.length}`)}</div><div className="stat-l">{t('馆藏摄影作品','Published photographs')}</div></div>
                <div><div className="stat-b num">{t(`${portfolio?.albums.length||0} 个`,`${portfolio?.albums.length||0}`)}</div><div className="stat-l">{t('编辑主题系列','Curated photo series')}</div></div>
                <div><div className="stat-b num">{t('本地','Local')}</div><div className="stat-l">{t('原片只读不上传','Originals read-only')}</div></div>
              </div>
              <div className="hero-foot">
                <div className="reel-bar">
                  {covers.length>1&&<button className="reel-btn" type="button" onClick={()=>setPlaying(v=>!v)} aria-pressed={!playing} aria-label={t(playing?'暂停封面轮播':'播放封面轮播',playing?'Pause cover slideshow':'Play cover slideshow')}>{playing?<Pause size={15}/>:<Play size={15}/>}</button>}
                  {covers.length>1&&<div className="reel-dots" role="tablist" aria-label={t('切换封面作品','Switch cover photograph')}>{covers.map((p,i)=><button key={p.id} type="button" role="tab" className="reel-dot" aria-current={i===active%covers.length?'true':undefined} aria-label={`${i+1}: ${photoTitle(p,t)}`} onClick={()=>setActive(i)}/>)}</div>}
                  {hero?<button className="credit" type="button" onClick={()=>openPhoto(hero.id)}>{t('封面 · ','Cover · ')}{photoTitle(hero,t)}</button>:<span className="credit">{t('光影集 / Lumina','Lumina')}</span>}
                </div>
                <span className="scroll-cue"><i aria-hidden="true"/>{t('下滑放映胶片带','Scroll for the filmstrip')}</span>
              </div>
            </div>
          </section>

          <section className="filmstrip-sec" id="works" aria-labelledby="works-title">
            <div className="wrap filmstrip-head">
              <div className="sec-head rv" style={{marginBottom:0}}>
                <p className="eyebrow">01 / {t('精选胶片带','SELECTED REEL')}</p>
                <h2 className="sec-h2" id="works-title">{copy('worksTitle','精选摄影作品','Selected photographs')}</h2>
                <p className="sec-sub">{copy('worksSubtitle','金色玻璃、砖石立面、晚霞中的船，与水边的人影和灯火。点开任意画幅查看大图。','Golden glass, stone façades, a boat against the evening sky, and people and lights beside the water. Open any frame to take a closer look.')}</p>
              </div>
              <span className="stat-line num">{t(`${reelPhotos.length} 张精选 · ${photos.length} 张馆藏`,`${reelPhotos.length} curated · ${photos.length} total`)}</span>
            </div>
            <div className={'filmstrip-scroll'+(staticFilm?' is-static':'')} ref={filmScrollRef}>
              <div className="filmstrip-sticky">
                {!staticFilm&&<div className="film-sprockets" aria-hidden="true"/>}
                <div className="film-track" ref={filmTrackRef}>
                  {reelPhotos.map((photo,idx)=><button className={'frame'+(photo.height>photo.width?' is-tall':'')} key={photo.id} type="button" onClick={()=>openPhoto(photo.id)} aria-label={`${t('查看作品','View photograph')}: ${photoTitle(photo,t)}`}>
                    <span className="frame-media"><Picture photo={photo} t={t} eager={idx<3}/></span>
                    <span className="frame-meta"><b>{photoTitle(photo,t)}</b><span className="num">{pad(idx+1)} · {photo.width}×{photo.height}</span></span>
                  </button>)}
                </div>
                {!staticFilm&&<div className="film-sprockets" aria-hidden="true"/>}
                {!staticFilm&&<div className="wrap film-progress"><span className="num" ref={filmIdxRef}>01 / {pad(reelPhotos.length)}</span><div className="film-bar" aria-hidden="true"><i ref={filmFillRef}/></div><span>{t('滚动继续 · 点击画幅放大','Keep scrolling · Click to enlarge')}</span></div>}
              </div>
            </div>
            <div className="wrap filmstrip-cta">
              <p>{t('想继续看画廊编排、主题系列或按画幅浏览全部作品？','Want to explore curated layouts, themed series or every frame in the archive?')}</p>
              <div className="btn-row">
                <a className="btn btn-shine" href={pageHref('/gallery')}>{t('精选画廊与主题系列','Gallery & Series')}<ArrowRight size={15}/></a>
                <a className="btn btn-ghost" href={pageHref('/photos')}>{t(`浏览全部 ${photos.length} 张作品`,`Browse all ${photos.length} photos`)}<ArrowRight size={15}/></a>
              </div>
            </div>
          </section>

          <section className="stack-sec" id="lumina" aria-labelledby="lumina-title">
            <div className="wrap">
              <div className="sec-head rv" style={{marginInline:'auto',textAlign:'center'}}>
                <p className="eyebrow" style={{justifyContent:'center'}}>02 / {t('个人项目','PERSONAL PROJECT')}</p>
                <h2 className="sec-h2" id="lumina-title">{copy('luminaTitle','从一组照片，到一张可以分享的作品。','From a folder of photos to an image ready to share.')}</h2>
                <p className="sec-sub">{copy('luminaSubtitle','光影集 / Lumina 是管理自己照片的本地工具。整理影集、调整画面、添加署名，再导出新文件；原片留在原处。','Lumina is a local tool for your own photographs. Organize albums, adjust an image, add a signature and export a new file, keeping the original in place.')}</p>
              </div>
              <div className="stack-wrap">
                {[
                  ['LIBRARY',copy('luminaCard1Title','整理自己的照片','Organize your photographs'),copy('luminaCard1Body','导入照片，整理影集，按拍摄信息浏览和筛选。图库记录与作品保存在你授权的本地数据目录。','Import photographs, organize collections and browse or filter by shooting details. Records and creations live in the local folder you authorize.')],
                  ['DARKROOM',copy('luminaCard2Title','在光影暗房里继续创作','Keep creating in the darkroom'),copy('luminaCard2Body','查看照片分析，调整画面，尝试参考图仿色或受支持的 RAW 文件。兼容性受格式、设备和浏览器资源影响。','Analyze a photograph, adjust it, try color matching or work with supported RAW files. Compatibility depends on format, device and browser resources.')],
                  ['WATERMARK',copy('luminaCard3Title','为作品制作参数水印','Camera-settings watermarks'),copy('luminaCard3Body','选图、调整版式和署名，再导出一份新文件。拍摄参数取自照片可用的 EXIF，缺失的字段不会凭空补齐。','Pick a photograph, adjust the layout and signature, then export a new file. Shooting settings come from available EXIF; missing fields are not invented.')],
                ].map(([no,title,body],index)=><article className="stack-card" key={no} style={{'--si':index} as React.CSSProperties}>
                  <div className="stack-no num">{pad(index+1)}</div>
                  <div><span className="stack-k">{no}</span><h3>{title}</h3><p>{body}</p></div>
                </article>)}
              </div>
              <div className="btn-row" style={{justifyContent:'center',marginTop:34}}>
                <a className="btn btn-shine" href={demoHref}>{t('用示例体验','Try the sample')}<ArrowUpRight size={16}/></a>
                <a className="btn btn-ghost" href={localHref()}>{t('打开浏览器工具','Open browser tools')}<ArrowUpRight size={15}/></a>
                <a className="btn btn-ghost" href={projectHref}>{t('了解项目与边界','Project details')}</a>
              </div>
              <p className="stack-note">{t('日常图库和本地图像工具在浏览器内处理；可选的水彩与标题建议使用自行配置的云端服务，仅在确认后发送所选图片。','Everyday library and local image tools run in the browser; optional watercolor and title suggestions use a cloud service you configure and only send selected images after confirmation.')}</p>
            </div>
          </section>

          {/* Dual-channel enlarged download section */}
          <section className="download-sec" id="download" aria-labelledby="home-download-title">
            <div className="wrap">
              <div className="sec-head rv" style={{maxWidth:880}}>
                <p className="eyebrow">03 / {t('桌面端下载','DESKTOP DOWNLOAD')}</p>
                <h2 className="sec-h2" id="home-download-title">{copy('downloadTitle',`下载光影集 Windows ${version}`,`Download Lumina for Windows ${version}`)}</h2>
                <p className="sec-sub">{copy('downloadSubtitle','官网直接下载与 GitHub 开源发行分为两条清晰通道，按你的网络习惯任选其一；两个途径提供的是同一套已核对版本。','Choose either the official website download center or GitHub Releases — both deliver the exact same verified version.')}</p>
              </div>
              <div className="dl-grid">
                <article className="dl-card dl-direct rv">
                  <div className="dl-top">
                    <span className="dl-kicker"><Download size={15}/>{t('OFFICIAL WEBSITE · 官网直接下载','OFFICIAL WEBSITE · DIRECT')}</span>
                    <span className="dl-badge num">v{version}</span>
                  </div>
                  <h3>{copy('downloadDirectTitle','官网下载页与直连安装包','Official site & direct packages')}</h3>
                  <p className="dl-desc">{copy('downloadDirectDesc','前往完整下载页查看安装向导、SHA-256 校验值、浏览器版与桌面版功能对比以及历史 Linux 2.6.1 预览包；也可通过官网 HTTPS 镜像直接下载安装版或 ZIP 便携包。','Visit the full download page for setup guides, SHA-256 checksums, edition comparison and the historical Linux 2.6.1 preview — or grab the installer / ZIP directly from our HTTPS mirror.')}</p>
                  <ul className="dl-specs num">
                    <li>Windows 10 / 11 · x64</li>
                    <li>{t(`安装版 ${(installer.bytes/1024/1024).toFixed(1)} MiB`,`Installer ${(installer.bytes/1024/1024).toFixed(1)} MiB`)}</li>
                    <li>{t(`ZIP ${(zip.bytes/1024/1024).toFixed(1)} MiB`,`ZIP ${(zip.bytes/1024/1024).toFixed(1)} MiB`)}</li>
                  </ul>
                  <div className="dl-actions">
                    <a className="btn btn-primary btn-shine" href="/windows.html">{t('进入官网下载页','Open download page')}<ArrowRight size={16}/></a>
                    <a className="btn btn-ghost" href={downloadBase+installer.name} download={installer.name}><Download size={15}/>{t('下载安装版 (.exe)','Installer (.exe)')}</a>
                    <a className="btn btn-ghost" href={downloadBase+zip.name} download={zip.name}>{t('ZIP 便携版','ZIP package')}</a>
                  </div>
                  <p className="dl-note">{t('直连走官网 HTTPS 镜像（ai.photomanagement.online，支持断点续传），GitHub 作为备用；安装包未签名，下载后请核对 SHA-256。','Direct links use the official HTTPS mirror (ai.photomanagement.online, resumable) with GitHub as backup. The installer is unsigned — verify SHA-256 after download.')}</p>
                </article>

                <article className="dl-card dl-github rv">
                  <div className="dl-top">
                    <span className="dl-kicker"><Github size={15}/>{t('GITHUB · 开源发行页','GITHUB · RELEASES')}</span>
                    <span className="dl-badge num">Tag v{version}</span>
                  </div>
                  <h3>{copy('downloadGithubTitle','GitHub Releases 与源码仓库','GitHub Releases & repository')}</h3>
                  <p className="dl-desc">{copy('downloadGithubDesc',`在 GitHub 查看 v${version} 完整更新日志、下载安装包与 SHA256SUMS.txt 校验表、查阅历史发行版本，或通过 Issues 反馈建议与问题。`,`Read the v${version} changelog on GitHub, download packages and SHA256SUMS.txt, browse previous releases, or report issues.`)}</p>
                  <ul className="dl-specs num">
                    <li>wonderhate/photo-management</li>
                    <li>SHA256SUMS.txt</li>
                    <li>MIT / Open Source</li>
                  </ul>
                  <div className="dl-actions">
                    <a className="btn btn-beam" href={release.releaseUrl} target="_blank" rel="noopener noreferrer"><span className="btn-beam-in"><Github size={15}/>{t('打开 GitHub Releases','Open GitHub Releases')}<ArrowUpRight size={15}/></span></a>
                  </div>
                  <p className="dl-note">{t('官方唯一开源仓库，含完整历史发行版与自动化验证脚本。','Official repository with full release history and verification scripts.')}</p>
                </article>
              </div>
            </div>
          </section>

          <section className="sec" id="about" aria-labelledby="about-title">
            <div className="wrap">
              <div className="about-card rv">
                <div>
                  <p className="eyebrow">04 / {t('关于','ABOUT')}</p>
                  <h2 className="sec-h2" id="about-title">{copy('aboutTitle','先用作品认识我，也可以从一款小工具开始交流。','Meet me through the photographs, or start with a small tool.')}</h2>
                  <p className="about-copy">{copy('aboutCopy','这个网站是我的个人空间：分享喜欢的画面，也记录把想法做成实际项目的过程。开发过程中结合 AI 辅助完成实现，重点记录需求判断、功能整合、测试与上线维护的实际过程。','This is a personal space: photographs I like, and the process of turning ideas into working projects. AI assistance is used during implementation, while decisions, integration, testing and maintenance are documented here.')}</p>
                  <p className="quote">{copy('aboutQuote','一个清楚的反馈，往往比一个很大的数字更有用。','A clear piece of feedback is often more useful than a large number.')}</p>
                </div>
                <div className="contact">
                  <h3>{copy('contactTitle','认识一下，从一句你好开始。','Say hello.')}</h3>
                  <p>{copy('contactCopy','摄影、工具体验、个人项目，或一个具体的改进建议，都欢迎聊聊。添加时可以备注「来自光影集」。','Photographs, tool feedback, personal projects or a concrete improvement idea — all welcome. Mention Lumina when you add me.')}</p>
                  <div className="qq">
                    <div><span>{t('QQ','QQ')}</span><br/><b className="num">{creator.qq}</b></div>
                    <button className="copy" type="button" onClick={()=>void copyQQ()} data-done={copied||undefined}>{copied?<Check size={14}/>:<Copy size={14}/>}<span>{copied?t('已复制','Copied'):t('复制号码','Copy number')}</span></button>
                  </div>
                  <p className="contact-note">{t('请先描述问题，不必发送私人原图、文件路径或任何 API Key。','Describe the issue first; private originals, file paths and API keys are never needed.')}</p>
                </div>
              </div>
            </div>
          </section>
        </>}

        {isGallery&&<>
          <div className="page-bar">
            <div className="wrap page-bar-in">
              <div className="page-bar-left">
                <div className="page-bar-top">
                  <a className="btn btn-ghost" href={pageHref('/')}><ArrowLeft size={15}/>{t('返回首页','Back to home')}</a>
                  <span className="eyebrow">02 / {t('精选画廊与系列','GALLERY & SERIES')}</span>
                </div>
                <h1 className="page-h1">{copy('galleryTitle','精选画廊与主题系列','Curated gallery & series')}</h1>
                <p className="page-lead">{copy('gallerySubtitle','十格横竖混排 3D 轻倾斜画廊，与两段主题影集直接呈现；点击任意作品打开灯箱大图。','Curated frames arranged with subtle 3D tilt, followed by themed photo series. Click any image to open the lightbox.')}</p>
              </div>
              <div className="page-bar-right">
                <a className="btn btn-shine" href={pageHref('/photos')}>{t(`全部作品 (${photos.length})`,`All photos (${photos.length})`)}<ArrowRight size={15}/></a>
              </div>
            </div>
          </div>

          <section className="bento-sec" aria-label={t('精选画廊','Curated gallery')}>
            <div className="wrap">
              {bentoOrder.length?<div className={'bento'+(bentoOrder.length<=3?' is-compact':'')}>
                {bentoOrder.map((p,i)=><button key={p.id} type="button" className={`tile b-${i+1}`} onClick={()=>openPhoto(p.id)} onPointerMove={tilt} onPointerLeave={untilt} aria-label={`${t('查看作品','View photograph')}: ${photoTitle(p,t)}`}>
                  <img src={p.thumbnail||p.src} alt={photoTitle(p,t)} width={p.width} height={p.height} loading={i<4?'eager':'lazy'} decoding="async"/>
                  <span className="tile-cap"><b>{photoTitle(p,t)}</b><span className="num">{pad(i+1)}</span></span>
                </button>)}
              </div>:<div className="public-empty"><Aperture size={36}/><h3>{t('静候下一束光。','Waiting for the next light.')}</h3></div>}
            </div>
          </section>

          {marqueePhotos.length>=2&&<section className="marquees" aria-label={t('作品流动带','Scrolling gallery strip')}>
            <div className="mq-row"><div className="mq-track">{[...mqTop,...mqTop].map((p,i)=><button key={`t-${p.id}-${i}`} type="button" className="mq-card" onClick={()=>openPhoto(p.id)} aria-label={`${t('查看作品','View photograph')}: ${photoTitle(p,t)}`}><img src={p.thumbnail||p.src} alt={photoTitle(p,t)} loading="lazy" decoding="async"/></button>)}</div></div>
            <div className="mq-row is-rev"><div className="mq-track">{[...mqBottom,...mqBottom].map((p,i)=><button key={`b-${p.id}-${i}`} type="button" className="mq-card" onClick={()=>openPhoto(p.id)} aria-label={`${t('查看作品','View photograph')}: ${photoTitle(p,t)}`}><img src={p.thumbnail||p.src} alt={photoTitle(p,t)} loading="lazy" decoding="async"/></button>)}</div></div>
          </section>}

          <section className="sec" id="albums" aria-labelledby="albums-title">
            <div className="wrap public-albums">
              <div className="sec-head rv">
                <p className="eyebrow">{t('主题影集','PHOTO SERIES')}</p>
                <h2 className="sec-h2" id="albums-title">{copy('albumsTitle','影集','Collections')}</h2>
                <p className="sec-sub">{copy('albumsSubtitle','沿着一个主题，把散落的光影连成安静的影集。','Focused chapters grouping light, water, architecture and evening streets.')}</p>
              </div>
              {collections()}
            </div>
          </section>

          <section className="page-foot-nav" aria-label={t('跨页导航','Page navigation')}>
            <div className="wrap page-foot-nav-in">
              <a className="btn btn-ghost" href={pageHref('/')}><ArrowLeft size={15}/>{t('返回首页','Back to home')}</a>
              <span className="page-foot-note">{t('想按原始比例查看全部作品？','Ready to browse every frame at full aspect ratio?')}</span>
              <a className="btn btn-shine" href={pageHref('/photos')}>{t(`浏览全部 ${photos.length} 张作品`,`Browse all ${photos.length} photos`)}<ArrowRight size={15}/></a>
            </div>
          </section>
        </>}

        {isPhotos&&<>
          <div className="page-bar">
            <div className="wrap page-bar-in">
              <div className="page-bar-left">
                <div className="page-bar-top">
                  <a className="btn btn-ghost" href={pageHref('/')}><ArrowLeft size={15}/>{t('返回首页','Back to home')}</a>
                  {album&&<a className="btn btn-ghost" href={pageHref('/gallery')}><ArrowLeft size={15}/>{t('精选画廊与系列','Gallery & Series')}</a>}
                  <span className="eyebrow num">{album?t('影集 / 作品','SERIES / PHOTOS'):(ratioFilter==='all'&&!query?t(`03 / ${source.length} 张馆藏`,`03 / ${source.length} photographs`):t(`03 / 显示 ${visible.length} / ${source.length} 张`,`03 / ${visible.length} of ${source.length} photos`))}</span>
                </div>
                <h1 className="page-h1">{album?album.title:copy('photosTitle','全部作品','All photographs')}</h1>
                <p className="page-lead">{album?.description||copy('photosSubtitle','按原始画幅比例铺展全部作品，支持搜索、按画幅方向筛选与灯箱大图浏览。','Every published frame shown at its natural aspect ratio. Search, filter by orientation, or click any photo to enlarge.')}</p>
              </div>
              <div className="page-bar-right">
                {ratioButtons.length>1&&<div className="filter-group" role="group" aria-label={t('按画幅筛选','Filter by orientation')}>
                  {ratioButtons.map(([id,label])=><button key={id} type="button" className="filter-btn num" data-filter={id} aria-pressed={ratioFilter===id} onClick={()=>setRatioFilter(id)}>{label}</button>)}
                </div>}
                <a className="btn btn-shine" href={pageHref('/gallery')}>{t('精选画廊','Gallery')}<ArrowRight size={15}/></a>
              </div>
            </div>
          </div>

          <section className="wall-sec" id="public-selected">
            <div className="wrap">
              <div className="public-search-row">
                <label className="public-search"><Search size={18}/><input type="search" value={search} onChange={e=>setSearch(e.target.value)} aria-label={t('搜索标题、描述或标签','Search titles, descriptions or tags')} placeholder={t('搜索标题、描述或标签','Search titles, descriptions or tags')}/>{search&&<button type="button" onClick={()=>setSearch('')} aria-label={t('清除搜索','Clear search')}><X size={16}/></button>}</label>
                <span role="status" className="num">{visible.length} {t('张照片','photographs')}</span>
              </div>
              {visible.length?<div className="public-gallery masonry-wall">{visible.map((photo,i)=><button className="public-photo" key={photo.id} type="button" onClick={()=>openPhoto(photo.id)} aria-label={`${t('查看照片','View photograph')}: ${photoTitle(photo,t)}`}>
                <Picture key={`${photo.id}-${revision}`} photo={photo} t={t} eager={i<6}/>
                <span className="public-photo-caption"><span><strong>{photoTitle(photo,t)}</strong>{photo.tags.length>0&&<small>{photo.tags.join(' / ')}</small>}</span><span className="public-photo-number num">{pad(i+1)} <ArrowUpRight size={15}/></span></span>
              </button>)}</div>:<div className="public-empty"><Aperture size={36}/><h3>{query||ratioFilter!=='all'?t('没有匹配的作品','No matching photographs'):t('静候下一束光。','Waiting for the next light.')}</h3><p>{query||ratioFilter!=='all'?t('试试其他标题、描述、标签或切换画幅筛选。','Try another title, description, tag or orientation filter.'):t('这里还没有发布照片。欢迎稍后再来。','No photographs have been published here yet. Come back soon.')}</p>{(query||ratioFilter!=='all')&&<button type="button" onClick={()=>{setSearch('');setRatioFilter('all');}}>{t('清除搜索','Clear search')}</button>}</div>}
            </div>
          </section>

          <section className="page-foot-nav" aria-label={t('跨页导航','Page navigation')}>
            <div className="wrap page-foot-nav-in">
              <a className="btn btn-ghost" href={pageHref('/')}><ArrowLeft size={15}/>{t('返回首页','Back to home')}</a>
              <span className="page-foot-note">{t('看看精选画廊与两段主题系列。','See curated highlights and themed series.')}</span>
              <a className="btn btn-shine" href={pageHref('/gallery')}>{t('精选画廊与主题系列','Gallery & Series')}<ArrowRight size={15}/></a>
            </div>
          </section>
        </>}

        {!validPage&&<section className="public-state"><h1>{t('没有找到这个页面','Page not found')}</h1><a className="btn btn-shine" href={pageHref('/')}>{t('回到首页','Back to home')}</a></section>}
        {route.photo&&!selected&&<section className="public-empty" role="status"><p>{t('这张照片尚未发布或已移除。','This photograph is unpublished or no longer available.')}</p><button onClick={()=>navigatePhoto('',true)}>{t('继续浏览','Continue browsing')}</button></section>}
      </>}
    </main>

    {!home&&<section className="public-lumina" id="public-lumina" tabIndex={-1} aria-labelledby="public-lumina-title"><div><span className="public-eyebrow">LUMINA / YOUR OWN PHOTOGRAPHS</span><h2 id="public-lumina-title">{t('也为自己的照片，留一处创作空间。','A creative space for your own photographs.')}</h2><p>{t('浏览器工具用于整理自己的本地照片、调整画面和导出水印作品。电脑 Chrome / Edge · 本地处理 · 首次需选择数据目录。','Use the browser tools to organize your local photos, make adjustments and export watermarked images. Desktop Chrome / Edge · local processing · choose a data folder to begin.')}</p></div><div className="public-lumina-actions"><a className="public-primary" href={localHref()}><Aperture size={21}/>{t('打开浏览器工具','Open browser tools')}<ArrowUpRight size={20}/></a><a className="public-lumina-windows" href={demoHref}>{t('用示例体验','Try the sample')}<ArrowUpRight size={16}/></a><a className="public-lumina-windows" href="/windows.html">{t('下载 Windows 版','Download for Windows')}<ArrowUpRight size={16}/></a></div><Aperture className="public-lumina-mark" size={260} strokeWidth={.35} aria-hidden="true"/></section>}

    <footer className="ftr"><div className="wrap ftr-in">
      <span className="fine">Wonder · {t('光影集 / Lumina','Lumina')}</span>
      <nav aria-label={t('页脚导航','Footer navigation')}>
        <a href={pageHref('/')}>{t('首页','Home')}</a>
        <a href={pageHref('/gallery')}>{t('精选画廊','Gallery')}</a>
        <a href={pageHref('/photos')}>{t('全部作品','All Photos')}</a>
        <a href={aboutHref}>{t('关于我','About')}</a>
        <a href={projectHref}>{t('光影集项目','Lumina project')}</a>
        <a href="/windows.html">{t(`Windows ${version} 下载`,`Windows ${version} download`)}</a>
      </nav>
      <span className="fine num">© {new Date().getFullYear()} Wonder</span>
    </div></footer>

    {status==='ready'&&selected&&<Lightbox photo={selected} photos={lightboxPhotos} t={t} onSelect={id=>navigatePhoto(id,true)} onClose={closePhoto}/>}
  </div>;
}
