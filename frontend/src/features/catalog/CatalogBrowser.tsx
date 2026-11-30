"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { api } from "../../lib/application-api";
import { catalogDraft, isCatalogResult, type CatalogDraft, type CatalogKind, type CatalogResult } from "../../lib/catalog";
import { nutrientFields, displayNutrient } from "../../lib/meal-facts";
import { DiscoveryCatalogBrowser, type DiscoveryInitial } from "./DiscoveryCatalogBrowser";
import type { CustomizedDraft } from "../../lib/discovery";
import { RefreshCatalog } from "./RefreshCatalog";
import { RefreshDetail } from "./RefreshDetail";

export function CanonicalCatalogBrowser({onAdd,onCustomize,initial}:{onAdd?:(draft:CatalogDraft)=>void;onCustomize?:(drafts:CatalogDraft[],name:string)=>void;initial?:{release:string;kind:CatalogKind;source:string}}) {
 const [q,setQ]=useState(""),[kind,setKind]=useState<CatalogKind>("recipe"),[code,setCode]=useState("");
 const [rows,setRows]=useState<CatalogResult[]>([]),[selected,setSelected]=useState<CatalogResult|null>(null),[more,setMore]=useState(false);
 const [busy,setBusy]=useState(false),[error,setError]=useState(""),[notice,setNotice]=useState("");
 const generation=useRef(0);
 useEffect(()=>{if(!initial)return;let live=true;void api(`/catalog/${initial.release}/${initial.kind}/${initial.source}`).then(value=>{const row={...value,kind:initial.kind,source_id:initial.source};if(!isCatalogResult(row))throw new Error("Catalog facts failed validation");if(live)setSelected(row);}).catch(e=>{if(live)setError(e.message);});return()=>{live=false;};},[initial]);
 async function run(work:()=>Promise<void>){setBusy(true);setError("");setNotice("");try{await work();}catch(e){setError(e instanceof Error?e.message:"Catalog unavailable");}finally{setBusy(false);}}
 async function search(append=false){const ticket=++generation.current;const result=await api(`/catalog/search?kind=${kind}&q=${encodeURIComponent(q)}${append&&rows.length?`&after=${rows[rows.length-1].source_id}`:""}`);if(ticket!==generation.current)return;if(!Array.isArray(result.entries)||!result.entries.every(isCatalogResult))throw new Error("Catalog results failed validation");setRows(previous=>append?[...previous,...result.entries]:result.entries);setMore(result.entries.length===25);setNotice(result.entries.length?"Select a result to review its source nutrition basis.":"No matching published records. Try another name or a provider lookup in Add meal.");}
 async function customize(row:CatalogResult){const components=row.entry.components??[];if(!components.length)throw new Error("Ingredient editing is unavailable for this recipe");const drafts:CatalogDraft[]=[];for(const component of components){const result=await api(`/catalog/${row.release_id}/ingredient/${component.source_id}`);const resolved={...result,kind:"ingredient",source_id:component.source_id};if(!isCatalogResult(resolved))throw new Error("Recipe ingredient facts are unavailable");drafts.push({...catalogDraft(resolved),amount:component.grams,unit:"g"});}onCustomize?.(drafts,`${row.entry.name} (customized)`.slice(0,200));setNotice("Ingredient draft added. All listed ingredients, including optional lines, are included. Review quantities and remove any you omit. Nutrition will be recalculated from ingredients.");}
 return <><form onSubmit={e=>{e.preventDefault();void run(()=>search());}}><div className="form-grid"><label>Catalog type<select value={kind} onChange={e=>{generation.current++;setKind(e.target.value as CatalogKind);setRows([]);setMore(false);setSelected(null);}}><option value="recipe">Recipes</option><option value="product">Products</option><option value="ingredient">Ingredients</option></select></label><label>Name begins with<input minLength={2} maxLength={100} required value={q} onChange={e=>{generation.current++;setQ(e.target.value);setRows([]);setMore(false);}}/></label></div><button className="button" disabled={busy}>Search catalog</button></form>
 <form onSubmit={e=>{e.preventDefault();void run(async()=>{const result=await api(`/catalog/barcode/${encodeURIComponent(code)}`);if(!isCatalogResult(result))throw new Error("Product facts failed validation");setSelected(result);});}}><label>Product barcode<input value={code} inputMode="numeric" pattern="[0-9]{8,14}" required maxLength={14} onChange={e=>setCode(e.target.value)}/></label><button className="button secondary" disabled={busy}>Find catalog barcode</button></form>
 {error&&<p role="alert" className="error-message">{error}</p>}<p role="status">{busy?"Loading catalog…":notice}</p>
 {rows.map(row=><article className="food-result" key={`${row.release_id}:${row.kind}:${row.source_id}`}><strong>{row.entry.name}</strong><button className="button secondary compact" disabled={busy} onClick={()=>setSelected(row)}>View nutrition</button></article>)}
 {more&&<button className="button secondary" disabled={busy} onClick={()=>void run(()=>search(true))}>Load more results</button>}
 {selected&&<section className="surface" aria-label="Catalog detail"><h2>{selected.entry.name}</h2><p className="muted">Source catalog · {selected.entry.basis==="per_recipe"?`facts for the whole recipe; yield ${selected.entry.yield_servings} servings`:selected.entry.basis==="per_serving"?"facts per serving":"facts per 100 g"}. Check the recipe or package for your preparation. This is not an allergy or medical-safety assessment.</p><dl className="nutrition-totals">{nutrientFields.map(n=><div key={n}><dt>{n.replace("_g","")}</dt><dd>{displayNutrient(Number(selected.entry.nutrients[n]))} {n==="calories"?"kcal":"g"}</dd></div>)}</dl>
 <p className="small muted">Source: {selected.entry.attribution?.source??"Source catalog"} {selected.entry.attribution?.url&&/^https?:\/\//.test(selected.entry.attribution.url)&&<a href={selected.entry.attribution.url} target="_blank" rel="noreferrer">View source</a>}</p>
 {Array.isArray(selected.entry.instructions)?<ol>{selected.entry.instructions.map((step,i)=><li key={i}>{step}</li>)}</ol>:selected.entry.instructions&&<p>{selected.entry.instructions}</p>}
 <div className="intro-actions">{onAdd?<button className="button" disabled={busy} onClick={()=>{onAdd(catalogDraft(selected));setNotice("Added to your meal draft. Review the portion and calculate totals before saving.");}}>Add to meal draft</button>:<Link className="button" href={`/meals/new?catalog_release=${selected.release_id}&catalog_kind=${selected.kind}&catalog_source=${selected.source_id}`}>Use in a meal</Link>}
 {onCustomize&&!!selected.entry.components?.length&&<button className="button secondary" disabled={busy} onClick={()=>void run(()=>customize(selected))}>Customize ingredient amounts</button>}
 <button className="button secondary" disabled={busy} onClick={()=>void run(async()=>{await api("/catalog/favorites",{method:"POST",body:JSON.stringify({release_id:selected.release_id,kind:selected.kind,source_id:selected.source_id,enabled:true})});setNotice("Saved to your favorites.");})}>Save favorite</button></div></section>}
 </>;
}

type BrowserProps=Omit<Parameters<typeof CanonicalCatalogBrowser>[0],"initial">&{initial?:DiscoveryInitial;onCustom?:(draft:CustomizedDraft)=>void};
export function CatalogBrowser(props:BrowserProps){
 const [status,setStatus]=useState<{enabled?:boolean;ui_refresh_enabled?:boolean;counts?:Record<string,number>;cuisines?:{id:string;name:string}[];categories?:{id:string;name:string}[]}|null>(null),[statusError,setStatusError]=useState(false);
 useEffect(()=>{let live=true;void api("/catalog/status").then(value=>{if(live)setStatus(value);}).catch(()=>{if(live)setStatusError(true);});return()=>{live=false;};},[]);
 if(!status&&!statusError)return <p role="status">Loading catalog availability…</p>;
 if(statusError&&!props.initial)return <p role="alert">Catalog availability could not be checked. Reload to retry.</p>;
 if(status?.enabled&&(!props.initial||props.initial.target==="discovery")){
  if(status.ui_refresh_enabled&&!props.onAdd&&!props.onCustom)return props.initial?<RefreshDetail initial={props.initial}/>:<RefreshCatalog options={status}/>;
  return <DiscoveryCatalogBrowser onAdd={props.onAdd} onCustom={props.onCustom} initial={props.initial} options={status}/>;
 }
 return <>{statusError&&<p className="small muted">Full catalog status is unavailable. The existing catalog is shown; retry this page for full discovery.</p>}<CanonicalCatalogBrowser {...props}/></>;
}
