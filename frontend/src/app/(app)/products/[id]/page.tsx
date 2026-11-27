import { PageIntro } from "../../../../components/layout/PageIntro";
import { CatalogBrowser } from "../../../../features/catalog/CatalogBrowser";
export default async function Page({params,searchParams}:{params:Promise<{id:string}>;searchParams:Promise<{release?:string}>}) {
 const {id}=await params,{release}=await searchParams;
 const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
 const initial=release&&uuid.test(id)&&uuid.test(release)?{release,kind:"product" as const,source:id}:undefined;
 return <><PageIntro title="Product details" description="Check the product label, preparation and portion. For an older link, search the current catalog."/><section className="surface"><CatalogBrowser initial={initial}/></section></>;
}
