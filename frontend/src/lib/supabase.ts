import { createClient, type SupabaseClient } from "@supabase/supabase-js";

let connection: SupabaseClient | undefined;

function initialAuthFlow(): "pkce" | "implicit" {
  if (typeof window === "undefined") return "pkce";
  const { pathname, hash } = window.location;
  const fragment = new URLSearchParams(hash.slice(1));
  // Dashboard recovery links carry an implicit session rather than a PKCE code.
  // The SDK still verifies the access token with Auth before emitting recovery.
  const recoveryLanding = ["/", "/auth/callback", "/auth/reset-password"].includes(pathname);
  return recoveryLanding && fragment.get("type") === "recovery" &&
    !!fragment.get("access_token") && !!fragment.get("refresh_token") ? "implicit" : "pkce";
}

export function supabase() {
  if (!connection) {
    const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
    const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
    if (!url || !key) throw new Error("The account connection is not configured");
    connection = createClient(url, key, { auth: { flowType: initialAuthFlow(), persistSession: true, autoRefreshToken: true, detectSessionInUrl: true } });
  }
  return connection;
}
