/** Only return to a meal list in the same workspace, with bounded list filters. */
export function mealLogReturnPath(value:string|undefined,workspace:string):string|null {
 if(!value||!value.startsWith("/")||value.startsWith("//")||value.includes("\\"))return null;
 const base=workspace==="personal"?"/meals":workspace==="simulation"?"/demo/meals":null;
 if(!base)return null;
 try{
  const url=new URL(value,"https://meal-log.invalid");
  if(url.origin!=="https://meal-log.invalid"||url.pathname!==base||url.hash)return null;
  const p=new URLSearchParams(),day=url.searchParams.get("day"),view=url.searchParams.get("view"),slot=url.searchParams.get("slot"),offset=url.searchParams.get("offset"),cancelled=url.searchParams.get("include_cancelled");
  if(day&&/^\d{4}-\d{2}-\d{2}$/.test(day)&&day>="1970-01-01"&&day<="2100-12-31"&&new Date(day+"T12:00:00Z").toISOString().slice(0,10)===day)p.set("day",day);
  if(view&&["daily","weekly","monthly"].includes(view))p.set("view",view);
  if(slot&&["breakfast","lunch","dinner","snack"].includes(slot))p.set("slot",slot);
  if(offset&&/^\d+$/.test(offset)&&Number(offset)<=10000&&Number(offset)%20===0)p.set("offset",String(Number(offset)));
  if(cancelled==="true"||cancelled==="false")p.set("include_cancelled",cancelled);
  return base+(p.size?`?${p}`:"");
 }catch{return null;}
}
