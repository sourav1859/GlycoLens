import type { Day } from "./nutrition";
import type { Nutrient } from "./meal-facts";
export const nutrientNames:Record<Nutrient,string>={calories:"Calories",carbs_g:"Carbohydrate",protein_g:"Protein",fat_g:"Fat",fiber_g:"Fiber"};
export function progress(total:number|null|undefined,target:number|undefined){
 if(total==null||!Number.isFinite(total)||target===undefined||!Number.isFinite(target)||target<=0)return null;
 const percent=total/target*100;return {percent,track:Math.max(0,Math.min(100,percent))};
}
export function macroSplit(protein:number|null,carbs:number|null,fat:number|null){
 if([protein,carbs,fat].some(v=>v===null||!Number.isFinite(v)||v!<0))return null;
 const energy=[protein!*4,carbs!*4,fat!*9],total=energy.reduce((a,b)=>a+b,0);
 return total>0?energy.map(v=>v/total*100):null;
}
export function completeMean(days:Day[],nutrient:Nutrient){
 const values=days.flatMap(d=>d.nutrients[nutrient].total===null?[]:[d.nutrients[nutrient].total!]);
 return {days:values.length,incomplete:days.length-values.length,mean:values.length?values.reduce((a,b)=>a+b,0)/values.length:null};
}
export function addDays(day:string,delta:number){const d=new Date(`${day}T12:00:00Z`);d.setUTCDate(d.getUTCDate()+delta);return d.toISOString().slice(0,10);}
export function moveMonth(day:string,delta:number){const d=new Date(`${day}T12:00:00Z`),original=d.getUTCDate();d.setUTCDate(1);d.setUTCMonth(d.getUTCMonth()+delta);const last=new Date(Date.UTC(d.getUTCFullYear(),d.getUTCMonth()+1,0)).getUTCDate();d.setUTCDate(Math.min(original,last));return d.toISOString().slice(0,10);}
export function localNoon(day:string,timezone:string){
 const expected=Date.parse(`${day}T12:00:00Z`);let candidate=expected;
 const format=new Intl.DateTimeFormat("en-CA",{timeZone:timezone,year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit",hourCycle:"h23"});
 for(let i=0;i<3;i++){const parts=format.formatToParts(new Date(candidate)),get=(k:string)=>parts.find(p=>p.type===k)!.value;const actual=Date.parse(`${get("year")}-${get("month")}-${get("day")}T${get("hour")}:${get("minute")}:${get("second")}Z`);if(actual===expected)return new Date(candidate).toISOString();candidate+=expected-actual;}
 throw new Error("This local date is unavailable in your timezone");
}
export function calendarRange(day:string,view:"daily"|"weekly"|"monthly"){
 const d=new Date(`${day}T12:00:00Z`);
 if(view==="daily")return {start:day,end:addDays(day,1)};
 if(view==="weekly"){const start=addDays(day,-((d.getUTCDay()+6)%7));return {start,end:addDays(start,7)};}
 const first=`${day.slice(0,7)}-01`,start=addDays(first,-((new Date(`${first}T12:00Z`).getUTCDay()+6)%7));
 return {start,end:addDays(start,42)};
}
