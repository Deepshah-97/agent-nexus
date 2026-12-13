// Phase 1 uses localStorage only for non-secret drafts and display preferences.
export const DRAFTS_KEY = "agentnexus:drafts:v1";
export const SETTINGS_KEY = "agentnexus:settings:v1";

export function readDrafts(storage = globalThis.localStorage) {
  try {
    const value = JSON.parse(storage.getItem(DRAFTS_KEY) || "[]");
    if (!Array.isArray(value)) return [];
    return value.filter(item => item && typeof item.id === "string" && typeof item.name === "string")
      .map(item => ({
        ...item, status: "draft", // never treat client-supplied publish status as real
        providerKey: undefined, apiKey: undefined, secret: undefined
      }));
  } catch { return []; }
}

export function persistDrafts(drafts, storage = globalThis.localStorage) {
  // Whitelist saved draft fields; never persist credentials accidentally.
  const allowed = ["id", "name", "description", "type", "instructions", "provider", "model",
    "welcome", "websiteUrl", "accent", "position", "inputFormat", "outputFormat", "maxTokens", "knowledgeSources",
    "createdAt", "updatedAt"];
  const sanitized = drafts.map(item => Object.fromEntries(
    allowed.filter(key => Object.hasOwn(item, key)).map(key => [key, item[key]])
  ));
  storage.setItem(DRAFTS_KEY, JSON.stringify(sanitized));
}

export function readSettings(storage = globalThis.localStorage) {
  try {
    const value = JSON.parse(storage.getItem(SETTINGS_KEY) || "{}");
    return { name: typeof value.name === "string" ? value.name : "My Workspace" };
  } catch { return { name: "My Workspace" }; }
}

export function persistSettings(settings, storage = globalThis.localStorage) {
  storage.setItem(SETTINGS_KEY, JSON.stringify({ name: settings.name }));
}

export function makeDraft(fields, now = new Date().toISOString()) {
  return { ...fields, id: globalThis.crypto?.randomUUID?.() || "draft-" + Date.now(),
    status: "draft", createdAt: now, updatedAt: now };
}
