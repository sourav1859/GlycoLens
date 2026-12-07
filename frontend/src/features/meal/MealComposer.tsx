"use client";
import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { BrowserMultiFormatReader, type IScannerControls } from "@zxing/browser";
import { api, ApiError } from "../../lib/application-api";
import { displayNutrient, expectedFacts, isFood, isMeal, nutrientFields, type DraftItem, type Food, type Meal } from "../../lib/meal-facts";
import { useAccount } from "../auth/AccountProvider";
import { PageIntro } from "../../components/layout/PageIntro";
import { AsyncState } from "../../components/ui/AsyncState";

import { useWorkspace } from "../simulation/Workspace";
import { useMealDrafts } from "./MealDrafts";
import { CatalogBrowser } from "../catalog/CatalogBrowser";
import { catalogDraft, catalogItem, isCatalogResult, type CatalogDraft } from "../../lib/catalog";
import { customizedItem, customizationDraft, isDiscoveryDetail, limitationText, type CustomizedDraft, type DiscoveryDetail } from "../../lib/discovery";
import type { DiscoveryInitial } from "../catalog/DiscoveryCatalogBrowser";

import { useMealPreview } from "./useMealPreview";
import { SourceImage } from "../../components/ui/SourceImage";
import { useForecastSelection } from "../forecast/MealForecastSelection";
import { AccountDateTimeInput } from "../../components/ui/AccountDateTimeInput";
import { mealLogReturnPath } from "./meal-log-navigation";
import { announceMealChange } from "./meal-changes";

type Ingredient = { name:string; quantity:number; unit:string; needs_review:boolean };
export function MealComposer({ initialMode="search", mealId, copyId, initialCatalog, initialSlot="",initialAt="",onSaved,draftNamespace="",compact=false,returnTo,onReload }: { compact?:boolean; initialMode?:string; mealId?:string; copyId?:string; initialCatalog?:DiscoveryInitial;initialSlot?:string;initialAt?:string;onSaved?:(id:string)=>void;draftNamespace?:string;returnTo?:string;onReload?:()=>void }) {
  const { account,session } = useAccount(), router=useRouter();
  const {workspace,simulation,base,source}=useWorkspace();
  const drafts=useMealDrafts(),draftKey=`${account?.user_id}:${workspace}:${mealId?`edit:${mealId}`:copyId?`copy:${copyId}`:simulation?source?.id??"none":"new"}${draftNamespace?`:${draftNamespace}`:""}`;
  const [initialDraft]=useState(()=>drafts.read(draftKey));
  const [existingLoaded,setExistingLoaded]=useState(!(mealId||copyId)||!!initialDraft);
  const [mode,setMode]=useState(initialDraft?.mode??initialMode), [query,setQuery]=useState(initialDraft?.query??""), [code,setCode]=useState(initialDraft?.code??""), [recipe,setRecipe]=useState(initialDraft?.recipe??"");
  const [items,setItems]=useState<DraftItem[]>(initialDraft?.items??[]), [foods,setFoods]=useState<Food[]>(initialDraft?.foods??[]), [ingredients,setIngredients]=useState<Ingredient[]>(initialDraft?.ingredients??[]);
  const [name,setName]=useState(initialDraft?.name??"My meal"), [servings,setServings]=useState(initialDraft?.servings??1), [portion,setPortion]=useState(initialDraft?.portion??1), [at,setAt]=useState(initialDraft?.at??""),[consumedAt,setConsumedAt]=useState(initialDraft?.consumedAt??"");
  const [state,setState]=useState<"planned"|"logged">(initialDraft?.state??"planned"), [meal,setMeal]=useState<Meal|undefined>(initialDraft?.meal), [confirmed,setConfirmed]=useState(false);
  const [busy,setBusy]=useState(""), [error,setError]=useState(""), [notice,setNotice]=useState("");
  const [catalogItems,setCatalogItems]=useState<CatalogDraft[]>(initialDraft?.catalogItems??[]);
  const [customizedItems,setCustomizedItems]=useState<CustomizedDraft[]>(initialDraft?.customizedItems??[]);
  const [barcodeCandidate,setBarcodeCandidate]=useState<DiscoveryDetail|null>(null),[providerFallback,setProviderFallback]=useState(false);
  const [selectionLoading,setSelectionLoading]=useState(compact&&!!initialCatalog&&!initialDraft);
  const [selectionRetry,setSelectionRetry]=useState(0);
  const [image,setImage]=useState<string|null>(null);
  const saveLock=useRef(false);
  const alive=useRef(true),operation=useRef(0);const [conflict,setConflict]=useState(false);
  useEffect(()=>{alive.current=true;const ticket=++operation.current;return()=>{alive.current=false;operation.current=ticket+1;};},[draftKey]);
  const [consumedTimeInvalid,setConsumedTimeInvalid]=useState(false);
  const invalidTimes=!at||(state==="logged"&&consumedTimeInvalid);
  const forecast=useForecastSelection(),[forecastAfterSave,setForecastAfterSave]=useState(false);
  const [mealType,setMealType]=useState(initialDraft?.mealType??initialSlot);
  const requestKey=useRef(initialDraft?.requestKey??""), video=useRef<HTMLVideoElement>(null), scanner=useRef<IScannerControls | undefined>(undefined);
  useEffect(()=>{
    if(!compact||!initialCatalog||initialDraft)return;
    let active=true;
    const {release,kind,source:sourceId,target}=initialCatalog;
    void api(target==="canonical"?`/catalog/${release}/${kind}/${sourceId}`:`/catalog/discovery/${release}/${kind}/${sourceId}`).then(value=>{
      const resolved=target==="canonical"?{...value,kind,source_id:sourceId}:isDiscoveryDetail(value)&&value.can_log?value.canonical:null;
      if(!isCatalogResult(resolved))throw new Error("This food is unavailable for meal logging. Review the current catalog.");
      if(active){setCatalogItems([catalogDraft(resolved)]);setName(resolved.entry.name.slice(0,200));setImage(value.image_url??null);setConfirmed(false);}
    }).catch(e=>{if(active)setError(e instanceof Error?e.message:"Food unavailable");}).finally(()=>{if(active)setSelectionLoading(false);});
    return()=>{active=false;};
  },[compact,initialCatalog,initialDraft,selectionRetry]);
  useEffect(() => () => scanner.current?.stop(), []);
  useEffect(() => { scanner.current?.stop(); }, [mode]);
  useEffect(() => {
    if(initialDraft&&(!compact||initialDraft.at))return;
    let active=true;
    void api(mealId || copyId ? `/meals/${mealId || copyId}` : simulation&&source?`/simulation/sources/${source.id}`:"/nutrition").then(async value => {
      if (!active) return;
      if (mealId || copyId) {
        if (!Array.isArray(value) || !isMeal(value[0])) throw new Error("Meal unavailable");
        const original=value[0];
        if(original.workspace!==workspace){router.replace(`${original.workspace==="personal"?"":"/demo"}/meals/${original.id}`);return;}
        setMeal(mealId ? original : undefined); setName(copyId ? `Copy of ${original.name}`.slice(0,200) : original.name);
        const direct=(original.nutrition_provenance.catalog_snapshots??[]).filter(s=>s.customization_group===undefined);
        const resolved=copyId?await Promise.all(direct.map(async s=>{const result={...await api(`/catalog/${s.release_id}/${s.entity_type}/${s.source_id}`),kind:s.entity_type,source_id:s.source_id};if(!isCatalogResult(result))throw new Error("Current catalog facts are unavailable. Replace this food in a new draft.");return {release_id:result.release_id,entry:result.entry,amount:String(s.amount),unit:s.unit};})):direct.map(s=>({release_id:s.release_id,entry:s.entry,amount:String(s.amount),unit:s.unit}));
        const custom=(original.nutrition_provenance.customization_snapshots??[]).map(customizationDraft);
        if(copyId)for(const draft of custom){const result={...await api(`/catalog/${draft.release_id}/recipe/${draft.entry.source_id}`),kind:"recipe",source_id:draft.entry.source_id};if(!isCatalogResult(result)||result.entry.fingerprint!==draft.entry.fingerprint)throw new Error("Recipe facts changed or logging is unavailable. Replace this recipe in a new draft.");}
        if(!active)return;setCatalogItems(resolved);setCustomizedItems(custom);
        const copied=copyId?(original.meal_items??[]).map(row=>({food:row.foods,grams:row.grams})):original.nutrition_provenance.food_snapshots.map(f=>({food:{...f,id:f.food_id},grams:f.grams}));if(!copied?.every(i=>isFood(i.food)&&i.food.id))throw new Error("Current food facts are unavailable; review the foods again");setItems(copied);
        setMealType(initialSlot||original.meal_type||"");setAt(copyId&&!simulation?(initialAt||new Date().toISOString()):original.recorded_at); setConsumedAt(copyId?"":original.consumed_at??original.recorded_at); setState(mealId && original.state==="logged" ? "logged" : "planned");
      } else if(simulation) {if(!source||!value.clock_at)throw new Error("Open a saved simulation session before adding a virtual meal");setAt(value.clock_at);} else setAt(initialAt||new Date().toISOString());
    }).catch(reason=>{if(active)setError(reason instanceof Error?reason.message:"Meal unavailable");}).finally(()=>{if(active)setExistingLoaded(true);});
    return ()=>{active=false;};
  }, [mealId,copyId,initialDraft,simulation,source,workspace,router,initialAt,initialSlot,compact]);
  useEffect(()=>{if(items.length||catalogItems.length||customizedItems.length||recipe||query||code||name!=="My meal")drafts.write(draftKey,{mode,query,code,recipe,items,catalogItems,customizedItems,foods,ingredients,name,servings,portion,at,consumedAt,state,meal,requestKey:requestKey.current,mealType});},[drafts,draftKey,mode,query,code,recipe,items,catalogItems,customizedItems,foods,ingredients,name,servings,portion,at,consumedAt,state,meal,mealType]);
  useEffect(()=>{if(!items.length&&!catalogItems.length&&!customizedItems.length)return;const warn=(event:BeforeUnloadEvent)=>{event.preventDefault();event.returnValue="";};window.addEventListener("beforeunload",warn);return()=>window.removeEventListener("beforeunload",warn);},[items.length,catalogItems.length,customizedItems.length]);
  function changed() { setConfirmed(false); requestKey.current=""; }
  function saveItems(){return [...items.map(i=>({food_id:i.food.id,grams:i.grams/servings*portion,expected_facts:expectedFacts(i.food)})),...catalogItems.map(catalogItem),...customizedItems.map(customizedItem)];}
  async function action(label:string, work:()=>Promise<void>) {
    const ticket=operation.current;setBusy(label); setError(""); try { await work(); } catch(reason) { if(alive.current&&ticket===operation.current){setError(reason instanceof Error?reason.message:"Request failed");if(mealId&&(reason as {status?:number}).status===409)setConflict(true);} } finally { if(alive.current&&ticket===operation.current)setBusy(""); }
  }
  async function barcode(value:string) {
    if (!/^\d{8,14}$/.test(value)) throw new Error("Enter an 8–14 digit product barcode");
    setBarcodeCandidate(null);setProviderFallback(false);
    let status;
    try{status=await api("/catalog/status");}catch(e){if(e instanceof ApiError&&e.status>=500)setProviderFallback(true);throw e;}
    if(status.enabled){
      try{const candidate=await api(`/catalog/lookup/${value}`);if(!isDiscoveryDetail(candidate))throw new Error("Catalog product failed validation");setBarcodeCandidate(candidate);setFoods([]);setNotice("Catalog match found. Review its source and meal availability.");return;}
      catch(e){if(e instanceof ApiError&&e.status===404){setProviderFallback(true);setFoods([]);setNotice("No catalog barcode match. You can explicitly try the external product provider.");return;}if(e instanceof ApiError&&e.status>=500)setProviderFallback(true);throw e;}
    }
    const food=await api(`/foods/barcode/${value}`); if(!isFood(food))throw new Error("Product facts failed validation"); setFoods([food]);
  }
  async function scan() {
    if(!video.current || !navigator.mediaDevices?.getUserMedia) throw new Error("Camera unavailable. Enter the barcode number instead.");
    scanner.current?.stop();
    scanner.current=await new BrowserMultiFormatReader().decodeFromVideoDevice(undefined,video.current,(result,_error,controls)=>{
      if(result) {controls.stop();setCode(result.getText());void action("Looking up product",()=>barcode(result.getText()));}
    });
  }
  const itemCount=items.length+catalogItems.length+customizedItems.reduce((n,c)=>n+c.components.filter(v=>v.included).length,0);
  const portionValid=itemCount>0&&itemCount<=100&&Number.isFinite(servings)&&servings>0&&Number.isFinite(portion)&&portion>0&&items.every(i=>i.food.id&&Number.isFinite(i.grams)&&i.grams>0&&i.grams/servings*portion<=10000)&&catalogItems.every(i=>Number.isFinite(Number(i.amount))&&Number(i.amount)>0&&Number(i.amount)<=10000)&&customizedItems.every(c=>Number(c.batch_yield)>0&&Number(c.consumed_servings)>0&&c.components.filter(v=>v.included).every(v=>Number(v.grams)>0&&Number(v.grams)<=10000));
  const preview=useMealPreview(saveItems(),portionValid,mealId,meal?.revision??0),reviewedTotals=preview.totals;
  const valid=portionValid&&reviewedTotals&&Number.isFinite(Date.parse(at))&&/(?:Z|[+-]\d\d:\d\d)$/.test(at);
  if(!existingLoaded)return <AsyncState title="Loading saved meal…"/>;
  if(mealId&&!meal)return <AsyncState title="Meal unavailable" message={error||"Reload the saved meal before editing."} error retry={onReload?()=>{drafts.clear(draftKey);onReload();}:undefined}/>;
  if(meal?.state==="cancelled")return <AsyncState title="This meal was cancelled" message="Use Copy as new draft on the meal detail page."/>;
  return <div className={compact?"compact-meal-review":"meal-composer"}>{!compact&&<PageIntro eyebrow="Review before saving" title={mealId?"Edit meal":"Add a meal"} description="Search provider food facts, scan a product, or review recipe ingredients. Saved totals are calculated by the server."/>}
    {error&&<p role="alert" className="error-message">{error}</p>}{(conflict||!!preview.error)&&onReload&&<p>Reload the saved meal to review its latest details before editing again. <button className="button secondary" disabled={!!busy} onClick={()=>{drafts.clear(draftKey);onReload();}}>Reload saved meal</button></p>}<p role="status">{busy||notice}</p>
    <div className="dashboard-grid">{!compact&&<section className="surface"><h2>Find food facts</h2><p className="muted small">Choose catalog facts or a provider lookup, then review quantities and source nutrition.</p>
      <div className="intro-actions" role="group" aria-label="Entry method">{["catalog","search","barcode","recipe"].map(m=><button className="button secondary compact" key={m} aria-pressed={mode===m} onClick={()=>setMode(m)}>{m==="catalog"?"Catalog":m==="search"?"Food search":m==="barcode"?"Product scan":"Recipe draft"}</button>)}</div>
      {mode==="catalog"&&<CatalogBrowser initial={initialCatalog} onAdd={draft=>{setCatalogItems([...catalogItems,draft]);changed();}} onCustom={draft=>{setCustomizedItems([...customizedItems,draft]);setName(`${draft.entry.name} (customized)`.slice(0,200));changed();}} onCustomize={(drafts,title)=>{setCatalogItems([...catalogItems,...drafts]);setName(title);changed();}}/>}
      {mode==="search"&&<form onSubmit={e=>{e.preventDefault();void action("Searching",async()=>{const found=await api(`/foods/search?q=${encodeURIComponent(query)}`);const values=[...(found.foods??[]),...(found.candidates??[])];if(!values.every(isFood))throw new Error("Food results failed validation");setFoods(values);setNotice(found.notice??`${values.length} food matches`);});}}><label>Food name<input required minLength={2} maxLength={100} value={query} onChange={e=>setQuery(e.target.value)}/></label><button className="button" disabled={!!busy}>Search foods</button></form>}
      {mode==="barcode"&&<><label>Barcode number<input inputMode="numeric" value={code} onChange={e=>setCode(e.target.value)}/></label><div className="intro-actions"><button className="button" disabled={!!busy} onClick={()=>void action("Looking up product",()=>barcode(code))}>Look up product</button><button className="button secondary" disabled={!!busy} onClick={()=>void action("Starting camera",scan)}>Start camera</button><button className="button secondary" onClick={()=>scanner.current?.stop()}>Stop camera</button></div><video ref={video} muted playsInline className="scanner-preview" aria-label="Barcode preview"/><p className="small muted">If camera access is denied, enter the barcode manually. Check the product label and serving basis.</p></>}
      {mode==="recipe"&&<><label>Recipe text<textarea maxLength={4000} value={recipe} onChange={e=>setRecipe(e.target.value)} placeholder="Enter ingredients and recipe yield; do not include health or patient details"/></label><button className="button" disabled={!!busy||recipe.trim().length<3} onClick={()=>void action("Extracting ingredient draft",async()=>{const result=await api("/meals/parse-recipe",{method:"POST",body:JSON.stringify({text:recipe})});setIngredients(result.ingredients);setServings(result.servings);changed();})}>Extract draft</button><p className="small muted">Extraction produces an editable draft. Match every ingredient to food facts and measure grams; cups and pieces are not silently converted.</p>{ingredients.map((ingredient,index)=><div className="ingredient-row" key={index}><label>Ingredient {index+1}<input value={ingredient.name} onChange={e=>setIngredients(ingredients.map((v,i)=>i===index?{...v,name:e.target.value}:v))}/></label><span>{ingredient.quantity} {ingredient.unit} · review required</span><button className="button secondary compact" onClick={()=>{setQuery(ingredient.name);setMode("search");}}>Find food facts</button></div>)}</>}
      {barcodeCandidate&&<section className="surface" aria-label="Catalog barcode match"><h3>{barcodeCandidate.name}</h3><p>Source catalog ? {barcodeCandidate.reported_basis} ? review the source nutrition before adding.</p>{limitationText(barcodeCandidate.reason_codes).map(message=><p key={message}>{message}</p>)}{barcodeCandidate.can_log&&barcodeCandidate.canonical?<button className="button" disabled={!!busy} onClick={()=>{setCatalogItems([...catalogItems,catalogDraft(barcodeCandidate.canonical!)]);changed();setBarcodeCandidate(null);setNotice("Catalog product added. Review grams and calculate totals.");}}>Add catalog product</button>:<p>Meal logging is unavailable for this source product.</p>}</section>}
      {providerFallback&&<button className="button secondary" disabled={!!busy} onClick={()=>void action("Looking up external product provider",async()=>{const food=await api(`/foods/barcode/${encodeURIComponent(code)}`);if(!isFood(food))throw new Error("Provider product facts failed validation");setFoods([food]);setProviderFallback(false);setNotice("External provider result. Review its label, nutrition and source.");})}>Try external product provider</button>}
      {foods.map((food,index)=><article className="food-result" key={`${food.source}:${food.source_food_id}:${index}`}><div><strong>{food.name}</strong><p className="small muted">{food.source} · facts per {food.nutrient_basis_g??100} g</p></div><button className="button secondary compact" disabled={!!busy} onClick={()=>void action("Loading food facts",async()=>{const resolved=food.id?food:await api(`/foods/usda/${encodeURIComponent(food.source_food_id)}`);if(!isFood(resolved)||!resolved.id)throw new Error("Food requires verified facts");setItems([...items,{food:resolved,grams:100}]);changed();})}>Add food</button></article>)}
    </section>}<section className="surface"><h2>{compact?"Review your meal":"Meal review"}</h2>{compact&&<><SourceImage url={image} name="" className="meal-review-image"/>{selectionLoading&&<p role="status">Loading selected food...</p>}{!selectionLoading&&!catalogItems.length&&error&&<button className="button secondary" onClick={()=>{setSelectionLoading(true);setError("");setSelectionRetry(n=>n+1);}}>Retry selected food</button>}</>}{!mealId&&items.length>0&&<button className="button secondary compact" disabled={!!busy} onClick={()=>void action("Refreshing food facts",async()=>{const result=await api("/foods/cached",{method:"POST",body:JSON.stringify({ids:items.map(i=>i.food.id)})});if(!Array.isArray(result.foods)||!result.foods.every(isFood))throw new Error("Updated facts failed validation");const byId=new Map<string,Food>(result.foods.map((f:Food)=>[f.id!,f]));if(items.some(i=>!byId.has(i.food.id!)))throw new Error("Some food facts are unavailable");setItems(items.map(i=>({...i,food:byId.get(i.food.id!)!})));changed();})}>Refresh food facts for review</button>}<label>Meal name<input maxLength={200} value={name} onChange={e=>{setName(e.target.value);changed();}}/></label>
      {(!compact||items.length>0)&&<div className="form-grid"><label>Recipe yield in servings<input type="number" min="0.01" max="1000" step="any" value={servings} onChange={e=>{setServings(Number(e.target.value));changed();}}/></label><label>Servings in this meal<input type="number" min="0.01" max="1000" step="any" value={portion} onChange={e=>{setPortion(Number(e.target.value));changed();}}/></label></div>}
      {items.map((item,index)=><div className="ingredient-row" key={index}><div><strong>{item.food.name}</strong><p className="small muted">{item.food.source}</p></div><label>Ingredient grams in recipe<input type="number" min="0.001" max="10000" step="any" value={item.grams} onChange={e=>{setItems(items.map((v,i)=>i===index?{...v,grams:Number(e.target.value)}:v));changed();}}/></label><button className="button secondary compact" onClick={()=>{setItems(items.filter((_,i)=>i!==index));changed();}}>Remove</button></div>)}
      {catalogItems.map((item,index)=><div className="ingredient-row" key={`catalog:${index}`}><div><strong>{item.entry.name}</strong><p className="small muted">Catalog · {item.entry.basis==="per_recipe"?`whole recipe / ${item.entry.yield_servings} servings`:item.entry.basis}</p></div><label>Amount in this meal ({item.unit})<input type="number" min="0.001" max="10000" step="any" value={item.amount} onChange={e=>{setCatalogItems(catalogItems.map((v,i)=>i===index?{...v,amount:e.target.value}:v));changed();}}/></label>{!compact&&<button className="button secondary compact" onClick={()=>{setCatalogItems(catalogItems.filter((_,i)=>i!==index));changed();}}>Remove catalog item</button>}</div>)}
      {customizedItems.map((custom,index)=><section className="surface" key={`custom:${index}`} aria-label="Customized recipe batch"><h3>{custom.entry.name} (customized)</h3><p className="small muted">Ingredient grams describe the whole batch. The server scales included ingredients to the consumed servings once and recalculates nutrition.</p><div className="form-grid"><label>Customized batch yield<input type="number" min="0.001" max="10000" step="any" value={custom.batch_yield} onChange={e=>{setCustomizedItems(customizedItems.map((v,i)=>i===index?{...v,batch_yield:e.target.value}:v));changed();}}/></label><label>Customized servings in this meal<input type="number" min="0.001" max="10000" step="any" value={custom.consumed_servings} onChange={e=>{setCustomizedItems(customizedItems.map((v,i)=>i===index?{...v,consumed_servings:e.target.value}:v));changed();}}/></label></div>{custom.components.map((component,line)=><div className="ingredient-row" key={line}><label><input type="checkbox" checked={component.included} onChange={e=>{setCustomizedItems(customizedItems.map((v,i)=>i===index?{...v,components:v.components.map((c,j)=>j===line?{...c,included:e.target.checked}:c)}:v));changed();}}/>Include {component.name??`ingredient ${line+1}`}</label><label>Whole-batch grams, ingredient {line+1}<input type="number" min="0.001" max="10000" step="any" value={component.grams} onChange={e=>{setCustomizedItems(customizedItems.map((v,i)=>i===index?{...v,components:v.components.map((c,j)=>j===line?{...c,grams:e.target.value}:c)}:v));changed();}}/></label></div>)}<button className="button secondary compact" onClick={()=>{setCustomizedItems(customizedItems.filter((_,i)=>i!==index));changed();}}>Remove customized recipe</button></section>)}
      {!compact&&<button className="button secondary" disabled={!!busy||!portionValid} onClick={()=>{changed();preview.retry();}}>Calculate totals for review</button>}
      <div aria-live="polite" aria-busy={preview.pending}>
       {preview.pending&&<p role="status">Calculating nutrition for your portion...</p>}
       {preview.error&&<p role="alert">Nutrition calculation failed: {preview.error} <button className="button secondary" onClick={()=>{changed();preview.retry();}}>Retry calculation</button></p>}
       {!portionValid&&itemCount>0&&<p>Enter a valid positive portion to calculate nutrition.</p>}
       <dl className="nutrition-totals">{nutrientFields.map(f=><div key={f}><dt>{f.replace("_g","")}</dt><dd>{reviewedTotals?displayNutrient(reviewedTotals[f]):"\u2014"} {f==="calories"?"kcal":"g"}</dd></div>)}</dl>
      </div>
      <p className="small muted">Unknown nutrients remain unknown. Nutrient requirements depend on the selected model; CGM-only trends do not use meal nutrition.</p>
      <AccountDateTimeInput label="Meal time with timezone" value={at} zone={account?.preferences.timezone??"UTC"} onChange={value=>{setAt(value);changed();}}/>
      <p className="small muted">{simulation?"Virtual meal: use this simulation’s clock.":initialAt?"Selected local date is carried into this draft at noon. Review the time before saving.":"Personal meal: current time is filled in automatically."}</p>
      <label>Meal slot<select value={mealType} onChange={e=>{setMealType(e.target.value);changed();}}><option value="">Unspecified</option>{["breakfast","lunch","dinner","snack"].map(s=><option key={s} value={s}>{s}</option>)}</select></label>
      {forecast.enabled&&<label className="filter-check"><input type="checkbox" checked={forecastAfterSave} onChange={e=>setForecastAfterSave(e.target.checked)}/>Review forecast options after saving</label>}
      <label>Status<select aria-label="Status" value={state} onChange={e=>{setState(e.target.value as "planned"|"logged");changed();}}><option value="planned">Planned — exclude from eaten totals</option><option value="logged">Eaten — include in nutrition</option></select></label>
      {state==="logged"&&<AccountDateTimeInput label="Eaten time with timezone" value={consumedTimeInvalid?"":consumedAt||at} zone={account?.preferences.timezone??"UTC"} onChange={value=>{setConsumedTimeInvalid(!value);setConsumedAt(value);changed();}}/>}
      <p className="small muted">Unsaved drafts stay in memory during app navigation. Reloading or closing the browser discards them. Personal and simulation drafts are separate. Signing out clears private drafts.</p>
      <label className="confirmation"><input type="checkbox" disabled={!reviewedTotals||!!busy} checked={confirmed} onChange={e=>setConfirmed(e.target.checked)}/>I reviewed the food matches, portions, calculated totals, yield, time, status and sources.</label>
      <button className="button" disabled={!!busy||conflict||!!mealId&&!meal||!confirmed||!valid||!name.trim()||invalidTimes} onClick={()=>void action("Saving reviewed meal",async()=>{
        if(saveLock.current)return;saveLock.current=true;const ticket=operation.current;
        try {
        if(!requestKey.current)requestKey.current=crypto.randomUUID();
        drafts.write(draftKey,{mode,query,code,recipe,items,catalogItems,customizedItems,foods,ingredients,name,servings,portion,at,consumedAt,state,meal,requestKey:requestKey.current,mealType});
        const result=await api(mealId?`/meals/${mealId}`:"/meals",{method:mealId?"PATCH":"POST",body:JSON.stringify({workspace,source_session_id:meal?.source_session_id??(simulation?source?.id:null),name,recorded_at:at,state,meal_type:mealType||null,consumed_at:state==="logged"?(consumedAt||at):null,confirmed:true,idempotency_key:requestKey.current,items:saveItems(),expected_totals:reviewedTotals,input_snapshot:{entry_method:mode,servings,portion,confirmed:true},...(mealId?{revision:meal?.revision}:{})})});drafts.clear(draftKey);announceMealChange({owner:account?.user_id??session?.user.id??"guest",workspace,action:"saved",id:result.meal_id,name});if(!alive.current||ticket!==operation.current)return;if(forecastAfterSave){try{await forecast.addIds([result.meal_id],true);}catch{setNotice("Meal saved. Open the meal detail to retry forecast review.");}}if(!alive.current||ticket!==operation.current)return;if(onSaved)onSaved(result.meal_id);else if(!forecastAfterSave){router.push(mealLogReturnPath(returnTo,workspace)??`${base}/meals/${result.meal_id}`);router.refresh();}
        } finally {saveLock.current=false;}
      })}>{mealId?"Save new revision":"Save reviewed meal"}</button>{mealId&&<button className="button secondary" disabled={!!busy} onClick={()=>{drafts.clear(draftKey);router.push(mealLogReturnPath(returnTo,workspace)??`${base}/meals/${mealId}`);}}>Cancel editing</button>}
    </section></div></div>;
}
