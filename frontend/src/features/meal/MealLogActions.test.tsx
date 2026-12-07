import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { MealLogActions } from "./MealLogActions";
import { MealRows } from "./MealHistory";
import { api } from "../../lib/application-api";
import type { Meal } from "../../lib/meal-facts";

vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
vi.mock("../auth/AccountProvider",()=>({useAccount:()=>({account:{user_id:"owner",preferences:{timezone:"UTC"}},session:{user:{id:"owner"}}})}));
vi.mock("../forecast/MealForecastSelection",()=>({useForecastSelection:()=>({enabled:false,meals:[]})}));
vi.mock("./MealCalendar",()=>({MealCalendar:()=>null}));
const meal:Meal={id:"one",name:"Authored lunch",workspace:"personal",state:"logged",revision:1,
 source_session_id:null,recorded_at:"2026-12-06T12:00:00Z",consumed_at:"2026-12-06T12:30:00Z",meal_type:"lunch",
 calories:200,carbs_g:30,protein_g:10,fat_g:5,fiber_g:2,nutrition_provenance:{food_snapshots:[]}};
function mount(value=meal){return render(<MealLogActions owner="owner" workspace="personal"><MealRows meals={[value]} returnTo="/meals?day=2026-12-06&view=weekly"/></MealLogActions>);}
beforeEach(()=>{
 vi.clearAllMocks();
 HTMLDialogElement.prototype.showModal=function(){this.setAttribute("open","");};
 HTMLDialogElement.prototype.close=function(){this.removeAttribute("open");this.dispatchEvent(new Event("close"));};
 vi.mocked(api).mockResolvedValue({meal_id:"one",revision:2});
});

test("row exposes edit with a safe return path outside the meal link",()=>{
 mount();const edit=screen.getByRole("link",{name:"Edit Authored lunch"});
 expect(edit).toHaveAttribute("href","/meals/one/edit?returnTo=%2Fmeals%3Fday%3D2026-12-06%26view%3Dweekly");
 expect(edit.closest("a.meal-row")).toBeNull();
});
test("keeping the meal closes confirmation without a mutation",async()=>{
 mount();fireEvent.click(screen.getByRole("button",{name:"Delete Authored lunch from log"}));
 const keep=await screen.findByRole("button",{name:"Keep meal"});expect(keep).toHaveFocus();fireEvent.click(keep);
 await waitFor(()=>expect(screen.queryByRole("dialog")).not.toBeInTheDocument());expect(api).not.toHaveBeenCalled();
});
test("delete submits the displayed revision and announces retained history",async()=>{
 mount();fireEvent.click(screen.getByRole("button",{name:"Delete Authored lunch from log"}));
 fireEvent.click(await screen.findByRole("button",{name:"Delete from log"}));
 await waitFor(()=>expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
 expect(api).toHaveBeenCalledWith("/meals/one",expect.objectContaining({method:"DELETE"}));
 const payload=JSON.parse(vi.mocked(api).mock.calls[0][1]!.body as string);expect(payload.revision).toBe(1);expect(payload.idempotency_key).toBeTruthy();
 expect(screen.getByRole("status")).toHaveTextContent(/removed.*forecast/i);
});
test("an unavailable response keeps the entry and retries the same request key",async()=>{
 vi.mocked(api).mockRejectedValueOnce(new Error("Unavailable"));mount();
 fireEvent.click(screen.getByRole("button",{name:"Delete Authored lunch from log"}));fireEvent.click(await screen.findByRole("button",{name:"Delete from log"}));
 await screen.findByRole("alert");expect(screen.getByRole("dialog")).toBeVisible();
 fireEvent.click(screen.getByRole("button",{name:"Delete from log"}));
 await waitFor(()=>expect(api).toHaveBeenCalledTimes(2));expect(vi.mocked(api).mock.calls[0][1]!.body).toBe(vi.mocked(api).mock.calls[1][1]!.body);
});
test("stale deletion needs reloaded facts and a new confirmation",async()=>{
 vi.mocked(api).mockRejectedValueOnce(Object.assign(new Error("Changed"),{status:409}));mount();
 fireEvent.click(screen.getByRole("button",{name:"Delete Authored lunch from log"}));fireEvent.click(await screen.findByRole("button",{name:"Delete from log"}));
 await screen.findByRole("alert");expect(screen.getByRole("button",{name:"Delete from log"})).toBeDisabled();
 vi.mocked(api).mockResolvedValueOnce([{...meal,revision:2,name:"Updated lunch"}]);fireEvent.click(screen.getByRole("button",{name:"Reload saved meal"}));
 await screen.findByText(/Updated lunch/);fireEvent.click(screen.getByRole("button",{name:"Delete from log"}));
 await waitFor(()=>expect(api).toHaveBeenCalledTimes(3));expect(JSON.parse(vi.mocked(api).mock.calls[2][1]!.body as string).revision).toBe(2);
});
test.each(["cancelled","legacy_unclassified"])("%s records have no edit or delete action",kind=>{
 mount({...meal,...(kind==="cancelled"?{state:"cancelled" as const,consumed_at:null}:{workspace:"legacy_unclassified" as const})});
 expect(screen.queryByRole("link",{name:"Edit Authored lunch"})).not.toBeInTheDocument();
 expect(screen.queryByRole("button",{name:"Delete Authored lunch from log"})).not.toBeInTheDocument();
});

test("pending deletion locks double clicks and invalidates only its owner after leaving",async()=>{
 let finish!:(value:unknown)=>void;vi.mocked(api).mockImplementationOnce(()=>new Promise(resolve=>{finish=resolve;}));
 const changed=vi.fn();window.addEventListener("glycolens:meals-changed",changed);const view=mount();
 fireEvent.click(screen.getByRole("button",{name:"Delete Authored lunch from log"}));const confirm=await screen.findByRole("button",{name:"Delete from log"});fireEvent.click(confirm);fireEvent.click(confirm);
 expect(api).toHaveBeenCalledTimes(1);expect(screen.getByRole("button",{name:"Keep meal"})).toBeDisabled();expect(screen.getByRole("button",{name:"Close dialog"})).toBeDisabled();
 view.unmount();await act(async()=>finish({meal_id:"one",revision:2}));expect(changed).toHaveBeenCalledTimes(1);expect((changed.mock.calls[0][0] as CustomEvent).detail).toMatchObject({owner:"owner",workspace:"personal",action:"deleted"});window.removeEventListener("glycolens:meals-changed",changed);
});

test("another owner or workspace cannot refresh this log's status",()=>{
 mount();act(()=>{for(const [owner,workspace] of [["other","personal"],["owner","simulation"]])window.dispatchEvent(new CustomEvent("glycolens:meals-changed",{detail:{owner,workspace,action:"deleted",id:"one",origin:"other-tab"}}));});
 expect(screen.getByRole("status")).toHaveTextContent("");
});
