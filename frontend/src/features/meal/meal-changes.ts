export type MealChange={owner:string;workspace:string;action:"saved"|"deleted";id:string;name?:string;origin:string};
export const mealChangeEvent="glycolens:meals-changed";
let origin="";
export function mealChangeOrigin(){return origin||=(crypto.randomUUID());}
export function isMealChange(value:unknown):value is MealChange {
 const c=value as MealChange;return !!c&&typeof c.owner==="string"&&["personal","simulation"].includes(c.workspace)&&["saved","deleted"].includes(c.action)&&typeof c.id==="string"&&typeof c.origin==="string";
}
export function announceMealChange(change:Omit<MealChange,"origin">){
 const message={...change,origin:mealChangeOrigin()};
 window.dispatchEvent(new CustomEvent(mealChangeEvent,{detail:message}));
 // Only identity/invalidation metadata crosses tabs, never food or nutrition facts.
 try{if(typeof BroadcastChannel==="function"){const channel=new BroadcastChannel(`glycolens-meal-log:${change.owner}`);channel.postMessage({...message,name:undefined});channel.close();}}catch{/* The current tab already refreshed; private browsing may disable channels. */}
}
