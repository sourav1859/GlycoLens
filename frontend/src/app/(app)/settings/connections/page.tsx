import Link from "next/link";
import { DexcomSandbox } from "../../../../features/integrations/DexcomSandbox";
export default function Page(){return <><section className="surface"><h1>Data connections</h1><p>Personal meal logging works without glucose data. Real personal CGM connections are not enabled. Virtual-patient simulation and reviewed replay have a separate research workspace.</p><Link className="button" href="/demo">Open virtual simulation</Link></section><DexcomSandbox/></>;}
