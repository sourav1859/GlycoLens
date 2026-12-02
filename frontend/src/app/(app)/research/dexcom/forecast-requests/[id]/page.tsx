import { DexcomForecastHistory } from "../../../../../../features/integrations/DexcomForecastHistory";
export default async function Page({params}:{params:Promise<{id:string}>}){const {id}=await params;return <DexcomForecastHistory id={id}/>;}
