import { act, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { DexcomForecastHistory } from "./DexcomForecastHistory";
import { api } from "../../lib/application-api";

const identity=vi.hoisted(()=>({owner:"authored-a",zone:"UTC"}));
vi.mock("../auth/AccountProvider",()=>({useAccount:()=>({session:{user:{id:identity.owner}},account:{preferences:{timezone:identity.zone}}})}));
vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
const mocked=vi.mocked(api);
const request=(state:string)=>({id:"authored-request",state,error_code:null,lease_until:null,review:{groups:[]},result:null});
beforeEach(()=>{identity.owner="authored-a";identity.zone="UTC";mocked.mockReset();});

test("saved history follows account timezone without changing stored timestamps",async()=>{
 identity.zone="Asia/Kolkata";
 const rows={requests:[{id:"authored-saved",state:"SUCCEEDED",created_at:"2026-10-12T20:00:00Z"}],has_more:false};
 mocked.mockResolvedValue(rows);
 render(<DexcomForecastHistory/>);
 const result=await screen.findByRole("link",{name:/^View result/});
 expect(result).toHaveTextContent("View result");
 expect(result).toHaveAttribute("href","/research/dexcom/forecast-requests/authored-saved");
 expect(result.closest("li")).toHaveTextContent("(Asia/Kolkata)");
 expect(result.closest("li")).toHaveTextContent("Status: SUCCEEDED");
 expect(rows.requests[0].created_at).toBe("2026-10-12T20:00:00Z");
 expect(mocked.mock.calls.every(([,options])=>!options?.method)).toBe(true);
});

test.each(["READY","RUNNING","FAILED_RETRYABLE","FAILED_FINAL","INVALIDATED"])("history reads %s without executing or reconnecting",async state=>{
 mocked.mockResolvedValue(request(state));
 render(<DexcomForecastHistory id="authored-request"/>);
 expect(await screen.findByText(new RegExp(`Request state: ${state}`))).toBeVisible();
 expect(screen.getByText(/remain readable after sandbox disconnection/)).toBeVisible();
 expect(screen.getByRole("link",{name:"All sandbox trends"})).toHaveAttribute("href","/research/dexcom/forecast-requests");
 expect(mocked.mock.calls.every(([path,options])=>path.includes("/sandbox/forecast-requests/")&&!options?.method)).toBe(true);
});

test("owner change discards a late private status response",async()=>{
 let resolveOld!:(value:ReturnType<typeof request>)=>void;
 const pending=new Promise<ReturnType<typeof request>>(resolve=>{resolveOld=resolve;});
 mocked.mockImplementation(async()=>identity.owner==="authored-a"?pending:request("READY"));
 const view=render(<DexcomForecastHistory id="authored-request"/>);
 await waitFor(()=>expect(mocked).toHaveBeenCalledTimes(1));
 identity.owner="authored-b";
 view.rerender(<DexcomForecastHistory id="authored-request"/>);
 await screen.findByText(/Request state: READY/);
 await act(async()=>resolveOld(request("FAILED_FINAL")));
 expect(screen.queryByText(/Request state: FAILED_FINAL/)).not.toBeInTheDocument();
 expect(screen.getByText(/Request state: READY/)).toBeVisible();
});

test("ownership-safe unavailable history shows an error without a model fallback",async()=>{
 mocked.mockRejectedValue(new Error("FORECAST_NOT_FOUND"));
 render(<DexcomForecastHistory id="foreign-authored-request"/>);
 expect(await screen.findByRole("alert")).toHaveTextContent("FORECAST_NOT_FOUND");
 expect(mocked.mock.calls.every(([,options])=>!options?.method)).toBe(true);
});
