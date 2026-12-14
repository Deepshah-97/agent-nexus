export const SERVICES = [
  { id: "website", name: "Website Intelligence", icon: "Globe2", priority: "P1", category: "Knowledge", description: "A website-aware assistant that will answer questions about approved site content.", color: "violet" },
  { id: "knowledge", name: "Knowledge Base", icon: "BookOpen", priority: "P1", category: "Knowledge", description: "Document-grounded retrieval and question answering with source attribution.", color: "indigo" },
  { id: "document", name: "Document Extraction", icon: "FileScan", priority: "P1", category: "Documents", description: "Extract information from uploaded, authorized documents.", color: "sky" },
  { id: "json", name: "JSON Extraction", icon: "Braces", priority: "P1", category: "Documents", description: "Schema-guided structured extraction from natural-language inputs.", color: "amber" },
  { id: "validation", name: "Document Validation", icon: "ShieldCheck", priority: "P2", category: "Documents", description: "Check documents with configurable rules and AI-supported analysis.", color: "emerald" },
  { id: "analytics", name: "Data Analytics", icon: "ChartNoAxesColumnIncreasing", priority: "P2", category: "Data", description: "Data transformations, calculations, and actionable insights.", color: "pink" },
  { id: "voice", name: "Voice Conversation", icon: "AudioLines", priority: "P2", category: "Voice", description: "Real-time browser-based conversational voice experiences.", color: "rose" },
  { id: "speech", name: "Speech Processing", icon: "Mic", priority: "P2", category: "Voice", description: "Modular speech-to-text and text-to-speech capabilities.", color: "cyan" },
  { id: "email", name: "Email Automation", icon: "Mail", priority: "P3", category: "Automation", description: "Authorized email classification and action pipelines.", color: "amber" },
  { id: "workflow", name: "Workflow Automation", icon: "Workflow", priority: "P3", category: "Automation", description: "Coordinate multi-step agents, tools, and conditional logic.", color: "indigo" },
  { id: "phone", name: "Phone Calling", icon: "PhoneCall", priority: "P3", category: "Voice", description: "Optional telephone connectivity using external providers.", color: "rose" },
  { id: "custom", name: "Custom Agent Builder", icon: "Blocks", priority: "P3", category: "Automation", description: "Configurable agents, tools, system instructions, and workflows.", color: "violet" }
];
export const SERVICE_CATEGORIES = ["All", "Knowledge", "Documents", "Data", "Voice", "Automation"];
export const DEFAULT_AGENT = {
  name: "", description: "", type: "website", instructions: "",
  provider: "groq", model: "", welcome: "Hi there! How can I help you today?",
  accent: "#8b5cf6", position: "right", inputFormat: "text", outputFormat: "text",
  maxTokens: 1024, knowledgeSources: [], status: "draft"
};
export const PROVIDERS = [
  { id: "groq", name: "Groq", detail: "Bring your own provider key" },
  { id: "gemini", name: "Google Gemini", detail: "Bring your own provider key" },
  { id: "openai", name: "OpenAI", detail: "Bring your own provider key" }
];
export const NAV_GROUPS = [
  { title: "WORKSPACE", items: [
    ["dashboard", "Overview", "LayoutDashboard"],
    ["catalogue", "Agent Catalogue", "Boxes"],
    ["agents", "My Agents", "Bot"],
    ["playground", "Playground", "FlaskConical"]
  ] },
  { title: "BUILD & CONNECT", items: [
    ["knowledge", "Knowledge Sources", "BookOpen"],
    ["integrations", "Integrations", "Cable"],
    ["keys", "API Keys", "KeyRound"],
    ["providers", "Provider Settings", "SlidersHorizontal"]
  ] },
  { title: "OBSERVE", items: [
    ["logs", "Execution Logs", "ScrollText"],
    ["analytics", "Usage Analytics", "ChartColumnIncreasing"]
  ] },
  { title: "GENERAL", items: [
    ["settings", "Workspace Settings", "Settings2"],
    ["admin", "Admin Control Center", "ShieldCheck"]
  ] }
];
