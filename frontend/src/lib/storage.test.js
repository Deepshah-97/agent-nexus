import { describe, expect, it } from "vitest";
import { makeDraft, persistDrafts, readDrafts } from "./storage.js";

function memoryStorage() {
  const values = new Map();
  return { getItem: key => values.get(key) ?? null, setItem: (key, value) => values.set(key, value) };
}

describe("non-secret draft persistence", () => {
  it("round-trips valid drafts", () => {
    const storage = memoryStorage();
    const draft = makeDraft({ name: "Portfolio", type: "website", instructions: "Answer from content." });
    persistDrafts([draft], storage);
    expect(readDrafts(storage)[0].name).toBe("Portfolio");
    expect(readDrafts(storage)[0].status).toBe("draft");
  });
  it("never stores API keys or unexpected sensitive fields", () => {
    const storage = memoryStorage();
    persistDrafts([{ id: "1", name: "Test", apiKey: "VERY_SECRET", secret: "OTHER_SECRET", providerKey: "KEY" }], storage);
    expect(storage.getItem("agentnexus:drafts:v1")).not.toContain("SECRET");
    expect(storage.getItem("agentnexus:drafts:v1")).not.toContain("KEY");
  });
  it("treats malicious or corrupt saved statuses as drafts", () => {
    const storage = memoryStorage();
    storage.setItem("agentnexus:drafts:v1", JSON.stringify([{ id: "1", name: "Test", status: "published" }]));
    expect(readDrafts(storage)[0].status).toBe("draft");
    storage.setItem("agentnexus:drafts:v1", "not-json");
    expect(readDrafts(storage)).toEqual([]);
  });
});
