import { describe,it,expect } from "vitest";
import { progress,macroSplit,completeMean,calendarRange,localNoon } from "./ui-nutrition";
import { localDay } from "./personal-clock";
import type { Day } from "./nutrition";
describe("UI22 nutrition oracles",()=>{
 it("retains actual over-target percentages with capped tracks",()=>{expect(progress(300,200)).toEqual({percent:150,track:100});expect(progress(0,200)).toEqual({percent:0,track:0});for(const target of [undefined,0,-1,Infinity])expect(progress(20,target)).toBeNull();expect(progress(null,200)).toBeNull();});
 it("uses energy weighting and excludes fiber",()=>{const p=macroSplit(10,20,10)!;expect(p[0]).toBeCloseTo(19.0476190476,6);expect(p[1]).toBeCloseTo(38.0952380952,6);expect(p[2]).toBeCloseTo(42.8571428571,6);expect(macroSplit(0,0,0)).toBeNull();expect(macroSplit(null,20,10)).toBeNull();expect(macroSplit(0,20,0)).toEqual([0,100,0]);expect(macroSplit(-1,20,10)).toBeNull();});
 it("counts complete no-meal zeros and excludes unknown days",()=>{const days=[0,200,null].map(total=>({nutrients:{calories:{total}}})) as Day[];expect(completeMean(days,"calories")).toEqual({days:2,incomplete:1,mean:100});expect(completeMean([],"calories").mean).toBeNull();});
 it("uses the fixed seven-day completeness oracle",()=>{const days=[200,200,200,200,200,200,null].map(total=>({nutrients:{calories:{total,known_total:total??0}}})) as Day[];expect(completeMean(days,"calories")).toEqual({days:6,incomplete:1,mean:200});expect(days.reduce((n,d)=>n+d.nutrients.calories.known_total,0)).toBe(1200);});
 it("uses Monday weeks and 42-day month grids across year boundaries",()=>{expect(calendarRange("2026-11-30","weekly")).toEqual({start:"2026-11-30",end:"2026-12-07"});expect(calendarRange("2026-11-29","weekly")).toEqual({start:"2026-11-23",end:"2026-11-30"});expect(calendarRange("2026-12-31","monthly")).toEqual({start:"2026-11-30",end:"2027-01-11"});});
 for(const zone of ["UTC","America/New_York","Asia/Kolkata"]){for(const day of ["2026-03-08","2026-11-01","2026-12-31"])it(`preserves copied local date ${day} in ${zone}`,()=>{expect(localDay(new Date(localNoon(day,zone)),zone)).toBe(day);});}
 it("uses correct DST noon offsets without assuming midnight + 12 hours",()=>{expect(localNoon("2026-03-08","America/New_York")).toBe("2026-03-08T16:00:00.000Z");expect(localNoon("2026-11-01","America/New_York")).toBe("2026-11-01T17:00:00.000Z");expect(localNoon("2026-03-08","Asia/Kolkata")).toBe("2026-03-08T06:30:00.000Z");});
});
