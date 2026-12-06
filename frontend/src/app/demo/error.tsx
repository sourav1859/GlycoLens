"use client";
import { AsyncState } from "../../components/ui/AsyncState";
export default function ErrorPage({reset}:{reset:()=>void}){return <AsyncState title="This simulation page couldn’t load" message="Your saved results remain available. Try loading this page again." error retry={reset}/>;}
