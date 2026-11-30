import {render,screen} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {useState} from "react";
import {it,expect} from "vitest";
import {SegmentedTabs} from "./SegmentedTabs";
function Example(){const [value,setValue]=useState("recipe");return <><SegmentedTabs label="Food types" panelId="results" value={value} onChange={setValue} options={[{value:"recipe",label:"Recipes"},{value:"product",label:"Products"},{value:"ingredient",label:"Ingredients"}]}/><div role="tabpanel" id="results" aria-labelledby={`results-tab-${value}`}>{value}</div></>;}
it("supports roving focus, wrapping arrows, Home and End",async()=>{render(<Example/>);const user=userEvent.setup();screen.getByRole("tab",{name:"Recipes"}).focus();await user.keyboard("{ArrowRight}");expect(screen.getByRole("tab",{name:"Products"})).toHaveAttribute("aria-selected","true");expect(screen.getByRole("tabpanel")).toHaveAccessibleName("Products");await user.keyboard("{End}");expect(screen.getByRole("tab",{name:"Ingredients"})).toHaveFocus();await user.keyboard("{ArrowRight}");expect(screen.getByRole("tab",{name:"Recipes"})).toHaveFocus();await user.keyboard("{ArrowLeft}");expect(screen.getByRole("tab",{name:"Ingredients"})).toHaveFocus();await user.keyboard("{Home}");expect(screen.getByRole("tab",{name:"Recipes"})).toHaveFocus();});
