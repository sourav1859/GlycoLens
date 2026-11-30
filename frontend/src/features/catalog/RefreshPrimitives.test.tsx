import {render,screen,fireEvent} from "@testing-library/react";
import {it,expect} from "vitest";
import {SourceImage} from "./RefreshCatalog";
import {servingFacts} from "../../lib/discovery";
import type {CatalogEntry} from "../../lib/catalog";
const entry={basis:"per_recipe",yield_servings:"4",nutrients:{calories:"800",carbs_g:"120",protein_g:"40",fat_g:"20",fiber_g:"8"}} as CatalogEntry;
it("normalizes whole recipe once while already per-serving facts stay unchanged",()=>{expect(servingFacts(entry)).toEqual({calories:200,carbs_g:30,protein_g:10,fat_g:5,fiber_g:2});expect(servingFacts({...entry,basis:"per_serving",nutrients:{...entry.nutrients,calories:"200"}})?.calories).toBe(200);expect(servingFacts({...entry,yield_servings:"0"})).toBeNull();expect(servingFacts({...entry,basis:"per_100g"})).toBeNull();});
it("omits an absent image and removes failed imagery without a blank slab",()=>{const {rerender,container}=render(<SourceImage name="Synthetic food"/>);expect(container).toBeEmptyDOMElement();rerender(<SourceImage name="Synthetic food" url="https://i5.walmartimages.com/synthetic.png"/>);expect(screen.getByRole("img")).toHaveAttribute("loading","lazy");fireEvent.error(screen.getByRole("img"));expect(container).toBeEmptyDOMElement();rerender(<SourceImage name="Synthetic food" url="https://i5.walmartimages.com/other.png"/>);expect(screen.getByRole("img")).toHaveAccessibleName("Synthetic food");});
