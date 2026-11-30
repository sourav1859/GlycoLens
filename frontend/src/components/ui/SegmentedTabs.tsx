"use client";
import { useRef,type ReactNode } from "react";
export function SegmentedTabs({label,options,value,onChange,panelId}:{label:string;options:{value:string;label:ReactNode}[];value:string;onChange:(value:string)=>void;panelId:string}){
 const ref=useRef<HTMLDivElement>(null);
 return <div className="segmented-control" role="tablist" aria-label={label} ref={ref}>{options.map((option,i)=><button type="button" role="tab" id={`${panelId}-tab-${option.value}`} aria-controls={panelId} aria-selected={value===option.value} tabIndex={value===option.value?0:-1} key={option.value} onClick={()=>onChange(option.value)} onKeyDown={e=>{let next=i;if(e.key==="ArrowRight")next=(i+1)%options.length;else if(e.key==="ArrowLeft")next=(i+options.length-1)%options.length;else if(e.key==="Home")next=0;else if(e.key==="End")next=options.length-1;else return;e.preventDefault();onChange(options[next].value);(ref.current?.querySelectorAll<HTMLButtonElement>("[role=tab]")[next])?.focus();}}>{option.label}</button>)}</div>;
}
