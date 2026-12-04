import { act,fireEvent,render,screen,waitFor,within } from "@testing-library/react";
import { beforeEach,expect,test,vi } from "vitest";
import { useState } from "react";
import { AdaptiveDialog } from "../../components/ui/AdaptiveDialog";
import { api } from "../../lib/application-api";
import { ComparisonReview } from "./ComparisonReview";
import { ComparisonChart } from "./ComparisonChart";
import { ComparisonRun } from "./ComparisonRun";
import { ComparisonHistory } from "./ComparisonHistory";
import { authoredComparison,authoredPreview,succeededComparison } from "./authored-fixture";
import { COMPARISON_BASE,type Selection } from "./contracts";
vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
const identity=vi.hoisted(()=>({owner:"authored-owner"}));
vi.mock("../auth/AccountProvider",()=>({useAccount:()=>({session:{user:{id:identity.owner}},account:{user_id:identity.owner,preferences:{timezone:"America/New_York"}}})}));
vi.mock("../simulation/Workspace",()=>({useWorkspace:()=>({workspace:"simulation"})}));
const mocked=vi.mocked(api),selection:Selection={meals:[{meal_id:"meal-0",expected_revision:1}],input_workspace:"simulation",source_policy:"original_simulation",execution_source_id:"authored-source",mode:"combined_meal",confirmed_combined:true};
const caps={enabled:true,models:[{key:"chronos",label:"Chronos",available:true},{key:"lightgbm_profiles",label:"Trained LightGBM",available:false,reason:"NO_ADMITTED_CONTEXT_PROFILE_ARTIFACTS"}],limitations:[]};
beforeEach(()=>{identity.owner="authored-owner";mocked.mockReset().mockImplementation(async(path)=>{if(path.endsWith("/capabilities"))return caps;if(path.endsWith("/previews"))return authoredPreview();if(path===COMPARISON_BASE)return {request_id:"authored-request"};return authoredComparison();});});
test("shows genuine overlapping curves, independent toggles and local-time table",()=>{
 render(<ComparisonChart variants={succeededComparison().variants} zone="America/New_York"/>);
 expect(screen.getByText(/Some curves overlap/)).toBeVisible();
 expect(screen.getByText(/Forecast start:.*7:00:00.*America\/New_York/i)).toBeVisible();
 const curves=within(screen.getByRole("group",{name:"Visible forecast curves"}));
 expect(curves.getAllByRole("checkbox")).toHaveLength(4);
 fireEvent.click(curves.getAllByRole("checkbox")[0]);
 expect(document.querySelectorAll("polyline[data-context]")).toHaveLength(3);
 fireEvent.change(screen.getByLabelText("Uncertainty bands"),{target:{value:"single"}});
 fireEvent.change(screen.getByLabelText("Band for curve"),{target:{value:"variant-1"}});
 expect(screen.getByText(/coverage is not validated/)).toBeVisible();
 fireEvent.click(screen.getByRole("button",{name:"Values"}));
 expect(screen.getByRole("table",{name:/All saved median values/})).toBeVisible();
});
test("rejects visually overlaying different forecast origins",()=>{const value=succeededComparison();value.variants[1].response!.origin="2026-01-03T12:00:00Z";render(<ComparisonChart variants={value.variants} zone="UTC"/>);expect(screen.getByRole("alert")).toHaveTextContent("different origins");expect(screen.queryByRole("img")).not.toBeInTheDocument();});
test("reviewing inputs never starts inference and requires a separate acknowledgement to save",async()=>{
 render(<ComparisonReview selection={selection} zone="America/New_York"/>);fireEvent.click(screen.getByRole("button",{name:"Compare C0–C3 inputs"}));
 fireEvent.click(await screen.findByRole("button",{name:"Review comparison inputs"}));
 const save=await screen.findByRole("button",{name:"Save comparison request"});expect(save).toBeDisabled();
 expect(screen.getByLabelText(/Trained LightGBM/)).toBeDisabled();
 expect(mocked.mock.calls.every(([path])=>path.endsWith("/previews")||path.endsWith("/capabilities"))).toBe(true);
 fireEvent.click(screen.getByLabelText(/I reviewed these saved portions/));fireEvent.click(save);
 expect(await screen.findByRole("link",{name:"Open saved comparison"})).toHaveAttribute("href","/demo/context-comparisons/authored-request");
 expect(mocked.mock.calls.every(([path])=>!path.endsWith("/execute-next"))).toBe(true);
});

test("saving an expanded comparison hands off its existing request to navigation without computing",async()=>{
 const onSaved=vi.fn();render(<ComparisonReview selection={selection} zone="UTC" alwaysOpen onSaved={onSaved}/>);
 fireEvent.click(await screen.findByRole("button",{name:"Review comparison inputs"}));
 fireEvent.click(await screen.findByLabelText(/I reviewed these saved portions/));
 fireEvent.click(screen.getByRole("button",{name:"Save and open comparison"}));
 await waitFor(()=>expect(onSaved).toHaveBeenCalledWith("authored-request"));
 expect(mocked.mock.calls.filter(([path])=>path===COMPARISON_BASE)).toHaveLength(1);
 expect(mocked.mock.calls.some(([path])=>path.endsWith("/execute-next"))).toBe(false);
});
test("saved-history navigation explicitly closes a simulation review without relying on workspace changes",async()=>{
 Object.defineProperty(HTMLDialogElement.prototype,"showModal",{configurable:true,value:function(){this.open=true;}});
 Object.defineProperty(HTMLDialogElement.prototype,"close",{configurable:true,value:function(){this.open=false;this.dispatchEvent(new Event("close"));}});
 function Harness(){const [open,setOpen]=useState(true);return <AdaptiveDialog open={open} title="Simulation input review" onClose={()=>setOpen(false)}><ComparisonReview selection={selection} zone="UTC" onNavigate={()=>setOpen(false)}/></AdaptiveDialog>;}
 render(<Harness/>);fireEvent.click(screen.getByText("Compare C0–C3 inputs"));await screen.findByText("Review comparison inputs");fireEvent.click(screen.getByRole("link",{name:"Saved input comparisons"}));await waitFor(()=>expect(screen.getByRole("dialog",{hidden:true})).not.toHaveAttribute("open"));
});
test("changing an input level invalidates its reviewed acknowledgement",async()=>{
 render(<ComparisonReview selection={selection} zone="UTC"/>);fireEvent.click(screen.getByText("Compare C0–C3 inputs"));fireEvent.click(await screen.findByText("Review comparison inputs"));await screen.findByText("Save comparison request");fireEvent.click(screen.getByLabelText(/I reviewed these saved portions/));fireEvent.click(screen.getByLabelText(/C3 · Add protein/));expect(screen.queryByText("Save comparison request")).not.toBeInTheDocument();
});
test("creation timeout retries the same idempotency key",async()=>{
 let creations=0;const original=mocked.getMockImplementation()!;mocked.mockImplementation(async(path,options)=>{if(path===COMPARISON_BASE&&++creations===1)throw new Error("Network timeout");return original(path,options);});
 render(<ComparisonReview selection={selection} zone="UTC"/>);fireEvent.click(screen.getByText("Compare C0–C3 inputs"));fireEvent.click(await screen.findByText("Review comparison inputs"));await screen.findByText("Save comparison request");fireEvent.click(screen.getByLabelText(/I reviewed these saved portions/));fireEvent.click(screen.getByText("Save comparison request"));await screen.findByRole("alert");fireEvent.click(screen.getByText("Save comparison request"));await screen.findByText("Open saved comparison");
 const creates=mocked.mock.calls.filter(([path])=>path===COMPARISON_BASE).map(([,options])=>JSON.parse(options!.body as string));expect(creates).toHaveLength(2);expect(creates[0].idempotency_key).toBe(creates[1].idempotency_key);
});
test("executes sequentially and stops after all variants succeed",async()=>{let active=0,peak=0,calls=0;mocked.mockImplementation(async()=>{active++;peak=Math.max(peak,active);const value=authoredComparison();for(let i=0;i<=calls;i++)value.variants[i]=succeededComparison().variants[i];calls++;if(calls===4)value.state="SUCCEEDED";await Promise.resolve();active--;return value;});const change=vi.fn();render(<ComparisonRun request={authoredComparison()} onChange={change}/>);fireEvent.click(screen.getByText("Run or resume comparison"));await waitFor(()=>expect(change).toHaveBeenCalledTimes(4));expect(peak).toBe(1);expect(mocked).toHaveBeenCalledTimes(4);});
test("closing stops scheduling while an in-flight request can finish",async()=>{let resolve!:(value:unknown)=>void;mocked.mockImplementation(()=>new Promise(r=>{resolve=r;}));const change=vi.fn(),view=render(<ComparisonRun request={authoredComparison()} onChange={change}/>);fireEvent.click(screen.getByText("Run or resume comparison"));await waitFor(()=>expect(mocked).toHaveBeenCalledTimes(1));view.unmount();await act(async()=>resolve(authoredComparison()));expect(mocked).toHaveBeenCalledTimes(1);expect(change).not.toHaveBeenCalled();});
test("execution timeout reconciles the same saved request without creating another batch",async()=>{mocked.mockImplementation(async(path)=>{if(path.endsWith("/execute-next"))throw new Error("Client timeout");return succeededComparison();});const change=vi.fn();render(<ComparisonRun request={authoredComparison()} onChange={change}/>);fireEvent.click(screen.getByText("Run or resume comparison"));await waitFor(()=>expect(change).toHaveBeenCalledWith(expect.objectContaining({state:"SUCCEEDED"})));expect(mocked.mock.calls.map(([path])=>path)).toEqual([`${COMPARISON_BASE}/authored-request/execute-next`,`${COMPARISON_BASE}/authored-request`]);});
test("history uses a visible result button and never starts computation",async()=>{mocked.mockResolvedValue({requests:[{id:"authored-request",created_at:"2026-01-02T12:00:00Z",state:"SUCCEEDED"}],has_more:false});render(<ComparisonHistory/>);expect(await screen.findByRole("link",{name:"View comparison result"})).toHaveAttribute("href","/demo/context-comparisons/authored-request");expect(mocked.mock.calls.every(([,options])=>!options?.method)).toBe(true);});
test("closing unfinished work is explicit and scoped to the saved request",async()=>{const change=vi.fn();mocked.mockResolvedValue({...authoredComparison(),state:"INVALIDATED",variants:authoredComparison().variants.map(v=>({...v,state:"INVALIDATED"}))});render(<ComparisonRun request={authoredComparison()} onChange={change}/>);fireEvent.click(screen.getByText("Close this unfinished comparison"));expect(screen.getByRole("button",{name:"Close unfinished comparison"})).toBeDisabled();fireEvent.click(screen.getByLabelText(/I want to stop future runs/));fireEvent.click(screen.getByRole("button",{name:"Close unfinished comparison"}));await waitFor(()=>expect(change).toHaveBeenCalledWith(expect.objectContaining({state:"INVALIDATED"})));expect(mocked).toHaveBeenCalledWith(`${COMPARISON_BASE}/authored-request/invalidate`,{method:"POST",body:JSON.stringify({confirmed:true})});});
test("late history for a previous owner cannot populate the next account",async()=>{let resolve!:(value:unknown)=>void;mocked.mockImplementation(async()=>identity.owner==="authored-owner"?new Promise(r=>{resolve=r;}):{requests:[],has_more:false});const view=render(<ComparisonHistory/>);await waitFor(()=>expect(mocked).toHaveBeenCalledTimes(1));identity.owner="next-owner";view.rerender(<ComparisonHistory/>);await screen.findByText("No saved input comparisons yet.");await act(async()=>resolve({requests:[{id:"private",created_at:"2026-01-02T12:00:00Z",state:"FAILED"}],has_more:false}));expect(screen.queryByText(/FAILED/)).not.toBeInTheDocument();});

test("C0 eligibility does not hide missing C3 nutrition or offer an unadmitted trained model",async()=>{
 const preview=authoredPreview();preview.review.variants[3].reason="INCOMPLETE_NUTRITION_FIBER_G";
 mocked.mockImplementation(async path=>path.endsWith("/capabilities")?caps:preview);
 render(<ComparisonReview selection={selection} zone="UTC" alwaysOpen/>);
 fireEvent.click(await screen.findByRole("button",{name:"Review comparison inputs"}));
 expect(await screen.findByText(/unknown fiber.*Review their nutrition/)).toBeVisible();
 expect(screen.getAllByText(/Inputs eligible/)).toHaveLength(3);
 expect(screen.getByLabelText(/Trained LightGBM/)).toBeDisabled();
 expect(screen.getByText(/qualified data, independent evaluation and verified artifacts/)).toBeVisible();
 fireEvent.click(screen.getByLabelText(/I reviewed these saved portions/));
 expect(screen.getByRole("button",{name:"Save comparison request"})).toBeEnabled();
 const body=JSON.parse(mocked.mock.calls.find(([path])=>path.endsWith("/previews"))![1]!.body as string);
 expect(body.contexts).toEqual(["C0","C1","C2","C3"]);
 expect(mocked.mock.calls.some(([path])=>path.endsWith("/execute-next"))).toBe(false);
});

test("an entirely blocked preview cannot be saved after acknowledgement",async()=>{
 const preview=authoredPreview();for(const variant of preview.review.variants)variant.reason="PREPARE_REVIEWED_48_HOUR_SOURCE";
 mocked.mockImplementation(async path=>path.endsWith("/capabilities")?caps:preview);
 render(<ComparisonReview selection={selection} zone="UTC" alwaysOpen/>);
 fireEvent.click(await screen.findByRole("button",{name:"Review comparison inputs"}));
 fireEvent.click(await screen.findByLabelText(/I reviewed these saved portions/));
 expect(screen.getByRole("button",{name:"Save comparison request"})).toBeDisabled();
});
