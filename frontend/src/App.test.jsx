import React from "react";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import App from "./App.jsx";

beforeEach(() => { localStorage.clear(); window.location.hash = "#/dashboard"; });
afterEach(() => cleanup());

describe("AgentNexus Phase 1 workspace", () => {
  it("shows the dashboard and an honest local-only state", () => {
    render(<App />);
    expect(screen.getByRole("heading", { name: /Welcome to My Workspace/ })).toBeTruthy();
    expect(screen.getByText("No execution backend connected")).toBeTruthy();
  });
  it("navigates to the agent catalogue and filters services", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Agent Catalogue" }));
    expect(screen.getByRole("heading", { name: "Agent Catalogue" })).toBeTruthy();
    fireEvent.change(screen.getByRole("textbox", { name: "Search catalogue" }), { target: { value: "Website Intelligence" }});
    expect(screen.getByText("Showing 1 of 12 service blueprints", { exact: false })).toBeTruthy();
  });
  it("creates a locally saved draft and can edit it", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Create agent draft" }));
    fireEvent.change(screen.getByPlaceholderText("e.g. Portfolio Assistant"), { target: { value: "Portfolio Assistant" } });
    fireEvent.click(screen.getByRole("button", { name: "Create draft" }));
    expect(screen.getByRole("heading", { name: "My Agents" })).toBeTruthy();
    expect(screen.getByRole("heading", { name: "Portfolio Assistant" })).toBeTruthy();
    expect(localStorage.getItem("agentnexus:drafts:v1")).toContain("Portfolio Assistant");
    fireEvent.click(screen.getByRole("button", { name: "Edit draft" }));
    expect(screen.getByRole("heading", { name: "Edit agent draft" })).toBeTruthy();
  });
  it("requires an agent name before saving", () => {
    render(<App />);
    fireEvent.click(screen.getByRole("button", { name: "Create agent draft" }));
    fireEvent.click(screen.getByRole("button", { name: "Create draft" }));
    expect(screen.getByRole("alert").textContent).toContain("Agent name is required");
  });
});
