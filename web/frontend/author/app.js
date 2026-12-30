const session=location.hash.slice(1),$=id=>document.getElementById(id);
let catalog,dirty=false,busy=false,polling=false,jobBusy=false,uploadTarget='all';
let sampleHash='',sampleSequence=0;

const GALLERY_SLOTS=[
  '主横图 (7格)',
  '竖幅主图 (5格双行)',
  '中横图 (4格)',
  '小横图 (3格)',
  '三列横图 · 左',
  '三列横图 · 中',
  '三列横图 · 右',
  '左竖图 (3格)',
  '宽横图 (6格)',
  '右竖图 (3格)',
];

const SECTION_GROUPS=[
  {
    id:'hero',title:'首页 · 首屏主视觉',
    fields:[
      {key:'heroTitle',label:'首屏主标题',placeholder:'追光，也收藏时光。'},
      {key:'heroBio',label:'首屏简介（留空时沿用 01 首页介绍或默认简介）',placeholder:'我是 Wonder，喜欢摄影，也喜欢把自己的使用需求做成可以分享的工具…',multiline:true},
    ],
  },
  {
    id:'works',title:'首页 · 精选胶片带',
    fields:[
      {key:'worksTitle',label:'胶片带标题',placeholder:'精选摄影作品'},
      {key:'worksSubtitle',label:'胶片带副标题',placeholder:'金色玻璃、砖石立面、晚霞中的船，与水边的人影和灯火。点开任意画幅查看大图。',multiline:true},
    ],
  },
  {
    id:'lumina',title:'首页 · 个人项目（三张堆叠卡）',
    fields:[
      {key:'luminaTitle',label:'个人项目标题',placeholder:'从一组照片，到一张可以分享的作品。'},
      {key:'luminaSubtitle',label:'个人项目副标题',placeholder:'光影集 / Lumina 是管理自己照片的本地工具。整理影集、调整画面、添加署名，再导出新文件；原片留在原处。',multiline:true},
      {key:'luminaCard1Title',label:'卡片 01 标题（LIBRARY）',placeholder:'整理自己的照片'},
      {key:'luminaCard1Body',label:'卡片 01 说明',placeholder:'导入照片，整理影集，按拍摄信息浏览和筛选。图库记录与作品保存在你授权的本地数据目录。',multiline:true},
      {key:'luminaCard2Title',label:'卡片 02 标题（DARKROOM）',placeholder:'在光影暗房里继续创作'},
      {key:'luminaCard2Body',label:'卡片 02 说明',placeholder:'查看照片分析，调整画面，尝试参考图仿色或受支持的 RAW 文件。兼容性受格式、设备和浏览器资源影响。',multiline:true},
      {key:'luminaCard3Title',label:'卡片 03 标题（WATERMARK）',placeholder:'为作品制作参数水印'},
      {key:'luminaCard3Body',label:'卡片 03 说明',placeholder:'选图、调整版式和署名，再导出一份新文件。拍摄参数取自照片可用的 EXIF，缺失的字段不会凭空补齐。',multiline:true},
    ],
  },
  {
    id:'download',title:'首页 · 双块下载区',
    fields:[
      {key:'downloadTitle',label:'下载区大标题',placeholder:'下载光影集 Windows 2.8.0'},
      {key:'downloadSubtitle',label:'下载区副标题',placeholder:'官网直接下载与 GitHub 开源发行分为两条清晰通道，按你的网络习惯任选其一；两个途径提供的是同一套已核对版本。',multiline:true},
      {key:'downloadDirectTitle',label:'左卡标题（官网下载）',placeholder:'官网下载页与直连安装包'},
      {key:'downloadDirectDesc',label:'左卡说明',placeholder:'前往完整下载页查看安装向导、SHA-256 校验值、浏览器版与桌面版功能对比以及历史 Linux 2.6.1 预览包；也可直接下载安装版或 ZIP 便携包。',multiline:true},
      {key:'downloadGithubTitle',label:'右卡标题（GitHub）',placeholder:'GitHub Releases 与源码仓库'},
      {key:'downloadGithubDesc',label:'右卡说明',placeholder:'在 GitHub 查看 v2.8.0 完整更新日志、下载安装包与 SHA256SUMS.txt 校验表、查阅历史发行版本，或通过 Issues 反馈建议与问题。',multiline:true},
    ],
  },
  {
    id:'about',title:'首页 · 关于与联系',
    fields:[
      {key:'aboutTitle',label:'关于区标题',placeholder:'先用作品认识我，也可以从一款小工具开始交流。'},
      {key:'aboutCopy',label:'关于区正文',placeholder:'这个网站是我的个人空间：分享喜欢的画面，也记录把想法做成实际项目的过程。',multiline:true},
      {key:'aboutQuote',label:'金句',placeholder:'一个清楚的反馈，往往比一个很大的数字更有用。'},
      {key:'contactTitle',label:'联系卡标题',placeholder:'认识一下，从一句你好开始。'},
      {key:'contactCopy',label:'联系卡正文',placeholder:'摄影、工具体验、个人项目，或一个具体的改进建议，都欢迎聊聊。添加时可以备注「来自光影集」。',multiline:true},
    ],
  },
  {
    id:'inner',title:'第二页（画廊与影集）& 第三页（全部作品）',
    fields:[
      {key:'galleryTitle',label:'第二页标题',placeholder:'精选画廊与主题系列'},
      {key:'gallerySubtitle',label:'第二页副标题',placeholder:'十格横竖混排 3D 轻倾斜画廊，与两段主题影集直接呈现；点击任意作品打开灯箱大图。',multiline:true},
      {key:'albumsTitle',label:'影集区标题',placeholder:'影集'},
      {key:'albumsSubtitle',label:'影集区副标题',placeholder:'沿着一个主题，把散落的光影连成安静的影集。',multiline:true},
      {key:'photosTitle',label:'第三页标题',placeholder:'全部作品'},
      {key:'photosSubtitle',label:'第三页副标题',placeholder:'按原始画幅比例铺展全部作品，支持搜索、按画幅方向筛选与灯箱大图浏览。',multiline:true},
    ],
  },
];

async function api(name,data,method='POST'){
  const r=await fetch('/author/api/'+name,{method,headers:{Authorization:'Bearer '+session,...(data instanceof Blob?{'Content-Type':'image/jpeg'}:{'Content-Type':'application/json'})},body:method==='GET'?undefined:data instanceof Blob?data:JSON.stringify(data||{})});
  const body=await r.json();if(!r.ok)throw Error(body.error||'操作失败。');return body;
}
function error(e){$('error').textContent=e.message;}
function boundary(el,value){el.dataset.boundary=value?'1':'';el.disabled=busy||value;}
function lock(value){busy=value;document.body.classList.toggle('busy',value);for(const el of document.querySelectorAll('input,textarea,button,select'))el.disabled=value||el.dataset.boundary==='1';}
function changed(){dirty=true;$('download').hidden=true;$('status').textContent='有未保存的改动。';}
function label(text,value,max,change,multiline=false,placeholder=''){
  const l=document.createElement('label');l.textContent=text;
  const el=document.createElement(multiline?'textarea':'input');
  el.value=value||'';el.disabled=busy;el.maxLength=max;
  if(placeholder)el.placeholder=placeholder;
  el.addEventListener('input',()=>{change(el.value);changed();});
  l.append(el);return l;
}
function button(text,action,disabled=false){const b=document.createElement('button');b.type='button';b.textContent=text;boundary(b,disabled);b.onclick=()=>{if(busy)return;try{action();}catch(e){error(e);}};return b;}
function thumbnail(p){const image=document.createElement('img');image.alt=p.title||'展示照片';fetch('/author/api/image/'+p.thumbnail.split('/').at(-1),{headers:{Authorization:'Bearer '+session}}).then(async r=>{if(!r.ok)return;const url=URL.createObjectURL(await r.blob());image.onload=image.onerror=()=>URL.revokeObjectURL(url);image.src=url;}).catch(()=>{});return image;}
function orderButtons(list,i,remove){const row=document.createElement('div');row.className='row';for(const [text,step] of [['上移',-1],['下移',1],['移除',0]])row.append(button(text,()=>{if(step)[list[i],list[i+step]]=[list[i+step],list[i]];else remove();changed();render();},step<0&&i===0||step>0&&i===list.length-1));return row;}
function chooseUpload(target){uploadTarget=target;$('files').click();}

function defaultGalleryIds(){
  const seen=new Set(),ordered=[];
  for(const id of [...catalog.featuredIds,...catalog.photos.map(p=>p.id)]){
    const p=catalog.photos.find(x=>x.id===id);
    if(p&&!seen.has(id)){seen.add(id);ordered.push(p);}
  }
  if(ordered.length<=3)return ordered.map(p=>p.id);
  const land=ordered.filter(p=>p.width>=p.height),port=ordered.filter(p=>p.height>p.width);
  const chosen=[land[0],port[0],land[1],land[2],land[3],land[4],land[5],port[1],land[6],port[2]].filter(Boolean);
  const used=new Set(chosen.map(p=>p.id));
  for(const p of ordered){if(chosen.length>=10)break;if(!used.has(p.id)){chosen.push(p);used.add(p.id);}}
  return chosen.slice(0,10).map(p=>p.id);
}

function selectionEditor(container,ids,max,target,uploadLabel,pickerLabel,{slotLabels=null,extraButtons=null}={}){
  container.replaceChildren();const toolbar=document.createElement('div');toolbar.className='row';
  toolbar.append(button(uploadLabel,()=>chooseUpload(target),ids.length>=max));
  const select=document.createElement('select');select.setAttribute('aria-label',pickerLabel);const placeholder=document.createElement('option');placeholder.value='';placeholder.textContent=pickerLabel;select.append(placeholder);
  catalog.photos.filter(p=>!ids.includes(p.id)).forEach(p=>{const o=document.createElement('option');o.value=p.id;o.textContent=p.title||'作品 '+(catalog.photos.indexOf(p)+1);select.append(o);});
  boundary(select,ids.length>=max||select.options.length===1);toolbar.append(select,button('加入已上传照片',()=>{if(!select.value)throw Error('请先选择一张已上传照片。');ids.push(select.value);changed();render();},ids.length>=max||select.options.length===1));
  if(Array.isArray(extraButtons))for(const b of extraButtons)toolbar.append(b);
  const count=document.createElement('span');count.textContent=ids.length+' / '+max;toolbar.append(count);container.append(toolbar);
  const cards=document.createElement('div');cards.className='selection-grid';
  ids.forEach((id,i)=>{const p=catalog.photos.find(p=>p.id===id);if(!p)return;const card=document.createElement('article');card.className='selection-card';card.dataset.photoId=id;const title=document.createElement('p');const slot=slotLabels&&slotLabels[i]?' · '+slotLabels[i]:'';title.textContent=String(i+1).padStart(2,'0')+' / '+(p.title||'未命名作品')+slot;card.append(thumbnail(p),title,orderButtons(ids,i,()=>ids.splice(i,1)));cards.append(card);});
  container.append(cards);
}

function renderSections(){
  const container=$('section-editors');
  const openIds=new Set([...container.querySelectorAll('details[open]')].map(d=>d.dataset.groupId));
  container.replaceChildren();
  SECTION_GROUPS.forEach((group,gi)=>{
    const details=document.createElement('details');
    details.className='section-group';
    details.dataset.groupId=group.id;
    if(openIds.has(group.id)||(openIds.size===0&&gi===0))details.open=true;
    const summary=document.createElement('summary');
    const filled=group.fields.filter(f=>catalog.sections[f.key]?.trim()).length;
    summary.textContent=group.title+(filled?'（已自定义 '+filled+' 项）':'（当前全部默认）');
    details.append(summary);
    const body=document.createElement('div');
    body.className='section-fields';
    group.fields.forEach(f=>{
      body.append(label(f.label,catalog.sections[f.key]||'',2000,v=>{
        if(v.trim())catalog.sections[f.key]=v;
        else delete catalog.sections[f.key];
      },!!f.multiline,f.placeholder));
    });
    details.append(body);
    container.append(details);
  });
}

function render(){
  $('title').value=catalog.title;$('intro').value=catalog.intro;$('photos').replaceChildren();$('empty').hidden=!!catalog.photos.length;$('count').textContent=catalog.photos.length+' 张公开照片';
  catalog.photos.forEach((p,i)=>{const row=document.createElement('article');row.className='photo';const fields=document.createElement('div');
    fields.append(label('标题',p.title,160,v=>p.title=v),label('说明',p.description,2000,v=>p.description=v,true),label('标签（逗号分隔）',p.tags.join(', '),1600,v=>p.tags=v.split(/[,，]/).map(s=>s.trim()).filter(Boolean)));
    const rank=document.createElement('p');rank.className='muted';rank.textContent=String(i+1).padStart(2,'0')+(catalog.coverIds.includes(p.id)?' · 轮播':'')+(catalog.featuredIds.includes(p.id)?' · 精选':'')+(catalog.galleryIds.includes(p.id)?' · 画廊':'')+(catalog.marqueeIds.includes(p.id)?' · 流动带':'');
    fields.append(rank,orderButtons(catalog.photos,i,()=>{catalog.photos.splice(i,1);catalog.coverIds=catalog.coverIds.filter(id=>id!==p.id);catalog.featuredIds=catalog.featuredIds.filter(id=>id!==p.id);catalog.galleryIds=catalog.galleryIds.filter(id=>id!==p.id);catalog.marqueeIds=catalog.marqueeIds.filter(id=>id!==p.id);for(const a of catalog.albums)a.photoIds=a.photoIds.filter(id=>id!==p.id);}));
    row.append(thumbnail(p),fields);$('photos').append(row);
  });
  selectionEditor($('cover-editor'),catalog.coverIds,6,'covers','上传轮播照片','选择已上传照片加入轮播');
  selectionEditor($('featured-editor'),catalog.featuredIds,12,'featured','上传精选照片','选择已上传照片加入精选');
  const galleryExtras=[];
  if(!catalog.galleryIds.length&&catalog.photos.length){
    galleryExtras.push(button('一键载入当前 10 格',()=>{catalog.galleryIds.push(...defaultGalleryIds());changed();render();}));
  }else if(catalog.galleryIds.length){
    galleryExtras.push(button('清空（恢复自动排布）',()=>{catalog.galleryIds.splice(0);changed();render();}));
  }
  selectionEditor($('gallery-editor'),catalog.galleryIds,10,'gallery','上传画廊照片','选择已上传照片加入十格画廊',{slotLabels:GALLERY_SLOTS,extraButtons:galleryExtras});
  const marqueeExtras=[];
  if(catalog.marqueeIds.length){
    marqueeExtras.push(button('清空（默认显示全部）',()=>{catalog.marqueeIds.splice(0);changed();render();}));
  }
  selectionEditor($('marquee-editor'),catalog.marqueeIds,40,'marquee','上传流动带照片','选择已上传照片加入流动带',{extraButtons:marqueeExtras});
  $('album-editors').replaceChildren();$('no-albums').hidden=!!catalog.albums.length;boundary($('create-album'),catalog.albums.length>=200);
  catalog.albums.forEach((a,i)=>{const card=document.createElement('article');card.className='album-editor';card.dataset.albumId=a.id;const heading=document.createElement('h3');heading.textContent='影集 '+(i+1);
    card.append(heading,label('影集名称',a.title,160,v=>a.title=v),label('影集介绍',a.description,2000,v=>a.description=v,true));
    const actions=orderButtons(catalog.albums,i,()=>catalog.albums.splice(i,1));actions.lastChild.textContent='删除影集（保留照片）';card.append(actions);
    const picker=document.createElement('div');selectionEditor(picker,a.photoIds,2000,a.id,'上传照片到此影集','选择已上传照片加入此影集');card.append(picker);$('album-editors').append(card);
  });
  renderSections();
}

async function save(){
  catalog.title=$('title').value;catalog.intro=$('intro').value;
  if(catalog.albums.some(a=>!a.title.trim()))throw Error('请填写每个影集的名称。');
  const payload={...catalog};
  if(!payload.galleryIds?.length)delete payload.galleryIds;
  if(!payload.marqueeIds?.length)delete payload.marqueeIds;
  const cleanedSections={};
  for(const [k,v] of Object.entries(catalog.sections||{})){if(typeof v==='string'&&v.trim())cleanedSections[k]=v;}
  if(Object.keys(cleanedSections).length)payload.sections=cleanedSections;else delete payload.sections;
  await api('draft',payload);dirty=false;$('status').textContent='草稿已保存在本机。';
}
async function run(task){if(busy)return;lock(true);$('error').textContent='';try{await task();}catch(e){error(e);}finally{lock(jobBusy);}}
function renderSample(value){
  const image=$('sample-preview');$('sample-empty').hidden=!!value;image.hidden=!value;boundary($('reset-sample'),!value);$('sample-meta').textContent=value?value.width+' × '+value.height+' · JPEG · 下一次发布的默认示例':'';
  if(!value){sampleHash='';sampleSequence++;image.removeAttribute('src');return;}if(sampleHash===value.sha256)return;sampleHash=value.sha256;const own=++sampleSequence;
  fetch('/author/api/sample-image',{headers:{Authorization:'Bearer '+session}}).then(async response=>{if(!response.ok)throw Error('无法读取体验示例照片。');const blob=await response.blob();if(own!==sampleSequence)return;const url=URL.createObjectURL(blob);image.onload=image.onerror=()=>URL.revokeObjectURL(url);image.src=url;}).catch(e=>{if(own===sampleSequence){sampleHash='';error(e);}});
}
async function state(){const s=await api('state',null,'GET');$('auth-state').textContent=s.credential?'发布凭据已配置 · '+s.project:'尚未配置发布凭据。预览与保存草稿仍然可用。';if(s.credentialWarning)$('credential-feedback').textContent=s.credentialWarning;$('remember').dataset.boundary=s.canRemember?'':'1';$('remember').disabled=!s.canRemember;if(!s.canRemember)$('remember').checked=false;
  renderSample(s.sample);
  if(s.sampleError){boundary($('reset-sample'),false);$('sample-meta').textContent=s.sampleError;error(Error(s.sampleError));}
  $('download').hidden=!s.release;if(s.release)$('download').href='/author/download#'+session;
  jobBusy=!!s.job?.busy;if(s.job){$('status').textContent=s.job.message;if(s.job.error)$('error').textContent=s.job.error;lock(jobBusy);if(jobBusy&&!polling){polling=true;setTimeout(async()=>{polling=false;try{await state();}catch(e){lock(false);error(e);}},1800);}}
  return s;
}
async function derivative(bitmap,edge,action='image'){const scale=Math.min(1,edge/Math.max(bitmap.width,bitmap.height));const c=document.createElement('canvas');c.width=Math.max(1,Math.round(bitmap.width*scale));c.height=Math.max(1,Math.round(bitmap.height*scale));c.getContext('2d').drawImage(bitmap,0,0,c.width,c.height);const blob=await new Promise(r=>c.toBlob(r,'image/jpeg',.9));c.width=c.height=1;if(!blob)throw Error('无法创建展示副本。');return api(action,blob);}
$('choose-sample').onclick=()=>{if(!busy)$('sample-file').click();};
$('sample-file').onchange=()=>void run(async()=>{
  const file=$('sample-file').files[0];try{
    if(!file)return;if(file.size>128*1024*1024||!['image/jpeg','image/png','image/webp'].includes(file.type))throw Error('请选择不超过 128 MiB 的 JPEG、PNG 或 WebP。');
    $('status').textContent='正在准备公开体验示例…';const bitmap=await createImageBitmap(file,{imageOrientation:'from-image'});
    try{if(bitmap.width*bitmap.height>150000000)throw Error('照片像素过大，请先导出较小的展示图片。');await derivative(bitmap,2560,'sample');}finally{bitmap.close();}
    await state();$('status').textContent='体验示例已保存在本机，将在下一次发布后供访客使用。';
  }finally{$('sample-file').value='';}
});
$('reset-sample').onclick=()=>void run(async()=>{await api('sample-reset',{});await state();$('status').textContent='已恢复内置示例，将在下一次发布后生效。';});
$('reset-sections').onclick=()=>{if(busy)return;catalog.sections={};changed();renderSections();};
$('choose-files').onclick=()=>chooseUpload('all');
$('files').onchange=()=>void run(async()=>{
  const files=[...$('files').files],target=uploadTarget;
  const ids=target==='covers'?catalog.coverIds:target==='featured'?catalog.featuredIds:target==='gallery'?catalog.galleryIds:target==='marquee'?catalog.marqueeIds:target==='all'?null:catalog.albums.find(a=>a.id===target)?.photoIds;
  const max=target==='covers'?6:target==='featured'?12:target==='gallery'?10:target==='marquee'?40:2000;
  try{
    if(target!=='all'&&!ids)throw Error('目标区域不存在，请重新选择。');
    if(catalog.photos.length+files.length>2000||ids&&ids.length+files.length>max)throw Error('本次选择超过数量限制，请减少照片或先移出已有照片。');
    for(let i=0;i<files.length;i++){
      const f=files[i];if(f.size>128*1024*1024||!['image/jpeg','image/png','image/webp'].includes(f.type))throw Error('请选择不超过 128 MiB 的 JPEG、PNG 或 WebP。');
      $('status').textContent='正在准备展示副本 '+(i+1)+' / '+files.length;
      const bitmap=await createImageBitmap(f,{imageOrientation:'from-image'});
      try{
        if(bitmap.width*bitmap.height>150000000)throw Error('照片像素过大，请先导出较小的展示图片。');
        const photo=await derivative(bitmap,2560),thumb=await derivative(bitmap,640);
        if(!catalog.photos.some(p=>p.id===photo.id))catalog.photos.push({id:photo.id,title:'',description:'',tags:[],src:photo.src,thumbnail:thumb.src,width:photo.width,height:photo.height});
        if(ids&&!ids.includes(photo.id))ids.push(photo.id);
        if(target==='all')for(const [selection,limit] of [[catalog.coverIds,6],[catalog.featuredIds,12]])if(selection.length<limit&&!selection.includes(photo.id))selection.push(photo.id);
      }finally{bitmap.close();}
      changed();
    }
    await save();
  }finally{render();$('files').value='';if(target==='all')$('photo-details').open=true;}
});
$('create-album').onclick=()=>{if(busy)return;const title=$('new-album-title').value.trim();if(!title){error(Error('请先填写新影集名称。'));return;}if(catalog.albums.length>=200){error(Error('最多建立 200 个公开影集。'));return;}catalog.albums.push({id:'collection-'+crypto.randomUUID(),title,description:'',photoIds:[]});$('new-album-title').value='';changed();render();};
for(const el of document.querySelectorAll('[data-scroll]'))el.onclick=()=>$(el.dataset.scroll).scrollIntoView();
$('title').oninput=()=>{catalog.title=$('title').value;changed();};$('intro').oninput=()=>{catalog.intro=$('intro').value;changed();};
$('save').onclick=()=>void run(async()=>{await save();render();});
for(const action of ['build','publish'])$(action).onclick=()=>void run(async()=>{await save();await api(action);await state();});
$('set-credential').onclick=()=>void run(async()=>{const input=$('credential');$('credential-feedback').textContent='正在核对腾讯云项目权限，请稍候…';try{const result=await api('credential',{token:input.value.trim(),remember:$('remember').checked});input.value='';await state();$('credential-feedback').textContent=$('status').textContent=result.warning||'已核对现有项目，发布凭据可以使用。';}catch(e){$('credential-feedback').textContent=e.message;throw e;}});
$('forget').onclick=()=>void run(async()=>{await api('credential',{token:''});$('credential').value='';await state();});
$('download').onclick=async e=>{e.preventDefault();try{const r=await fetch('/author/api/download',{headers:{Authorization:'Bearer '+session}});if(!r.ok)throw Error('请先生成网站包。');const url=URL.createObjectURL(await r.blob());const a=document.createElement('a');a.href=url;a.download='Lumina-website.zip';a.click();setTimeout(()=>URL.revokeObjectURL(url),10000);}catch(e){error(e);}};
window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue='';}});
try{
  if(!/^[a-f0-9]{64}$/.test(session))throw Error('请使用启动程序显示的完整作者地址（包含 # 后面的本机会话码）。');
  const s=await state();catalog=s.catalog;
  if(catalog.coverIds===undefined){if(!catalog.featuredIds.length)catalog.featuredIds=catalog.photos.slice(0,12).map(p=>p.id);catalog.coverIds=catalog.featuredIds.slice(0,6);}
  if(!Array.isArray(catalog.galleryIds))catalog.galleryIds=[];
  if(!Array.isArray(catalog.marqueeIds))catalog.marqueeIds=[];
  if(!catalog.sections||typeof catalog.sections!=='object')catalog.sections={};
  render();lock(jobBusy);
}catch(e){lock(true);error(e);}
