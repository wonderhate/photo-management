import {Children,Fragment,isValidElement,useEffect,useId,useLayoutEffect,useMemo,useRef,useState} from 'react';
import {createPortal} from 'react-dom';
import type {ChangeEvent,CSSProperties,KeyboardEvent,ReactNode,SelectHTMLAttributes} from 'react';
import {Check,ChevronDown} from 'lucide-react';

type ParsedOption={value:string;label:string;disabled:boolean;group?:string};

function textOf(node:ReactNode):string{
  if(node===null||node===undefined||typeof node==='boolean')return '';
  if(typeof node==='string'||typeof node==='number')return String(node);
  if(Array.isArray(node))return node.map(textOf).join('');
  if(isValidElement<{children?:ReactNode}>(node))return textOf(node.props.children);
  return '';
}

function collectOptions(children:ReactNode,group?:string,out:ParsedOption[]=[]):ParsedOption[]{
  Children.forEach(children,child=>{
    if(!isValidElement<{value?:string|number;label?:string;disabled?:boolean;children?:ReactNode}>(child))return;
    if(child.type===Fragment){collectOptions(child.props.children,group,out);return;}
    if(child.type==='optgroup'){
      collectOptions(child.props.children,child.props.label||'',out);
      return;
    }
    if(child.type==='option'){
      const label=textOf(child.props.children);
      const val=child.props.value!==undefined?String(child.props.value):label;
      out.push({value:val,label,disabled:Boolean(child.props.disabled),group});
    }
  });
  return out;
}

export default function GlassSelect({
  children,className,style,value,defaultValue,onChange,disabled,id,name,title,
  'aria-label':ariaLabel,...rest
}:SelectHTMLAttributes<HTMLSelectElement>){
  const options=useMemo(()=>collectOptions(children),[children]);
  const [uncontrolled,setUncontrolled]=useState(()=>defaultValue!==undefined?String(defaultValue):options[0]?.value??'');
  const current=value!==undefined?String(value):uncontrolled;
  const [open,setOpen]=useState(false);
  const [highlight,setHighlight]=useState(-1);
  const [menuStyle,setMenuStyle]=useState<CSSProperties>({});
  const triggerRef=useRef<HTMLButtonElement|null>(null);
  const menuRef=useRef<HTMLDivElement|null>(null);
  const nativeRef=useRef<HTMLSelectElement|null>(null);
  const listId=useId();

  const selectedIndex=options.findIndex(o=>o.value===current);
  const selectedLabel=selectedIndex>=0?options[selectedIndex].label:(options[0]?.label??'');

  function findNextEnabled(start:number,step:1|-1):number{
    if(!options.length)return -1;
    let i=start;
    for(let n=0;n<options.length;n++){
      i=(i+step+options.length)%options.length;
      if(!options[i].disabled)return i;
    }
    return -1;
  }

  function openMenu(initialIndex?:number){
    if(disabled)return;
    const idx=initialIndex!==undefined&&initialIndex>=0&&!options[initialIndex]?.disabled
      ?initialIndex
      :selectedIndex>=0&&!options[selectedIndex]?.disabled
        ?selectedIndex
        :findNextEnabled(-1,1);
    setHighlight(idx);
    setOpen(true);
  }

  function closeMenu(returnFocus=false){
    setOpen(false);
    if(returnFocus)requestAnimationFrame(()=>triggerRef.current?.focus());
  }

  function commit(nextValue:string){
    if(value===undefined)setUncontrolled(nextValue);
    if(nativeRef.current)nativeRef.current.value=nextValue;
    if(onChange){
      const synthetic={
        target:Object.assign(nativeRef.current||{value:nextValue},{value:nextValue}),
        currentTarget:Object.assign(nativeRef.current||{value:nextValue},{value:nextValue}),
      } as unknown as ChangeEvent<HTMLSelectElement>;
      onChange(synthetic);
    }
    closeMenu(true);
  }

  useLayoutEffect(()=>{
    if(!open||!triggerRef.current)return;
    const update=()=>{
      const rect=triggerRef.current?.getBoundingClientRect();
      if(!rect)return;
      const spaceBelow=window.innerHeight-rect.bottom-12;
      const estimatedH=Math.min(300,options.length*34+14);
      const flipUp=spaceBelow<estimatedH&&rect.top>spaceBelow;
      const width=Math.max(rect.width,148);
      const left=Math.max(8,Math.min(rect.left,window.innerWidth-width-8));
      setMenuStyle(flipUp
        ?{left,bottom:window.innerHeight-rect.top+6,minWidth:width,maxWidth:'calc(100vw - 16px)'}
        :{left,top:rect.bottom+6,minWidth:width,maxWidth:'calc(100vw - 16px)'});
    };
    update();
    window.addEventListener('resize',update);
    window.addEventListener('scroll',update,true);
    return()=>{window.removeEventListener('resize',update);window.removeEventListener('scroll',update,true);};
  },[open,options.length]);

  useEffect(()=>{
    if(!open)return;
    const onDown=(e:MouseEvent)=>{
      const target=e.target as Node|null;
      if(triggerRef.current?.contains(target)||menuRef.current?.contains(target))return;
      closeMenu(false);
    };
    const onKey=(e:globalThis.KeyboardEvent)=>{
      if(e.key==='Escape'){e.preventDefault();e.stopPropagation();closeMenu(true);}
      else if(e.key==='ArrowDown'){e.preventDefault();setHighlight(h=>findNextEnabled(h<0?-1:h,1));}
      else if(e.key==='ArrowUp'){e.preventDefault();setHighlight(h=>findNextEnabled(h<0?options.length:h,-1));}
      else if(e.key==='Home'){e.preventDefault();setHighlight(findNextEnabled(-1,1));}
      else if(e.key==='End'){e.preventDefault();setHighlight(findNextEnabled(options.length,-1));}
      else if(e.key==='Enter'||e.key===' '){
        e.preventDefault();
        if(highlight>=0&&options[highlight]&&!options[highlight].disabled)commit(options[highlight].value);
      }else if(e.key==='Tab'){closeMenu(false);}
    };
    document.addEventListener('mousedown',onDown,true);
    document.addEventListener('keydown',onKey,true);
    return()=>{document.removeEventListener('mousedown',onDown,true);document.removeEventListener('keydown',onKey,true);};
  },[open,highlight,options]);

  useEffect(()=>{
    if(!open||highlight<0||!menuRef.current)return;
    const el=menuRef.current.querySelector<HTMLElement>(`[data-opt-index="${highlight}"]`);
    el?.scrollIntoView({block:'nearest'});
  },[open,highlight]);

  function onTriggerKeyDown(e:KeyboardEvent<HTMLButtonElement>){
    if(disabled)return;
    if(!open&&(e.key==='Enter'||e.key===' '||e.key==='ArrowDown'||e.key==='ArrowUp')){
      e.preventDefault();
      openMenu(e.key==='ArrowUp'?findNextEnabled(options.length,-1):undefined);
    }
  }

  const host=typeof document!=='undefined'?(document.fullscreenElement||document.body):null;
  let lastGroup:string|undefined=undefined;

  return (
    <span className={'glass-select'+(open?' is-open':'')+(className?' '+className:'')} style={style}>
      <select
        ref={nativeRef}
        className="glass-select-native"
        tabIndex={-1}
        value={value}
        defaultValue={defaultValue}
        disabled={disabled}
        onChange={onChange}
        aria-label={ariaLabel}
        id={id}
        name={name}
        title={title}
        {...rest}
      >
        {children}
      </select>
      <button
        ref={triggerRef}
        type="button"
        className="glass-select-trigger"
        disabled={disabled}
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-controls={open?listId:undefined}
        title={title}
        onClick={()=>open?closeMenu(false):openMenu()}
        onKeyDown={onTriggerKeyDown}
      >
        <span className="glass-select-label">{selectedLabel}</span>
        <ChevronDown size={15} className="glass-select-chevron" aria-hidden="true"/>
      </button>
      {open&&host&&createPortal(
        <div ref={menuRef} id={listId} role="listbox" className="glass-select-menu" style={menuStyle}>
          {options.map((opt,index)=>{
            const showGroup=opt.group!==undefined&&opt.group!==lastGroup;
            if(opt.group!==undefined)lastGroup=opt.group;
            const isSelected=opt.value===current;
            const isHighlighted=index===highlight;
            return (
              <Fragment key={`${opt.group??''}:${opt.value}:${index}`}>
                {showGroup&&<div className="glass-select-group">{opt.group}</div>}
                <button
                  type="button"
                  role="option"
                  data-opt-index={index}
                  aria-selected={isSelected}
                  disabled={opt.disabled}
                  className={'glass-select-option'+(isSelected?' is-selected':'')+(isHighlighted?' is-highlighted':'')}
                  onMouseEnter={()=>!opt.disabled&&setHighlight(index)}
                  onMouseDown={e=>e.preventDefault()}
                  onClick={()=>!opt.disabled&&commit(opt.value)}
                >
                  <span className="glass-select-label">{opt.label}</span>
                  {isSelected&&<Check size={14} className="glass-select-check" aria-hidden="true"/>}
                </button>
              </Fragment>
            );
          })}
        </div>,
        host
      )}
    </span>
  );
}
