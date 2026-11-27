import { PageIntro } from "../../../components/layout/PageIntro";
import { CatalogFavorites } from "../../../features/catalog/CatalogFavorites";
export default function Page() { return <><PageIntro title="Your favorites" description="Saved recipes, products and ingredients."/><CatalogFavorites/></>; }
