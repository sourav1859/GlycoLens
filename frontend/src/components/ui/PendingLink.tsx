"use client";
import Link,{useLinkStatus} from "next/link";
import type { ComponentProps } from "react";
function Hint(){const {pending}=useLinkStatus();return <span className="link-pending" role="status">{pending?"Opening…":""}</span>;}
export function PendingLink({children,...props}:ComponentProps<typeof Link>){return <Link {...props}>{children}<Hint/></Link>;}
