"use client";
import {useEffect} from "react";
import {usePathname,useRouter} from "next/navigation";

export function RecoveryRedirect({active}:{active:boolean}) {
  const pathname=usePathname(),router=useRouter();
  useEffect(()=>{
    if(active && pathname!=="/auth/reset-password") router.replace("/auth/reset-password");
  },[active,pathname,router]);
  return null;
}
