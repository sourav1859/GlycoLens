"use client";
import { useState } from "react";
import { MealComposer } from "./MealComposer";
import { useAccount } from "../auth/AccountProvider";
import { useWorkspace } from "../simulation/Workspace";

export function MealEditor({mealId,returnTo}:{mealId:string;returnTo?:string}){
 const [revision,setRevision]=useState(0),{account,session}=useAccount(),{workspace}=useWorkspace();
 return <MealComposer key={`${account?.user_id??session?.user.id}:${workspace}:${mealId}:${revision}`} mealId={mealId} returnTo={returnTo} onReload={()=>setRevision(v=>v+1)}/>;
}
