"use client";
import { useState } from "react";
import { accountInputToUtc,accountTimeInput } from "../../lib/account-time";
export function AccountDateTimeInput({label,value,zone,onChange,disabled=false}:{label:string;value:string;zone:string;onChange:(value:string)=>void;disabled?:boolean}) {
  const [draft,setDraft]=useState<{value:string;zone:string;text:string;error:string}>();
  const current=draft?.value===value&&draft.zone===zone?draft:undefined;
  return <label>{label}<input type="datetime-local" step="1" disabled={disabled} value={current?.text??accountTimeInput(value,zone)} aria-invalid={!!current?.error} onChange={event=>{
    const text=event.target.value;let next="",error="";
    try{next=accountInputToUtc(text,zone);}catch(reason){error=reason instanceof Error?reason.message:"Choose a valid date and time.";}
    setDraft({value:next,zone,text,error});onChange(next);
  }}/><span className="small muted">Account timezone: {zone}</span>{current?.error&&<span role="alert">{current.error}</span>}</label>;
}
