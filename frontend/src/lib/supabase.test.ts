import {beforeEach,afterEach,expect,it,vi} from "vitest";

const mock=vi.hoisted(()=>({create:vi.fn(()=>({auth:{}}))}));
vi.mock("@supabase/supabase-js",()=>({createClient:mock.create}));
beforeEach(()=>{vi.resetModules();vi.clearAllMocks();vi.stubEnv("NEXT_PUBLIC_SUPABASE_URL","https://synthetic.example.invalid");vi.stubEnv("NEXT_PUBLIC_SUPABASE_ANON_KEY","synthetic-public-key");window.history.replaceState(null,"","/");});
afterEach(()=>{vi.unstubAllEnvs();window.history.replaceState(null,"","/");});

async function flow(path:string) {
  window.history.replaceState(null,"",path);
  const {supabase}=await import("./supabase");
  supabase();
  return (mock.create.mock.calls[0] as unknown as [string,string,{auth:{flowType:string}}])[2].auth.flowType;
}
const recovery=new URLSearchParams({access_token:"synthetic-access",refresh_token:"synthetic-refresh",type:"recovery",expires_in:"3600",token_type:"bearer"}).toString();
it.each(["/","/auth/callback","/auth/reset-password"])("accepts dashboard recovery fragments at %s",async path=>{
  expect(await flow(path+"#"+recovery)).toBe("implicit");
});
it.each(["/auth/callback?code=synthetic-code","/auth/sign-in","/#type=recovery","/auth/callback#access_token=synthetic-access&type=recovery","/search#"+recovery,"/#"+recovery.replace("type=recovery","type=signup")])("preserves PKCE outside a complete recovery landing: %s",async path=>{
  expect(await flow(path)).toBe("pkce");
});
