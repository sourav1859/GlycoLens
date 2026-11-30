"use client";
import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { api } from "./application-api";
import { useAccount } from "../features/auth/AccountProvider";
export type CatalogStatus={enabled?:boolean;ui_refresh_enabled?:boolean;release_id?:string;counts?:Record<string,number>;cuisines?:{id:string;name:string}[];categories?:{id:string;name:string}[]};
const Context=createContext<{status:CatalogStatus|null;error:string}>({status:null,error:""});
export function UiRefreshProvider({children}:{children:ReactNode}){
 const {account}=useAccount();const [result,setResult]=useState<{owner:string;status:CatalogStatus|null;error:string}>();
 const owner=account?.user_id??"";
 useEffect(()=>{if(!owner)return;let active=true;void api("/catalog/status").then(status=>{if(active)setResult({owner,status,error:""});}).catch(e=>{if(active)setResult({owner,status:null,error:e.message});});return()=>{active=false;};},[owner]);
 return <Context.Provider value={result?.owner===owner?result:{status:null,error:""}}>{children}</Context.Provider>;
}
export function useUiRefresh(){return useContext(Context);}
