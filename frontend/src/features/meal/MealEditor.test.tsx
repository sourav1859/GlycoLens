import { act, render, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { MealComposer } from "./MealComposer";
import { api } from "../../lib/application-api";

const mocks=vi.hoisted(()=>({drafts:{read:()=>undefined,write:vi.fn(),clear:vi.fn()},router:{push:vi.fn(),replace:vi.fn(),refresh:vi.fn()}}));
vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
vi.mock("next/navigation",()=>({useRouter:()=>mocks.router}));
vi.mock("../auth/AccountProvider",()=>({useAccount:()=>({account:{user_id:"owner",preferences:{timezone:"UTC"}},session:{user:{id:"owner"}}})}));
vi.mock("../simulation/Workspace",()=>({useWorkspace:()=>({workspace:"personal",simulation:false,base:"",source:null})}));
vi.mock("./MealDrafts",()=>({useMealDrafts:()=>mocks.drafts}));
vi.mock("../forecast/MealForecastSelection",()=>({useForecastSelection:()=>({enabled:false})}));
vi.mock("../catalog/CatalogBrowser",()=>({CatalogBrowser:()=>null}));

test("saved edit controls wait for the original record instead of accepting overwritten input",async()=>{
 let finish!:(value:unknown)=>void;vi.mocked(api).mockImplementationOnce(()=>new Promise(resolve=>{finish=resolve;}));
 render(<MealComposer mealId="one"/>);expect(screen.getByText("Loading saved meal…")).toBeVisible();expect(screen.queryByLabelText("Meal name")).not.toBeInTheDocument();
 await act(async()=>finish([{id:"one",name:"Saved lunch",workspace:"personal",state:"planned",revision:2,source_session_id:null,recorded_at:"2026-12-06T12:00:00Z",consumed_at:null,meal_type:"lunch",calories:100,carbs_g:10,protein_g:5,fat_g:2,fiber_g:1,nutrition_provenance:{food_snapshots:[]}}]));
 expect(await screen.findByLabelText("Meal name")).toHaveValue("Saved lunch");expect(screen.getByLabelText("Status")).toHaveValue("planned");
});
