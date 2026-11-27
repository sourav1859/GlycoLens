import { MealComposer } from "../../../../features/meal/MealComposer";
import { initialCatalog, type CatalogParams } from "../../../../features/catalog/CatalogSearchPage";
export default async function Page({searchParams}:{searchParams:Promise<CatalogParams>}) {
 const params=await searchParams,initial=initialCatalog(params);
 return <MealComposer copyId={params.copy} initialMode={initial?"catalog":"search"} initialCatalog={initial}/>;
}
