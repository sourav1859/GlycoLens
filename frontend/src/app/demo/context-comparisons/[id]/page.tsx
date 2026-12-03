import { ComparisonHistory } from "../../../../features/context-comparison/ComparisonHistory";
export default async function Page({params}:{params:Promise<{id:string}>}){const {id}=await params;return <ComparisonHistory id={id}/>;}
