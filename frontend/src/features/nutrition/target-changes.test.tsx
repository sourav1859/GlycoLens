import { act, render, screen } from "@testing-library/react";
import { expect,test,vi } from "vitest";
import { announceTargetChange,targetChangeEvent,useTargetVersion } from "./target-changes";
vi.mock("../auth/AccountProvider",()=>({useAccount:()=>({session:{user:{id:"owner"}}})}));
function Probe(){return <output>{useTargetVersion()}</output>;}
test("target invalidation ignores other owners and publishes no nutrition facts",()=>{
 render(<Probe/>);const observer=vi.fn();window.addEventListener(targetChangeEvent,observer);
 act(()=>announceTargetChange("other"));expect(screen.getByRole("status")).toHaveTextContent("0");
 act(()=>announceTargetChange("owner"));expect(screen.getByRole("status")).toHaveTextContent("1");
 expect(Object.keys((observer.mock.calls[1][0] as CustomEvent).detail).sort()).toEqual(["kind","origin","owner"]);
 window.removeEventListener(targetChangeEvent,observer);
});
