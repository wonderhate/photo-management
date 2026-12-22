import GlassSelect from './GlassSelect';
import {t} from './i18n';
import {useState} from 'react';
import {Modal} from './components';
import {batchEditPhotos} from './api';
import {RatingStars,ColorLabelPicker} from './RatingColorLabel';
import {bt} from './browser/text';

export default function BatchEditDialog({photoIds,onClose,onComplete,notify}:{photoIds:string[];onClose:()=>void;onComplete:()=>void;notify:(msg:string)=>void}){
  const [rating,setRating]=useState<number|null>(null);
  const [colorLabel,setColorLabel]=useState<string|null>(null);
  const [addTags,setAddTags]=useState('');
  const [removeTags,setRemoveTags]=useState('');
  const [clearRating,setClearRating]=useState(false);
  const [clearColor,setClearColor]=useState(false);
  const [saving,setSaving]=useState(false);
  const [flag,setFlag]=useState<import('./core/photo-flag').PhotoFlag|''>('');
  const [descriptionMode,setDescriptionMode]=useState('keep'),[description,setDescription]=useState('');

  async function handleSave(){
    setSaving(true);
    try{
      const payload:import('./types').BatchEditPayload={photo_ids:photoIds,clear_rating:clearRating,clear_color_label:clearColor};
      if(flag)payload.flag=flag;
      if(descriptionMode!=='keep')payload.user_description=descriptionMode==='ai'?null:descriptionMode==='clear'?'':description;
      if(rating!==null)payload.rating=rating;
      if(colorLabel!==null)payload.color_label=colorLabel;
      if(addTags.trim())payload.add_tags=addTags.split(/[,，]/).map(t=>t.trim()).filter(Boolean);
      if(removeTags.trim())payload.remove_tags=removeTags.split(/[,，]/).map(t=>t.trim()).filter(Boolean);
      await batchEditPhotos(payload);
      notify(t("已更新 {0} 张照片",{0:photoIds.length}));
      onComplete();
      onClose();
    }catch(e){notify(e instanceof Error?e.message:t("保存失败"))}finally{setSaving(false)}
  }

  return <Modal title={t("批量编辑 · {0} 张照片",{0:photoIds.length})} onClose={onClose}>
    <div className="batch-edit-content">
      <label className="batch-edit-section">{t('选片标记')}<GlassSelect aria-label={t('选片标记')} value={flag} onChange={e=>setFlag(e.target.value as typeof flag)}><option value="">{t('保持原标记')}</option><option value="picked">{t('留用')}</option><option value="rejected">{t('排除')}</option><option value="unmarked">{t('清除标记')}</option></GlassSelect></label>
      <div className="batch-edit-section"><span>{t("评分")}</span><div className="row"><RatingStars rating={rating} onChange={setRating} size={20}/><label className="check"><input type="checkbox" checked={clearRating} onChange={e=>setClearRating(e.target.checked)}/>{t("清除评分")}</label></div></div>
      <div className="batch-edit-section"><span>{t("颜色标签")}</span><div className="row"><ColorLabelPicker color={colorLabel} onChange={setColorLabel}/><label className="check"><input type="checkbox" checked={clearColor} onChange={e=>setClearColor(e.target.checked)}/>{t("清除颜色标签")}</label></div></div>
      <div className="batch-edit-section"><span>{t("添加标签")}</span><input type="text" value={addTags} onChange={e=>setAddTags(e.target.value)} placeholder={t("用逗号分隔，如：人像，旅行")}/></div>
      <div className="batch-edit-section"><span>{t("移除标签")}</span><input type="text" value={removeTags} onChange={e=>setRemoveTags(e.target.value)} placeholder={t("用逗号分隔要移除的标签")}/></div>
      <label className="batch-edit-section">{bt('人工描述','Manual description')}<GlassSelect aria-label={bt('批量描述操作','Batch description action')} value={descriptionMode} onChange={e=>setDescriptionMode(e.target.value)}><option value="keep">{bt('保持原描述','Keep descriptions')}</option><option value="set">{bt('设置人工描述','Set manual description')}</option><option value="clear">{bt('清空并保持空白','Clear and keep blank')}</option><option value="ai">{bt('恢复使用 AI 描述','Use AI descriptions')}</option></GlassSelect>{descriptionMode==='set'&&<textarea aria-label={bt('批量人工描述','Batch manual description')} value={description} maxLength={4000} onChange={e=>setDescription(e.target.value)}/>}</label><footer className="modal-footer"><button onClick={onClose} disabled={saving}>{t("取消")}</button><button className="primary" disabled={saving} onClick={handleSave}>{saving?t("保存中…"):t("保存")}</button></footer>
    </div>
  </Modal>;
}
