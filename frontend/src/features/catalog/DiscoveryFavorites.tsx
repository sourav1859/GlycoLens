"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { api } from "../../lib/application-api";

type Favorite={kind:string;source_id:string;release_id:string;target:"canonical"|"discovery";name:string;available:boolean;can_log:boolean};
export function DiscoveryFavorites(){
 const path=usePathname(),base=path?.startsWith("/demo")?"/demo":"";
 const [rows,setRows]=useState<Favorite[]>([]),[next,setNext]=useState<string|null>(null),[error,setError]=useState(""),[busy,setBusy]=useState(false);
 async function load(after?:string){setBusy(true);setError("");try{const result=await api(`/catalog/favorites/v2${after?`?after=${encodeURIComponent(after)}`:""}`);if(!Array.isArray(result.favorites))throw new Error("Favorites failed validation");setRows(prior=>after?[...prior,...result.favorites]:result.favorites);setNext(result.next_cursor);}catch(e){setError(e instanceof Error?e.message:"Favorites unavailable");}finally{setBusy(false);}}
 useEffect(()=>{let live=true;void api("/catalog/favorites/v2").then(result=>{if(!Array.isArray(result.favorites))throw new Error("Favorites failed validation");if(live){setRows(result.favorites);setNext(result.next_cursor);}}).catch(e=>{if(live)setError(e.message);});return()=>{live=false;};},[]);
 return <section className="surface">{error&&<p role="alert" className="error-message">{error}</p>}<p role="status">{busy?"Loading favorites…":rows.length?"Your saved catalog references":"No saved favorites yet. Find recipes and products in Search."}</p>{rows.map(row=>{
  const params=`catalog_target=${row.target}&catalog_release=${row.release_id}&catalog_kind=${row.kind}&catalog_source=${row.source_id}`;
  return <article className="food-result" key={`${row.kind}:${row.source_id}`}><div><strong>{row.name}</strong>{!row.available?<p>This saved version is unavailable. Search again for current facts.</p>:!row.can_log&&<p>Source details available; meal calculations are unavailable.</p>}</div>{row.available&&<Link className="button secondary compact" href={`${base}/${row.can_log?"meals/new":"search"}?${params}`}>{row.can_log?"Use in a meal":"View source details"}</Link>}<button className="button secondary compact" disabled={busy} onClick={()=>{setBusy(true);setError("");void api("/catalog/favorites/v2",{method:"POST",body:JSON.stringify({target:row.target,release_id:row.release_id,kind:row.kind,source_id:row.source_id,enabled:false})}).then(()=>load()).catch(e=>{setError(e.message);setBusy(false);});}}>Remove favorite</button></article>;
 })}{next&&<button className="button secondary" disabled={busy} onClick={()=>void load(next)}>Load more favorites</button>}</section>;
}
