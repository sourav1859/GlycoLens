import {beforeEach,expect,it,vi} from "vitest";
import {render,screen} from "@testing-library/react";
import {DiscoveryCatalogBrowser} from "./DiscoveryCatalogBrowser";

const mock=vi.hoisted(()=>({api:vi.fn()}));
vi.mock("../../lib/application-api",()=>({api:mock.api}));
vi.mock("next/navigation",()=>({usePathname:()=>"/search"}));
const detail={kind:"product",source_id:"synthetic-source",name:"Synthetic paneer",can_log:false,can_customize_draft:false,can_lookup_barcode:false,reason_codes:["FACT_AUTHORITY_AMBIGUOUS"],discovery_release_id:"synthetic-release",snapshot_id:"synthetic-snapshot",brand:"Synthetic brand",description:null,instructions:null,source_url:null,source_label:"Synthetic fixture",reported_nutrition:{calories:"90",carbs_g:"1",protein_g:"6",fat_g:"7",fiber_g:"0"},reported_basis:"per_serving",servings:null,serving_size_g:"28",details:{serving_grams:"28",package_grams:"226"},canonical:null,nutrition_issues:[{nutrient:"fiber_g",reason:"missing"}]};
beforeEach(()=>{vi.clearAllMocks();mock.api.mockResolvedValue(detail);});
it("shows the known serving and exact missing evidence while leaving meal logging blocked",async()=>{
 const add=vi.fn();render(<DiscoveryCatalogBrowser onAdd={add} initial={{release:"synthetic-release",kind:"product",source:"synthetic-source",target:"discovery"}}/>);
 expect(await screen.findByText(/Source-reported nutrition per 28 g serving/)).toBeVisible();
 expect(screen.getByText("Fiber: no supporting source nutrition entry. The displayed source value is unconfirmed.")).toBeVisible();
 expect(screen.getByText("(unconfirmed)")).toBeVisible();
 expect(screen.getByRole("button",{name:"Meal logging unavailable"})).toBeDisabled();expect(add).not.toHaveBeenCalled();
});
it("shows conflicting gram values without presenting either as a usable serving",async()=>{
 mock.api.mockResolvedValue({...detail,reason_codes:["SERVING_LABEL_CONFLICT"],serving_size_g:"283",details:{serving_label:"269g",serving_grams:"283"},nutrition_issues:[]});
 render(<DiscoveryCatalogBrowser initial={{release:"synthetic-release",kind:"product",source:"synthetic-source",target:"discovery"}}/>);
 expect(await screen.findByText(/per source serving; serving weights disagree/)).toBeVisible();
 expect(screen.getByText("269g")).toBeVisible();expect(screen.getByText("283")).toBeVisible();
 expect(screen.getByRole("button",{name:"Meal logging unavailable"})).toBeDisabled();
});
