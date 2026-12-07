import { MealEditor } from "../../../../../features/meal/MealEditor";
export default async function Page({params,searchParams}:{params:Promise<{id:string}>;searchParams:Promise<{returnTo?:string|string[]}>}){const {id}=await params,{returnTo}=await searchParams;return <MealEditor mealId={id} returnTo={typeof returnTo==="string"?returnTo:undefined}/>;}
