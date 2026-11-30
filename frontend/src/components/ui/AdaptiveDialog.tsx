"use client";
import { useEffect, useRef, useId, type ReactNode } from "react";
import { Icon } from "./Icon";

export function AdaptiveDialog({ open, title, onClose, children }: { open: boolean; title: string; onClose: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null);
  const returnFocus = useRef<HTMLElement | null>(null);
  const titleId = useId();
  useEffect(() => {
    const dialog = ref.current;
    if (open && dialog && !dialog.open) {
      returnFocus.current = document.activeElement instanceof HTMLElement ? document.activeElement : null;
      dialog.showModal();
    }
    if (!open && dialog?.open) dialog.close();
    return () => {
      if (open) queueMicrotask(() => {
        if ((!dialog?.isConnected || !dialog.open) && returnFocus.current?.isConnected) returnFocus.current.focus();
      });
    };
  }, [open]);
  function close(){if(ref.current?.open)ref.current.close();}
  return <dialog ref={ref} className="adaptive-dialog" aria-labelledby={titleId} onCancel={event=>{if(event.target!==event.currentTarget)return;event.preventDefault();close();}} onClose={event=>{if(event.target===event.currentTarget)onClose();}} onClick={event => { if (event.target === ref.current) close(); }}>
    <div className="dialog-heading"><h2 id={titleId}>{title}</h2><button className="icon-button" type="button" onClick={close} aria-label="Close dialog"><Icon name="close" /></button></div>
    {children}
  </dialog>;
}
