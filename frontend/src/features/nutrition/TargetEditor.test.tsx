import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { TargetEditor } from "./TargetEditor";
import { api } from "../../lib/application-api";
import { targetChangeEvent } from "./target-changes";

vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
vi.mock("../auth/AccountProvider",()=>({useAccount:()=>({account:{user_id:"owner",preferences:{timezone:"America/New_York"}},session:{user:{id:"owner"}}})}));
vi.mock("../simulation/Workspace",()=>({useWorkspace:()=>({workspace:"personal"})}));
vi.mock("../../lib/personal-clock",()=>({usePersonalClock:()=>({day:"2026-12-06"})}));
const old={nutrient:"calories",target:2200,unit:"kcal",effective_date:"2026-12-01"};
beforeEach(()=>{vi.clearAllMocks();vi.mocked(api).mockResolvedValue({values:[],active:[]});});

test("reference fills the input only; saving explicitly persists a chosen calorie goal",async()=>{
 render(<TargetEditor caloriesOnly/>);
 const input=await screen.findByRole("spinbutton",{name:"Daily calorie target (kcal/day)"});
 await waitFor(()=>expect(input).toBeEnabled());expect(input).toHaveValue(null);
 fireEvent.click(screen.getByRole("button",{name:"Use 2,000 kcal reference"}));
 expect(input).toHaveValue(2000);expect(vi.mocked(api).mock.calls.every(call=>!call[1]?.method)).toBe(true);
 vi.mocked(api).mockResolvedValueOnce({values:[{nutrient:"calories",target:2000,unit:"kcal"}]});
 fireEvent.click(screen.getByRole("button",{name:"Save target"}));
 await screen.findByText("Your targets have been saved.");
 const call=vi.mocked(api).mock.calls.find(call=>call[1]?.method==="POST")!;
 expect(JSON.parse(call[1]!.body as string)).toMatchObject({effective_date:"2026-12-06",expected:[],values:[{nutrient:"calories",target:2000,unit:"kcal"}]});
});

test("shows an inherited goal while posting only calories and the exact-date baseline",async()=>{
 vi.mocked(api).mockResolvedValueOnce({values:[],active:[old,{nutrient:"protein_g",target:90,unit:"g",effective_date:"2026-12-01"}]});
 render(<TargetEditor caloriesOnly/>);
 const input=await screen.findByRole("spinbutton",{name:"Daily calorie target (kcal/day)"});
 await waitFor(()=>expect(input).toHaveValue(2200));
 expect(screen.getByText(/2,200 kcal\/day.*2026-12-01/)).toBeInTheDocument();
 fireEvent.change(input,{target:{value:"2300"}});
 vi.mocked(api).mockResolvedValueOnce({values:[{nutrient:"calories",target:2300,unit:"kcal"}]});
 fireEvent.click(screen.getByRole("button",{name:"Save target"}));
 await screen.findByText("Your targets have been saved.");
 const body=JSON.parse(vi.mocked(api).mock.calls[1][1]!.body as string);
 expect(body.expected).toEqual([]);expect(body.values).toEqual([{nutrient:"calories",target:2300,unit:"kcal"}]);
});

test("failed saves retain the same receipt and conflicts require reload",async()=>{
 render(<TargetEditor caloriesOnly/>);
 const input=await screen.findByRole("spinbutton",{name:"Daily calorie target (kcal/day)"});await waitFor(()=>expect(input).toBeEnabled());
 fireEvent.change(input,{target:{value:"2200"}});
 vi.mocked(api).mockRejectedValueOnce(new Error("Unavailable"));
 fireEvent.click(screen.getByRole("button",{name:"Save target"}));await screen.findByRole("alert");
 vi.mocked(api).mockRejectedValueOnce(Object.assign(new Error("Targets changed"),{status:409}));
 fireEvent.click(screen.getByRole("button",{name:"Save target"}));
 await waitFor(()=>expect(screen.getByRole("button",{name:"Save target"})).toBeDisabled());
 expect(vi.mocked(api).mock.calls[1][1]!.body).toBe(vi.mocked(api).mock.calls[2][1]!.body);
 vi.mocked(api).mockResolvedValueOnce({values:[],active:[old]});
 fireEvent.click(screen.getByRole("button",{name:"Reload targets"}));await waitFor(()=>expect(screen.getByRole("spinbutton",{name:"Daily calorie target (kcal/day)"})).toHaveValue(2200));
});

test("pending save locks date and controls; leaving prevents obsolete callbacks",async()=>{
 const onSaved=vi.fn(),changed=vi.fn();window.addEventListener(targetChangeEvent,changed);
 const view=render(<TargetEditor caloriesOnly onSaved={onSaved}/>);
 const input=await screen.findByRole("spinbutton",{name:"Daily calorie target (kcal/day)"});fireEvent.change(input,{target:{value:"2200"}});
 let finish!:(value:unknown)=>void;vi.mocked(api).mockImplementationOnce(()=>new Promise(resolve=>{finish=resolve;}));
 fireEvent.click(screen.getByRole("button",{name:"Save target"}));
 expect(screen.getByLabelText(/^Effective local date/)).toBeDisabled();expect(input).toBeDisabled();expect(screen.getByRole("button",{name:"Saving…"})).toBeDisabled();
 view.unmount();await act(async()=>finish({values:[{nutrient:"calories",target:2200,unit:"kcal"}]}));
 expect(onSaved).not.toHaveBeenCalled();expect(changed).toHaveBeenCalledTimes(1);
 expect((changed.mock.calls[0][0] as CustomEvent).detail.owner).toBe("owner");window.removeEventListener(targetChangeEvent,changed);
});

test("nutrition editor sends only changed nutrients and retains all exact-date expectations",async()=>{
 const protein={nutrient:"protein_g",target:90,unit:"g"};
 vi.mocked(api).mockResolvedValueOnce({values:[protein],active:[old,{...protein,effective_date:"2026-12-06"}]});
 render(<TargetEditor/>);
 const input=await screen.findByRole("spinbutton",{name:"Calories (kcal)"});fireEvent.change(input,{target:{value:"2400"}});
 vi.mocked(api).mockResolvedValueOnce({values:[{nutrient:"calories",target:2400,unit:"kcal"},protein]});
 fireEvent.click(screen.getByRole("button",{name:"Save optional targets"}));await screen.findByText("Your targets have been saved.");
 const body=JSON.parse(vi.mocked(api).mock.calls[1][1]!.body as string);expect(body.expected).toEqual([protein]);expect(body.values).toEqual([{nutrient:"calories",target:2400,unit:"kcal"}]);
});

test("historical targets are read-only and invalid saved data offers recovery",async()=>{
 render(<TargetEditor caloriesOnly/>);await screen.findByRole("spinbutton",{name:"Daily calorie target (kcal/day)"});
 vi.mocked(api).mockResolvedValueOnce({values:[],active:[old]});fireEvent.change(screen.getByLabelText(/^Effective local date/),{target:{value:"2026-12-01"}});
 await waitFor(()=>expect(screen.getByRole("spinbutton",{name:"Daily calorie target (kcal/day)"})).toBeDisabled());
 expect(screen.getByRole("button",{name:"Use 2,000 kcal reference"})).toBeDisabled();
 vi.mocked(api).mockResolvedValueOnce({values:[{nutrient:"calories",target:0,unit:"kcal"}]});fireEvent.change(screen.getByLabelText(/^Effective local date/),{target:{value:"2026-12-06"}});
 await screen.findByText("Targets unavailable");expect(vi.mocked(api).mock.calls.every(call=>!call[1]?.method)).toBe(true);
});

test("Profile calculates missing macros live, while custom grams remain fixed and only edits are saved",async()=>{
 vi.mocked(api).mockResolvedValueOnce({values:[],active:[old,{nutrient:"protein_g",target:125,unit:"g",effective_date:"2026-12-01"}]});
 render(<TargetEditor profile/>);
 const carbs=await screen.findByRole("spinbutton",{name:"Carbohydrate (g)"});expect(carbs).toHaveValue(275);
 expect(screen.getByRole("spinbutton",{name:"Protein (g)"})).toHaveValue(125);
 expect(screen.getByRole("spinbutton",{name:"Fat (g)"})).toHaveValue(73.3);
 fireEvent.change(screen.getByRole("spinbutton",{name:"Daily calorie target (kcal/day)"}),{target:{value:"2400"}});
 expect(carbs).toHaveValue(300);expect(screen.getByRole("spinbutton",{name:"Protein (g)"})).toHaveValue(125);
 fireEvent.change(carbs,{target:{value:"280"}});
 vi.mocked(api).mockResolvedValueOnce({values:[{nutrient:"calories",target:2400,unit:"kcal"},{nutrient:"carbs_g",target:280,unit:"g"}]});
 fireEvent.click(screen.getByRole("button",{name:"Save target"}));await screen.findByText("Your targets have been saved.");
 const body=JSON.parse(vi.mocked(api).mock.calls[1][1]!.body as string);
 expect(body.values).toEqual([{nutrient:"calories",target:2400,unit:"kcal"},{nutrient:"carbs_g",target:280,unit:"g"}]);
});
