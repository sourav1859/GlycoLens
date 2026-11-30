import {act,renderHook} from "@testing-library/react";
import {afterEach,beforeEach,describe,expect,it,vi} from "vitest";
import {useMealPreview} from "./useMealPreview";
import {api} from "../../lib/application-api";
vi.mock("../../lib/application-api",()=>({api:vi.fn()}));
const facts=(calories:number|null)=>({totals:{calories,carbs_g:0,protein_g:1,fat_g:2,fiber_g:null}});
const flush=()=>act(async()=>{await vi.advanceTimersByTimeAsync(251);});
describe("automatic authoritative meal preview",()=>{
 beforeEach(()=>{vi.useFakeTimers();vi.mocked(api).mockReset();});
 afterEach(()=>vi.useRealTimers());
 it("debounces valid edits, preserving source null and numeric zero",async()=>{
  vi.mocked(api).mockResolvedValue(facts(0));const {result,rerender}=renderHook(({amount})=>useMealPreview([{amount}],true),{initialProps:{amount:1}});
  expect(result.current.pending).toBe(true);rerender({amount:1.5});await flush();expect(api).toHaveBeenCalledTimes(1);expect(JSON.parse(vi.mocked(api).mock.calls[0][1]!.body as string).items).toEqual([{amount:1.5}]);expect(result.current.totals).toEqual(facts(0).totals);
 });
 it("ignores a slow stale response after a new portion succeeds",async()=>{
  let first!:(v:unknown)=>void;vi.mocked(api).mockImplementationOnce(()=>new Promise(r=>{first=r;})).mockResolvedValueOnce(facts(400));
  const {result,rerender}=renderHook(({amount})=>useMealPreview([{amount}],true),{initialProps:{amount:1}});await flush();rerender({amount:2});expect(result.current.totals).toBeNull();await flush();await act(async()=>first(facts(200)));expect(result.current.totals?.calories).toBe(400);
 });
 it("does not reuse a previous preview when returning to the same amount",async()=>{
  vi.mocked(api).mockResolvedValue(facts(200));const {result,rerender}=renderHook(({amount})=>useMealPreview([{amount}],amount>0),{initialProps:{amount:1}});await flush();rerender({amount:0});expect(result.current.totals).toBeNull();rerender({amount:1});expect(result.current.pending).toBe(true);expect(result.current.totals).toBeNull();await flush();expect(api).toHaveBeenCalledTimes(2);
 });
 it("does not call preview for invalid portions",async()=>{const {result}=renderHook(()=>useMealPreview([{amount:""}],false));await flush();expect(api).not.toHaveBeenCalled();expect(result.current.pending).toBe(false);});
 it("keeps failure separate from missing nutrition and supports retry",async()=>{
  vi.mocked(api).mockRejectedValueOnce(new Error("Temporarily unavailable")).mockResolvedValueOnce(facts(null));const {result}=renderHook(()=>useMealPreview([{amount:1}],true));await flush();expect(result.current.error).toBe("Temporarily unavailable");expect(result.current.totals).toBeNull();act(()=>result.current.retry());await flush();expect(result.current.error).toBe("");expect(result.current.totals?.calories).toBeNull();expect(result.current.totals?.carbs_g).toBe(0);
 });
 it("rejects invalid server nutrition",async()=>{vi.mocked(api).mockResolvedValue(facts(-1));const {result}=renderHook(()=>useMealPreview([{amount:1}],true));await flush();expect(result.current.error).toBe("Meal totals failed validation");});
});
