import {beforeEach,expect,it,vi} from "vitest";
import {render} from "@testing-library/react";
import {RecoveryRedirect} from "./RecoveryRedirect";

const mock=vi.hoisted(()=>({path:"/",replace:vi.fn()}));
vi.mock("next/navigation",()=>({usePathname:()=>mock.path,useRouter:()=>({replace:mock.replace})}));
beforeEach(()=>{vi.clearAllMocks();mock.path="/";});
it.each(["/","/auth/callback","/home"])("routes verified recovery from %s to password entry",path=>{
  mock.path=path;render(<RecoveryRedirect active/>);expect(mock.replace).toHaveBeenCalledWith("/auth/reset-password");
});
it("does not treat an ordinary session or a URL fragment alone as recovery",()=>{
  render(<RecoveryRedirect active={false}/>);expect(mock.replace).not.toHaveBeenCalled();
});
it("does not loop on the password entry route",()=>{
  mock.path="/auth/reset-password";render(<RecoveryRedirect active/>);expect(mock.replace).not.toHaveBeenCalled();
});
