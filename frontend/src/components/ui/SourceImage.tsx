"use client";
import {useState} from "react";
export function SourceImage({url,name,className=""}:{url?:string|null;name:string;className?:string}){
 const [failed,setFailed]=useState<string|null>(null);
 if(!url||failed===url)return null;
 // Dynamic source imagery: deliberately no arbitrary server image proxy.
 // eslint-disable-next-line @next/next/no-img-element
 return <img className={`source-image ${className}`} src={url} alt={name} loading="lazy" referrerPolicy="no-referrer" onError={()=>setFailed(url)}/>;
}
