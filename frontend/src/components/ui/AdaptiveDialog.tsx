"use client";
import { useEffect, useRef, type ReactNode, type RefObject } from "react";
import { Icon } from "./Icon";

export function AdaptiveDialog({ open, title, onClose, children,wide=false,onNavigate,closeDisabled=false,initialFocusRef,describedBy }: { open: boolean; title: string; onClose: () => void; children: ReactNode;wide?:boolean;onNavigate?:()=>void;closeDisabled?:boolean;initialFocusRef?:RefObject<HTMLElement|null>;describedBy?:string }) {
  const ref = useRef<HTMLDialogElement>(null);
  const returnFocus = useRef<HTMLElement | null>(null);
  useEffect(() => {
    const dialog = ref.current;
    if (open && dialog && !dialog.open) {
      returnFocus.current = document.activeElement instanceof HTMLElement ? document.activeElement : null;
      dialog.showModal();
      initialFocusRef?.current?.focus();
    }
    if (!open && dialog?.open) dialog.close();
    return () => {
      if (open) queueMicrotask(() => {
        if ((!dialog?.isConnected || !dialog.open) && returnFocus.current?.isConnected) returnFocus.current.focus();
      });
    };
  }, [open,initialFocusRef]);
  function close(){if(!closeDisabled&&ref.current?.open)ref.current.close();}
  return <dialog ref={ref} className={`adaptive-dialog${wide?" dialog-wide":""}`} aria-label={title} aria-describedby={describedBy} onCancel={event=>{if(event.target!==event.currentTarget)return;event.preventDefault();close();}} onClose={event=>{if(event.target===event.currentTarget)onClose();}} onClick={event => { if (event.target === ref.current) close(); }}>
    <div className="dialog-heading"><h2>{title}</h2><button className="icon-button" type="button" disabled={closeDisabled} onClick={close} aria-label="Close dialog"><Icon name="close" /></button></div>
    <div className="dialog-body" onClickCapture={event=>{if(event.target instanceof Element&&event.target.closest("a[href]"))onNavigate?.();}}>{children}</div>
  </dialog>;
}
