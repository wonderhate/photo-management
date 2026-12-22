import type {Photo} from './types';

export function mergeGalleryCache(current:Record<string,Photo>,photos:Photo[],preferred:Set<string>,limit=600):Record<string,Photo>{
  const merged:Record<string,Photo>={...current};
  for(let i=0;i<photos.length;i++)merged[photos[i].id]=photos[i];
  const keys=Object.keys(merged);
  if(keys.length<=limit)return merged;
  const result:Record<string,Photo>={};
  let count=0;
  for(let i=0;i<keys.length&&count<limit;i++){const id=keys[i];if(preferred.has(id)){result[id]=merged[id];count++;}}
  for(let i=0;i<keys.length&&count<limit;i++){const id=keys[i];if(!preferred.has(id)){result[id]=merged[id];count++;}}
  return result;
}
