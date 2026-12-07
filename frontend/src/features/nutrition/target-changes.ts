"use client";
import { useEffect, useState } from "react";
import { useAccount } from "../auth/AccountProvider";

export const targetChangeEvent="glycolens:nutrition-targets-changed";
type Change={owner:string;origin:string;kind:"nutrition-targets"};
let origin="";
function tabOrigin(){return origin||=(crypto.randomUUID());}
function isChange(value:unknown):value is Change{
 const c=value as Change;return !!c&&c.kind==="nutrition-targets"&&typeof c.owner==="string"&&typeof c.origin==="string";
}
export function announceTargetChange(owner:string){
 const change:Change={owner,origin:tabOrigin(),kind:"nutrition-targets"};
 window.dispatchEvent(new CustomEvent(targetChangeEvent,{detail:change}));
 // No calorie values, names, or other nutrition facts cross tabs.
 try{if(typeof BroadcastChannel==="function"){const channel=new BroadcastChannel(`glycolens-nutrition-targets:${owner}`);channel.postMessage(change);channel.close();}}catch{/* Local refresh still works when channels are unavailable. */}
}
export function useTargetVersion(otherTabsOnly=false){
 const {session}=useAccount(),owner=session?.user.id??"";
 const [revision,setRevision]=useState({owner:"",version:0});
 useEffect(()=>{
  if(!owner)return;
  const receive=(value:unknown)=>{if(isChange(value)&&value.owner===owner)setRevision(old=>({owner,version:old.owner===owner?old.version+1:1}));};
  const local=(event:Event)=>{if(!otherTabsOnly)receive((event as CustomEvent).detail);};
  let channel:BroadcastChannel|null=null;
  window.addEventListener(targetChangeEvent,local);
  try{if(typeof BroadcastChannel==="function"){channel=new BroadcastChannel(`glycolens-nutrition-targets:${owner}`);channel.onmessage=event=>{if(isChange(event.data)&&event.data.origin!==tabOrigin())receive(event.data);};}}catch{/* Browser focus also revalidates summaries below. */}
  const focus=()=>setRevision(old=>({owner,version:old.owner===owner?old.version+1:1}));
  window.addEventListener("focus",focus);
  return()=>{channel?.close();window.removeEventListener(targetChangeEvent,local);window.removeEventListener("focus",focus);};
 },[owner,otherTabsOnly]);
 return revision.owner===owner?revision.version:0;
}
