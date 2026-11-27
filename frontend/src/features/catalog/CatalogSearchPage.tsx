import { PageIntro } from "../../components/layout/PageIntro";
import { CatalogBrowser } from "./CatalogBrowser";
import type { DiscoveryInitial } from "./DiscoveryCatalogBrowser";
import type { CatalogKind } from "../../lib/catalog";

export type CatalogParams={copy?:string;catalog_release?:string;catalog_kind?:string;catalog_source?:string;catalog_target?:string};
export function initialCatalog(params:CatalogParams):DiscoveryInitial|undefined {
 const {catalog_release:release,catalog_kind:kind,catalog_source:source,catalog_target:target}=params;
 const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
 return release&&source&&uuid.test(release)&&uuid.test(source)&&["recipe","ingredient","product"].includes(kind??"")?{release,kind:kind as CatalogKind,source,target:target==="discovery"?"discovery":"canonical"}:undefined;
}
export async function CatalogSearchPage({searchParams}:{searchParams:Promise<CatalogParams>}) {
 const initial=initialCatalog(await searchParams);
 return <><PageIntro title="Search recipes & products" description="Browse all migrated foods, review source nutrition and check which actions are available."/><section className="surface"><CatalogBrowser initial={initial}/></section></>;
}
