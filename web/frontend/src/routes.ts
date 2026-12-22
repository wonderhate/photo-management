export type Page='ai-studio'|'home'|'locations'|'videos'|'photos'|'albums'|'smart'|'stats'|'reports'|'watermark'|'watermark-gallery'|'watercolor'|'timeline'|'compare'|'faces'|'settings'|'tools'|'darkroom'|'collage-gallery';
export type NavViewport='wide'|'medium'|'narrow';
export const NAV_GROUPS:{id:string;zh:string;en:string;ids:string[]}[]=[
  {id:'photos',zh:'照片',en:'Photos',ids:['photos','favorite','timeline','videos','locations']},
  {id:'organize',zh:'整理',en:'Organize',ids:['albums','smart','faces','stats','reports']},
  {id:'create',zh:'创作',en:'Create',ids:['tools','watermark-gallery','watercolor','ai-studio','watermark','collage-gallery']},
  {id:'preferences',zh:'偏好',en:'Preferences',ids:['settings']},
];
export const PRIMARY_NAV_IDS:Record<NavViewport,readonly string[]>={
  wide:['photos','favorite','timeline','albums','tools','watermark-gallery','watercolor','ai-studio'],
  medium:['photos','favorite','timeline','albums','tools','ai-studio'],
  narrow:['photos','favorite','albums','ai-studio'],
};
export function primaryNavIds(viewport:NavViewport):readonly string[]{return PRIMARY_NAV_IDS[viewport];}
const PAGE_TITLES:Record<Page,[string,string]>={
  home:['摄影空间','Photography Space'],
  photos:['照片','Photos'],
  videos:['视频','Videos'],
  albums:['影集','Albums'],
  smart:['智能影集','Smart Albums'],
  timeline:['时间线','Timeline'],
  locations:['拍摄地点','Photo Locations'],
  faces:['人物','People'],
  stats:['统计','Statistics'],
  reports:['摄影报告','Reports'],
  tools:['创作工具','Creative Tools'],
  darkroom:['光影暗房','Lumina Darkroom'],
  watercolor:['水彩转绘','Watercolor'],
  'ai-studio':['AI创作与标注','AI Studio'],
  watermark:['水印工坊','Watermark'],
  'watermark-gallery':['水印图库','Watermark Gallery'],
  'collage-gallery':['拼图库','Collage Library'],
  compare:['照片对比','Photo Comparison'],
  settings:['设置','Settings'],
};
export function pageTitle(page:Page,lang:'zh'|'en'='zh',options?:{favorite?:boolean}):string{
  if(page==='photos'&&options?.favorite)return lang==='en'?'Favorites':'我的收藏';
  const entry=PAGE_TITLES[page];
  return entry?entry[lang==='en'?1:0]:(lang==='en'?'Photography Space':'摄影空间');
}
export function documentTitleForPage(page:Page,lang:'zh'|'en'='zh',options?:{favorite?:boolean}):string{
  if(page==='home')return lang==='en'?'Lumina · Local Photo Library':'光影集 · 本地摄影照片管理';
  const brand=lang==='en'?'Lumina':'光影集';
  return `${pageTitle(page,lang,options)} · ${brand}`;
}
const pages:Page[]=['ai-studio','home','locations','videos','photos','albums','smart','stats','reports','watermark','watermark-gallery','watercolor','timeline','compare','faces','settings','tools','darkroom','collage-gallery'];
export function pageFromURL(pathname:string,search:string):Page{
  if(pathname==='/ai-studio')return 'ai-studio';
  if(['/collage','/collage/gallery'].includes(pathname))return 'collage-gallery';
  if(pathname==='/tools')return 'tools';
  if(['/tools/darkroom','/tools/analyze','/tools/raw','/tools/edit'].includes(pathname))return 'darkroom';
  if(pathname==='/watercolor')return 'watercolor';
  if(pathname==='/watermark/gallery')return 'watermark-gallery';
  if(pathname.startsWith('/watermark'))return 'watermark';
  for(const page of ['photos','timeline','compare','faces'] as const)if(pathname==='/'+page)return page;
  const page=new URLSearchParams(search).get('page') as Page;
  if(['analyze','raw','edit'].includes(page))return 'darkroom';
  return pages.includes(page)?page:'home';
}
