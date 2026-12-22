import {useEffect,useState} from 'react';
import type {ReactNode} from 'react';
import {bt} from '../browser/text';

/** Selecting a photo can place this bar under the pointer. Let the second press
 * of a double-click reach the photo instead of an action such as removal. */
const DOUBLE_CLICK_WINDOW=500;
export default function SelectionIsland({children}:{children:ReactNode}){
  const [armed,setArmed]=useState(false);
  useEffect(()=>{const timer=setTimeout(()=>setArmed(true),DOUBLE_CLICK_WINDOW);return()=>clearTimeout(timer);},[]);
  return <div className="selection-island" role="toolbar" aria-label={bt('已选照片操作','Selected photo actions')} style={armed?undefined:{pointerEvents:'none'}}>{children}</div>;
}
