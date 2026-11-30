import {beforeEach,expect,it,vi} from "vitest";
import {fireEvent,render,screen,within} from "@testing-library/react";
import {AdaptiveDialog} from "./AdaptiveDialog";

beforeEach(()=>{
 Object.defineProperty(HTMLDialogElement.prototype,"showModal",{configurable:true,value:function(this:HTMLDialogElement){this.open=true;}});
 Object.defineProperty(HTMLDialogElement.prototype,"close",{configurable:true,value:function(this:HTMLDialogElement){this.open=false;this.dispatchEvent(new Event("close"));}});
});
it.each(["button","cancel"])("closing nested filters via %s leaves the meal picker open and notifies once",method=>{
 const parent=vi.fn(),child=vi.fn();render(<AdaptiveDialog open title="Meal picker" onClose={parent}><AdaptiveDialog open title="Filters" onClose={child}>Filters content</AdaptiveDialog></AdaptiveDialog>);
 const filters=screen.getByRole("dialog",{name:"Filters"});
 if(method==="button")fireEvent.click(within(filters).getByRole("button",{name:"Close dialog"}));else fireEvent(filters,new Event("cancel",{cancelable:true}));
 expect(child).toHaveBeenCalledTimes(1);expect(parent).not.toHaveBeenCalled();expect(screen.getByRole("dialog",{name:"Meal picker"})).toHaveAttribute("open");
});
