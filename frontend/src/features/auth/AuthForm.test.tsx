import {beforeEach,expect,it,vi} from "vitest";
import {render,screen} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {AuthForm} from "./AuthForm";

const mock=vi.hoisted(()=>({initializing:false,enabled:true,session:null as object|null,recovery:false,reset:vi.fn(),update:vi.fn(),signOut:vi.fn(),replace:vi.fn()}));
vi.mock("next/navigation",()=>({useRouter:()=>({replace:mock.replace}),usePathname:()=>"/auth/forgot-password"}));
vi.mock("./AccountProvider",()=>({useAccount:()=>({initializing:mock.initializing,session:mock.session,recovery:mock.recovery})}));
vi.mock("../../lib/supabase",()=>({supabase:()=>({auth:{resetPasswordForEmail:mock.reset,updateUser:mock.update,signOut:mock.signOut}})}));
vi.mock("../../lib/auth-policy",async importOriginal=>({...await importOriginal<typeof import("../../lib/auth-policy")>(),emailDeliveryEnabled:false,get passwordResetEnabled(){return mock.enabled;}}));
beforeEach(()=>{vi.clearAllMocks();mock.initializing=false;mock.enabled=true;mock.session=null;mock.recovery=false;mock.reset.mockResolvedValue({error:null});mock.update.mockResolvedValue({error:null});mock.signOut.mockResolvedValue({error:null});});

it("keeps credentials unavailable until account initialization attaches the form handlers",()=>{
 mock.initializing=true;const {rerender}=render(<AuthForm mode="sign-in"/>);
 expect(screen.getByLabelText("Email address")).toBeDisabled();expect(screen.getByLabelText("Password",{exact:true})).toBeDisabled();expect(screen.getByRole("button",{name:/Please wait/})).toBeDisabled();
 mock.initializing=false;rerender(<AuthForm mode="sign-in"/>);
 expect(screen.getByLabelText("Email address")).toBeEnabled();expect(screen.getByLabelText("Password",{exact:true})).toBeEnabled();expect(screen.getByRole("button",{name:"Sign in"})).toBeEnabled();
});

it("enables recovery independently of deferred signup email verification",async()=>{
 render(<AuthForm mode="forgot-password"/>);expect(screen.getByRole("button",{name:"Request reset link"})).toBeEnabled();await userEvent.type(screen.getByLabelText("Email address"),"synthetic@example.invalid");await userEvent.click(screen.getByRole("button",{name:"Request reset link"}));
 expect(mock.reset).toHaveBeenCalledWith("synthetic@example.invalid",{redirectTo:window.location.origin+"/auth/callback"});expect(await screen.findByRole("status")).toHaveTextContent("If an eligible account exists");expect(mock.update).not.toHaveBeenCalled();
});
it("keeps recovery disabled when its deployment flag is off",()=>{
 mock.enabled=false;render(<AuthForm mode="forgot-password"/>);expect(screen.getByRole("button",{name:"Request reset link"})).toBeDisabled();expect(screen.getByLabelText("Email address")).toBeDisabled();
});
it("shows a recoverable generic failure without exposing account existence",async()=>{
 mock.reset.mockResolvedValue({error:{message:"internal provider or account detail"}});render(<AuthForm mode="forgot-password"/>);await userEvent.type(screen.getByLabelText("Email address"),"synthetic@example.invalid");await userEvent.click(screen.getByRole("button",{name:"Request reset link"}));expect(await screen.findByRole("alert")).not.toHaveTextContent("internal provider");expect(screen.getByRole("button",{name:"Request reset link"})).toBeEnabled();
});
it("requires an actual recovery session before accepting a new password",()=>{
 mock.session={user:{id:"synthetic"}};render(<AuthForm mode="reset-password"/>);expect(screen.getByRole("button",{name:"Save new password"})).toBeDisabled();expect(mock.update).not.toHaveBeenCalled();
});
it("updates the password only in recovery, signs out and clears the password field",async()=>{
 mock.session={user:{id:"synthetic"}};mock.recovery=true;render(<AuthForm mode="reset-password"/>);await userEvent.type(screen.getByLabelText(/^New password/),"synthetic passphrase only");await userEvent.click(screen.getByRole("button",{name:"Save new password"}));expect(mock.update).toHaveBeenCalledWith({password:"synthetic passphrase only"});expect(mock.signOut).toHaveBeenCalled();expect(mock.replace).toHaveBeenCalledWith("/auth/sign-in");expect(screen.getByLabelText(/^New password/)).toHaveValue("");
});
