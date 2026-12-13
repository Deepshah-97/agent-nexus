import React from "react";
import { DEFAULT_AGENT, PROVIDERS, SERVICES } from "../data/catalog.js";
import { Button, Field, Header, Icon, Panel, Pill, SectionHeading } from "./Primitives.jsx";
import WidgetPreview from "./WidgetPreview.jsx";

const SWATCHES = ["#8b5cf6", "#6366f1", "#0ea5e9", "#10b981", "#f97316", "#e11d48"];
export default function AgentEditor({ draft, newType, onSave, onCancel }) {
  const [form, setForm] = React.useState(() => ({...DEFAULT_AGENT, ...(draft || {}), type: draft?.type || newType || "website"}));
  const [tab, setTab] = React.useState("general");
  const [errors, setErrors] = React.useState({});
  const type = SERVICES.find(s=>s.id===form.type) || SERVICES[0];
  function set(key, value) { setForm(previous=>({...previous,[key]:value})); setErrors(old=>({...old,[key]:null})); }
  function submit(e) {
    e.preventDefault();
    const next = {};
    if (!form.name.trim()) next.name = "Agent name is required.";
    if (form.name.length > 80) next.name = "Use 80 characters or fewer.";
    if (form.websiteUrl?.trim()) {
      try { const parsed = new URL(form.websiteUrl); if (parsed.protocol!=="https:") next.websiteUrl = "Use a valid HTTPS URL."; }
      catch { next.websiteUrl = "Enter a valid URL, starting with https://"; }
    }
    if (!Number.isInteger(Number(form.maxTokens)) || Number(form.maxTokens) < 64 || Number(form.maxTokens) > 8192) next.maxTokens = "Use an integer between 64 and 8192.";
    setErrors(next);
    if (Object.keys(next).length) { setTab("general"); return; }
    onSave({ ...form, name: form.name.trim(), maxTokens: Number(form.maxTokens), status: "draft" });
  }
  return <div>
    <Header eyebrow="AGENT BUILDER / DRAFT" title={draft ? "Edit agent draft" : "Create an agent draft"}
      description="Configure the experience now; publishing and real execution are reserved for later phases."
      actions={<Button variant="outline" icon="ArrowLeft" onClick={onCancel}>Back to agents</Button>} />
    <div className="editor-banner"><Icon name="Info" size={17}/><span>Changes save locally in this browser. Agent indexing, provider connections and deployment are not active.</span><Pill tone="amber">Draft only</Pill></div>
    <div className="editor-layout">
      <form onSubmit={submit} className="editor-form">
        <div className="editor-tabs" role="tablist" aria-label="Agent configuration sections">
          {["general","intelligence","appearance","advanced"].map(t=><button type="button" role="tab" aria-selected={tab===t} className={tab===t?"tab-active":""} key={t} onClick={()=>setTab(t)}>{t[0].toUpperCase()+t.slice(1)}</button>)}
        </div>
        <Panel className="editor-panel">
          {tab==="general" && <>
            <SectionHeading title="Agent essentials" note="Start with the identity of your reusable service." />
            <div className="form-grid">
              <Field label="Agent name *" error={errors.name}><input className="control" maxLength={81} value={form.name} onChange={e=>set("name",e.target.value)} placeholder="e.g. Portfolio Assistant" aria-invalid={Boolean(errors.name)} /></Field>
              <Field label="Service type"><select className="control" value={form.type} onChange={e=>set("type",e.target.value)}>{SERVICES.map(s=><option key={s.id} value={s.id}>{s.name}</option>)}</select></Field>
            </div>
            <Field label="Description" hint="Visible in My Agents, not published to an API."><textarea className="control" rows="3" maxLength={500} value={form.description} onChange={e=>set("description",e.target.value)} placeholder="What will this agent eventually do?"/></Field>
            <Field label="Authorized website URL" hint="Saved as a draft only; crawling is not enabled." error={errors.websiteUrl}><input className="control" type="url" value={form.websiteUrl || ""} onChange={e=>set("websiteUrl",e.target.value)} placeholder="https://example.com" aria-invalid={Boolean(errors.websiteUrl)} /></Field>
            <div className="form-separator" />
            <SectionHeading title="AI provider preferences" note="Selection metadata only. No keys are collected or tested in Phase 1." />
            <div className="form-grid">
              <Field label="Provider"><select className="control" value={form.provider} onChange={e=>set("provider",e.target.value)}>{PROVIDERS.map(p=><option value={p.id} key={p.id}>{p.name}</option>)}</select></Field>
              <Field label="Model ID" hint="Optional. Enter a currently supported model when backend is available."><input className="control" value={form.model} onChange={e=>set("model",e.target.value)} placeholder="Provider model identifier" /></Field>
            </div>
          </>}
          {tab==="intelligence" && <>
            <SectionHeading title="Agent behavior" note="Define future instructions; these are not executed in the UI preview." />
            <Field label="System instructions"><textarea className="control mono-field" rows="8" maxLength={10000} value={form.instructions} onChange={e=>set("instructions",e.target.value)} placeholder="You are a helpful assistant. Answer only from authorized sources..." /></Field>
            <div className="notice-card"><Icon name="BookOpen" size={19}/><div><strong>Knowledge source linking is planned</strong><p>Source upload, indexing and citations become available after the backend and secure storage are implemented.</p></div></div>
          </>}
          {tab==="appearance" && <>
            <SectionHeading title="Chatbot appearance" note="Changes update the live visual preview on the right." />
            <Field label="Welcome message"><textarea className="control" rows="3" value={form.welcome} maxLength={300} onChange={e=>set("welcome",e.target.value)}/></Field>
            <Field label="Accent color"><div className="swatch-row">{SWATCHES.map(color=><button key={color} type="button" aria-label={"Choose "+color} aria-pressed={form.accent===color} className={"color-swatch " + (form.accent===color?"selected":"")} style={{backgroundColor:color}} onClick={()=>set("accent",color)} />)}<input className="hex-field" aria-label="Custom hex color" type="color" value={/^#[0-9A-F]{6}$/i.test(form.accent)?form.accent:"#8b5cf6"} onChange={e=>set("accent",e.target.value)}/></div></Field>
            <Field label="Widget position"><div className="radio-options">{["left","right"].map(pos=><button key={pos} type="button" onClick={()=>set("position",pos)} className={form.position===pos?"selected":""}><Icon name={pos==="left"?"PanelLeft":"PanelRight"} size={18}/>{pos==="left"?"Bottom left":"Bottom right"}</button>)}</div></Field>
          </>}
          {tab==="advanced" && <>
            <SectionHeading title="Interface contract" note="Desired input / output options for the future execution engine." />
            <div className="form-grid">
              <Field label="Input format"><select className="control" value={form.inputFormat} onChange={e=>set("inputFormat",e.target.value)}><option value="text">Text</option><option value="json">JSON</option></select></Field>
              <Field label="Output format"><select className="control" value={form.outputFormat} onChange={e=>set("outputFormat",e.target.value)}><option value="text">Text</option><option value="json">JSON</option></select></Field>
            </div>
            <Field label="Proposed maximum output tokens" hint="Configuration metadata only; no quotas are enforced in Phase 1." error={errors.maxTokens}><input className="control" type="number" min="64" max="8192" step="1" value={form.maxTokens} onChange={e=>set("maxTokens",e.target.value)} /></Field>
            <div className="notice-card"><Icon name="Shield" size={19}/><div><strong>Security boundary</strong><p>Never paste API keys or private data into agent drafts. Secret storage and tenant isolation arrive in Phase 2.</p></div></div>
          </>}
          <div className="editor-actions"><Button variant="outline" onClick={onCancel}>Cancel</Button><button className="btn btn-primary" type="submit"><Icon name="Save" size={17}/>{draft?"Save changes":"Create draft"}</button></div>
        </Panel>
      </form>
      <div className="preview-column"><div className="preview-header"><span><Icon name="Eye" size={16}/> Live appearance preview</span><Pill tone="violet">Simulated</Pill></div>
        <WidgetPreview key={form.position} name={form.name || "Your Assistant"} welcome={form.welcome} accent={form.accent} position={form.position} />
        <div className="preview-summary"><Icon name={type.icon} size={19}/><span><strong>{type.name}</strong><small>{type.priority} · Execution not connected</small></span></div>
      </div>
    </div>
  </div>;
}
