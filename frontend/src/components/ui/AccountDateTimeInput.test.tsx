import { fireEvent,render,screen } from "@testing-library/react";
import { expect,test,vi } from "vitest";
import { AccountDateTimeInput } from "./AccountDateTimeInput";
test("local control shows account time and sends UTC only after deliberate edit",()=>{
 const changed=vi.fn();render(<AccountDateTimeInput label="Meal time" value="2026-12-06T17:00:00.000Z" zone="America/New_York" onChange={changed}/>);
 const input=screen.getByLabelText(/Meal time/) as HTMLInputElement;expect(input.value).toBe("2026-12-06T12:00");expect(changed).not.toHaveBeenCalled();fireEvent.change(input,{target:{value:"2026-12-06T13:30"}});expect(changed).toHaveBeenCalledWith("2026-12-06T18:30:00.000Z");
});
test.each(["2026-03-08T02:30","2026-11-01T01:30"])("DST input %s fails without guessing an instant",value=>{
 const changed=vi.fn();const view=render(<AccountDateTimeInput label="Meal time" value="2026-12-06T17:00:00Z" zone="America/New_York" onChange={changed}/>);
 fireEvent.change(screen.getByLabelText(/Meal time/),{target:{value}});expect(changed).toHaveBeenCalledWith("");view.rerender(<AccountDateTimeInput label="Meal time" value="" zone="America/New_York" onChange={changed}/>);expect(screen.getByRole("alert")).toBeVisible();
});
