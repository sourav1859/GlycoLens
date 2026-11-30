"use client";
import {AdaptiveDialog} from "../../components/ui/AdaptiveDialog";
import type {DiscoveryInitial} from "../catalog/DiscoveryCatalogBrowser";
import {MealComposer} from "./MealComposer";

export function CatalogLogDialog({selection,onClose}:{selection:DiscoveryInitial;onClose:()=>void}) {
 return <AdaptiveDialog open title="Log this meal?" onClose={onClose}>
  <MealComposer compact initialMode="catalog" initialCatalog={selection}
   draftNamespace={`catalog-modal:${selection.release}:${selection.kind}:${selection.source}`}
   onSaved={onClose}/>
  <button className="button secondary modal-cancel" onClick={onClose}>Cancel</button>
 </AdaptiveDialog>;
}
