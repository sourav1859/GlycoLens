import { api } from "./application-api";
// Coalesce concurrent reads only. Do not retain results across settled calls/accounts.
const inFlight=new Map<string,ReturnType<typeof api>>();
export function catalogRequest(owner:string,path:string){
 const key=`${owner}:${path}`,prior=inFlight.get(key);if(prior)return prior;
 const request=api(path).finally(()=>{if(inFlight.get(key)===request)inFlight.delete(key);});
 inFlight.set(key,request);return request;
}
