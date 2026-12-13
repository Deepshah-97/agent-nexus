import React from "react";
import {render,screen,cleanup} from "@testing-library/react";
import {afterEach,it,expect} from "vitest";
import AdminPanel from "./AdminPanel.jsx";
afterEach(cleanup);
it("locks admin controls before server authorization",()=>{
 render(<AdminPanel/>);
 expect(screen.getByRole("heading",{name:"Admin Control Center"})).toBeTruthy();
 expect(screen.getByRole("button",{name:"Verify administrator session"}).disabled).toBe(true);
 expect(screen.queryByRole("button",{name:"Save service policy"})).toBeNull();
});
