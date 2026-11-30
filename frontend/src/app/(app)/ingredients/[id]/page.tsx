import { PageIntro } from "../../../../components/layout/PageIntro";
import { CatalogBrowser } from "../../../../features/catalog/CatalogBrowser";
export default async function Page({params,searchParams}:{params:Promise<{id:string}>;searchParams:Promise<{release?:string;target?:string}>}) {
 const {id}=await params,{release,target}=await searchParams;
 const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
 const initial=release&&uuid.test(id)&&uuid.test(release)?{release,kind:"ingredient" as const,source:id,target:target==="discovery"?"discovery" as const:"canonical" as const}:undefined;
 return <><PageIntro title="Ingredient details" description="Check the ingredient source, preparation and portion. For an older link, search the current catalog."/><section className="surface"><CatalogBrowser initial={initial}/></section></>;
}
