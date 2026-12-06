import { fireEvent,render,screen,waitFor } from "@testing-library/react";
import { beforeEach,expect,test,vi } from "vitest";
import { QuickAddMeal } from "./QuickAddMeal";
import { api } from "../../lib/application-api";
import type { ReactNode } from "react";
vi.mock("../../components/ui/AdaptiveDialog",()=>({AdaptiveDialog:({children}:{children:ReactNode})=><div role="dialog">{children}</div>}));
const scope=vi.hoisted(()=>({workspace:"simulation",simulation:true,base:"/demo",source:{id:"owned-source"}}));
vi.mock("../simulation/Workspace",()=>({useWorkspace:()=>scope}));
vi.mock("../../lib/ui-refresh",()=>({useUiRefresh:()=>({status:{}})}));
vi.mock("../catalog/RefreshCatalog",()=>({RefreshCatalog:()=>null}));
vi.mock("./MealComposer",()=>({MealComposer:({draftNamespace}:{draftNamespace:string})=><p>{draftNamespace}</p>}));
vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
beforeEach(()=>{scope.workspace="simulation";scope.simulation=true;scope.base="/demo";vi.mocked(api).mockReset().mockImplementation(async path=>path.includes("favorites")?{favorites:[]}:{meals:[]});});
test("simulation quick add scopes recent meals, links and drafts to the owned session",async()=>{
 render(<QuickAddMeal open onClose={()=>{}}/>);await waitFor(()=>expect(api).toHaveBeenCalledWith("/meals?workspace=simulation&limit=10&include_cancelled=false&source_session_id=owned-source"));expect(screen.getByRole("link",{name:"Favorites collection"})).toHaveAttribute("href","/demo/favorites");fireEvent.click(screen.getByRole("button",{name:"Provider food search"}));expect(screen.getByText(/quick-add:simulation:owned-source:/)).toBeVisible();
});
test("personal quick add does not use the tab's retained virtual source",async()=>{
 scope.workspace="personal";scope.simulation=false;scope.base="";render(<QuickAddMeal open onClose={()=>{}}/>);await waitFor(()=>expect(api).toHaveBeenCalledWith("/meals?workspace=personal&limit=10&include_cancelled=false"));expect(screen.getByRole("link",{name:"Favorites collection"})).toHaveAttribute("href","/favorites");
});
