import React from "react";
import { SERVICES, SERVICE_CATEGORIES, PROVIDERS } from "./data/catalog.js";
import { makeDraft, persistDrafts, persistSettings, readDrafts, readSettings } from "./lib/storage.js";
import { Button, CopyButton, Empty, Header, Icon, Panel, Pill, PreviewTag, SectionHeading } from "./components/Primitives.jsx";
import AdminPanel from "./components/AdminPanel.jsx";
import ConnectedWorkspace from "./components/ConnectedWorkspace.jsx";
import {configured} from "./lib/connection.js";
import Shell from "./components/Shell.jsx";
import AgentEditor from "./components/AgentEditor.jsx";
import WidgetPreview from "./components/WidgetPreview.jsx";

const PAGES = new Set(["dashboard","catalogue","agents","configure","playground","knowledge","integrations","keys","providers","logs","analytics","settings","admin"]);
function getHashPage() {
  const p = window.location.hash.replace(/^#\/?/, "").split("/")[0];
  return PAGES.has(p) ? p : "dashboard";
}
function prettyDate(value) {
  if (!value) return "Just now";
  const date = new Date(value);
  return Number.isNaN(date.valueOf()) ? "Unknown" : date.toLocaleDateString(undefined, {month:"short",day:"numeric",year:"numeric"});
}

function ServiceCard({ service, onCreate, compact=false }) {
  return <Panel className={"service-card "+(compact?"service-card-compact":"")}>
    <div className="service-top"><span className={"service-icon tone-"+service.color}><Icon name={service.icon} size={23}/></span>
      <Pill tone="neutral">{service.priority}</Pill></div>
    <h3>{service.name}</h3><p>{service.description}</p>
    <div className="service-bottom"><span><span className="tiny-dot"/> Service planned</span>
      <button aria-label={"Create "+service.name+" draft"} onClick={()=>onCreate(service.id)} className="round-arrow"><Icon name="ArrowUpRight" size={19}/></button></div>
  </Panel>;
}

function Metric({icon,label,value,detail,color="violet"}) {
  return <Panel className="metric"><div className="metric-top"><span>{label}</span><span className={"metric-icon tone-"+color}><Icon name={icon} size={20}/></span></div>
    <strong>{value}</strong><small>{detail}</small></Panel>;
}

function Dashboard({drafts,onCreate,setPage,workspaceName}) {
  const latest=[...drafts].sort((a,b)=>String(b.updatedAt||"").localeCompare(String(a.updatedAt||""))).slice(0,4);
  return <>
    <Header eyebrow="CONTROL CENTER / OVERVIEW" title={"Welcome to "+workspaceName}
      description="A single workspace to design, configure and eventually deploy reusable AI services."
      actions={<Button icon="Plus" onClick={()=>onCreate("website")}>Create agent draft</Button>} />
    <div className="hero">
      <div className="hero-orb hero-orb-one"/><div className="hero-orb hero-orb-two"/>
      <div className="hero-content"><span className="hero-kicker"><span className="live-dot"/> INTRODUCING YOUR DEVELOPMENT WORKSPACE</span>
        <h2>Build once.<br/><span>Integrate anywhere.</span></h2>
        <p>Craft powerful AI experiences from one unified platform. Start with a local agent draft and shape what's next.</p>
        <div className="hero-actions"><Button variant="light" icon="Sparkles" onClick={()=>onCreate("website")}>Start building <Icon name="ArrowRight" size={15}/></Button>
        <Button variant="hero-outline" icon="Compass" onClick={()=>setPage("catalogue")}>Explore services</Button></div>
      </div>
      <div className="hero-art" aria-hidden="true"><div className="art-track art-track-1"/><div className="art-track art-track-2"/>
        <div className="art-node art-node-a"><Icon name="Globe2" size={27}/></div>
        <div className="art-node art-node-b"><Icon name="Braces" size={25}/></div>
        <div className="art-node art-node-c"><Icon name="AudioLines" size={25}/></div>
        <div className="art-core"><Icon name="Orbit" size={54} strokeWidth={1.5}/><span>AGENTNEXUS</span></div>
      </div>
    </div>
    <div className="metrics-grid">
      <Metric label="Configured agents" value={drafts.length} detail="Drafts saved on this device" icon="Boxes"/>
      <Metric label="Published agents" value="0" detail="Publishing not implemented" icon="Send" color="sky"/>
      <Metric label="Draft agents" value={drafts.length} detail="Editable in My Agents" icon="FilePenLine" color="amber"/>
      <Metric label="API requests" value="—" detail="No execution backend connected" icon="Activity" color="emerald"/>
    </div>
    <div className="dashboard-lower">
      <div className="dashboard-primary"><SectionHeading title="Agent service catalogue" note="Start with a reusable service blueprint."
          action={<Button variant="text" onClick={()=>setPage("catalogue")}>Browse all <Icon name="ArrowRight" size={16}/></Button>}/>
        <div className="service-grid service-grid-preview">{SERVICES.slice(0,3).map(s=><ServiceCard key={s.id} service={s} onCreate={onCreate} compact/>)}</div>
        <SectionHeading title="Recent local activity" note="Your changes in this browser. Not server execution logs."
          action={<Button variant="text" onClick={()=>setPage("agents")}>View drafts <Icon name="ArrowRight" size={16}/></Button>}/>
        <Panel className="activity-panel">{latest.length ? latest.map((a,i)=><div className="activity-item" key={a.id}><span className="activity-icon"><Icon name="FilePenLine" size={17}/></span><div><strong>{a.name}</strong><small>Draft configuration {i===0?"updated":"saved"} · {prettyDate(a.updatedAt)}</small></div><Pill tone="neutral">Local</Pill></div>) : <Empty icon="Clock3" title="No activity yet" text="Create an agent draft to start your local activity history." action={<Button variant="outline" onClick={()=>onCreate("website")}>Create draft</Button>}/>}</Panel>
      </div>
      <aside className="dashboard-side">
        <SectionHeading title="Workspace health" note="Current connection readiness"/>
        <Panel className="status-panel"><div className="status-row"><span className="status-symbol"><Icon name="HardDrive" size={17}/></span><div><strong>Local draft storage</strong><small>Available in this browser</small></div><Pill tone="emerald">Local</Pill></div>
        <div className="status-row"><span className="status-symbol"><Icon name="Server" size={17}/></span><div><strong>Execution engine</strong><small>Planned · Phase 2</small></div><Pill>Offline</Pill></div>
        <div className="status-row"><span className="status-symbol"><Icon name="KeyRound" size={17}/></span><div><strong>Provider credentials</strong><small>Secure vault not installed</small></div><Pill>Not set</Pill></div></Panel>
        <Panel className="next-steps"><span className="side-kicker"><Icon name="Lightbulb" size={15}/> GET STARTED</span><h3>From idea to integration.</h3><p>Start configuring your first Website Intelligence agent. The AI engine and public embed script come later.</p><div className="progress-steps"><div><span className="step-number">01</span><span>Design your draft</span><Icon name="CheckCircle2" size={16}/></div><div><span className="step-number">02</span><span>Connect secure backend</span><Icon name="Lock" size={16}/></div><div><span className="step-number">03</span><span>Publish an integration</span><Icon name="Lock" size={16}/></div></div>
          <Button variant="outline" icon="ArrowUpRight" onClick={()=>onCreate("website")}>Create first draft</Button></Panel>
      </aside>
    </div>
  </>;
}

function Catalogue({onCreate, search, setSearch}) {
  const [category,setCategory]=React.useState("All"), [priority,setPriority]=React.useState("All");
  const list=SERVICES.filter(s=>(category==="All"||s.category===category)&&(priority==="All"||s.priority===priority)&&
    (s.name+" "+s.description+" "+s.category).toLowerCase().includes(search.toLowerCase()));
  return <><Header eyebrow="DISCOVER / SERVICES" title="Agent Catalogue" description="Blueprints for reusable AI capabilities. Every service execution backend is currently planned." actions={<Pill tone="violet">{SERVICES.length} service blueprints</Pill>}/>
    <div className="catalogue-tools"><div className="catalogue-search"><Icon name="Search" size={18}/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search services by name or capability..." aria-label="Search catalogue"/></div><select aria-label="Filter by priority" value={priority} onChange={e=>setPriority(e.target.value)} className="filter-select"><option>All</option><option>P1</option><option>P2</option><option>P3</option></select></div>
    <div className="filter-pills">{SERVICE_CATEGORIES.map(c=><button key={c} aria-pressed={category===c} className={category===c?"selected":""} onClick={()=>setCategory(c)}>{c}</button>)}</div>
    <div className="results-count">Showing {list.length} of {SERVICES.length} service blueprints <span>· Select any to create a local configuration draft</span></div>
    {list.length?<div className="service-grid catalogue-grid">{list.map(s=><ServiceCard key={s.id} service={s} onCreate={onCreate}/>)}</div>:<Panel><Empty icon="SearchX" title="No matching services" text="Try a different keyword, category or priority." action={<Button variant="outline" onClick={()=>{setSearch("");setCategory("All");setPriority("All");}}>Clear filters</Button>}/></Panel>}
  </>;
}

function MyAgents({drafts,onCreate,onEdit,onDelete}) {
  const [query,setQuery]=React.useState(""),[type,setType]=React.useState("all"),[pendingDelete,setPendingDelete]=React.useState(null);
  const list=[...drafts].filter(d=>(type==="all"||d.type===type)&&(d.name+" "+d.description).toLowerCase().includes(query.toLowerCase()))
    .sort((a,b)=>String(b.updatedAt||"").localeCompare(String(a.updatedAt||"")));
  return <><Header eyebrow="YOUR WORK / LOCAL DRAFTS" title="My Agents" description="Create, edit and manage non-secret agent configurations in this browser." actions={<Button icon="Plus" onClick={()=>onCreate("website")}>New agent draft</Button>}/>
    <div className="local-note"><Icon name="Laptop" size={17}/> All agents listed here are local drafts. None is published, connected to an AI model, or backed up to a server.</div>
    <div className="catalogue-tools"><div className="catalogue-search"><Icon name="Search" size={17}/><input aria-label="Search my agents" value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search your agents..." /></div><select className="filter-select" aria-label="Filter agent type" value={type} onChange={e=>setType(e.target.value)}><option value="all">All service types</option>{SERVICES.map(s=><option key={s.id} value={s.id}>{s.name}</option>)}</select></div>
    {list.length ? <div className="agent-grid">{list.map(agent=>{const service=SERVICES.find(s=>s.id===agent.type)||SERVICES[0];return <Panel className="agent-card" key={agent.id}><div className="agent-card-top"><span className={"service-icon tone-"+service.color}><Icon name={service.icon} size={23}/></span><Pill tone="amber">Draft</Pill></div>
      <h3>{agent.name}</h3><p>{agent.description||"No description provided."}</p><div className="agent-meta"><span>{service.name}</span><span>Edited {prettyDate(agent.updatedAt)}</span></div><div className="agent-buttons"><Button variant="outline" icon="Pencil" onClick={()=>onEdit(agent.id)}>Edit draft</Button><Button variant="danger" icon="Trash2" aria-label={"Delete "+agent.name} onClick={()=>setPendingDelete(agent.id)}>Delete</Button></div></Panel>})}</div>
      : drafts.length===0?<Panel><Empty icon="Bot" title="Your workspace starts here" text="You haven't created any agent drafts. Create one to begin designing a reusable service." action={<Button icon="Plus" onClick={()=>onCreate("website")}>Create your first draft</Button>}/></Panel>
      :<Panel><Empty icon="SearchX" title="No matching agents" text="Try another name or service type." action={<Button variant="outline" onClick={()=>{setQuery("");setType("all");}}>Clear filters</Button>}/></Panel>}
    {pendingDelete && <div className="modal-scrim" role="presentation"><div className="confirm-modal" role="dialog" aria-modal="true" aria-labelledby="delete-heading"><span className="danger-icon"><Icon name="Trash2" size={23}/></span><h2 id="delete-heading">Delete this draft?</h2><p>This action permanently removes this local configuration from your browser. No published service will be affected.</p><div className="modal-actions"><Button variant="outline" onClick={()=>setPendingDelete(null)}>Cancel</Button><Button variant="danger-solid" onClick={()=>{onDelete(pendingDelete);setPendingDelete(null);}}>Delete draft</Button></div></div></div>}
  </>;
}

function Playground({drafts,onCreate}) {
  const [selected,setSelected]=React.useState(""),[messages,setMessages]=React.useState([]),[input,setInput]=React.useState("");
  const agent=drafts.find(d=>d.id===selected);
  function send(e){e.preventDefault();if(!input.trim()||!agent)return;setMessages(m=>[...m,{role:"user",text:input.trim()},{role:"preview",text:"This is a simulated response bubble, not an answer from an AI model. Connect an execution backend in Phase 2–3 to generate responses and source citations."}]);setInput("");}
  function choose(value){setSelected(value);setMessages([]);}
  return <><Header eyebrow="DESIGN / TEST EXPERIENCE" title="Agent Playground" description="Try the conversation interface and widget appearance. No AI requests are sent." actions={<Pill tone="amber"><Icon name="FlaskConical" size={13}/> Simulated preview</Pill>}/>
    <div className="editor-banner"><Icon name="AlertCircle" size={17}/><span>All responses in this playground are fixed simulation text. No provider calls, source retrieval, citations or execution telemetry exist yet.</span></div>
    {drafts.length===0?<Panel><Empty icon="FlaskConical" title="Create a draft to preview" text="The playground uses your agent's saved name, welcome message and branding." action={<Button onClick={()=>onCreate("website")} icon="Plus">Create agent draft</Button>}/></Panel>:
    <div className="playground-layout"><Panel className="play-chat"><div className="play-toolbar"><div><span className="field-label">SELECT AGENT DRAFT</span><select className="control" aria-label="Select agent draft" value={selected} onChange={e=>choose(e.target.value)}><option value="">Select a draft...</option>{drafts.map(d=><option key={d.id} value={d.id}>{d.name}</option>)}</select></div><Button variant="outline" icon="RotateCcw" disabled={!messages.length} onClick={()=>setMessages([])}>Reset</Button></div>
      <div className="play-messages" aria-live="polite">{agent?<><div className="chat-system">SIMULATED CONVERSATION · NO MODEL CONNECTED</div><div className="play-line"><span className="bot-avatar"><Icon name="Sparkles" size={15}/></span><p>{agent.welcome||"Hi! How can I help?"}</p></div>{messages.map((m,i)=><div key={i} className={"play-line "+(m.role==="user"?"play-line-user":"")}><span className="bot-avatar"><Icon name={m.role==="user"?"UserRound":"Sparkles"} size={15}/></span><p>{m.text}</p></div>)}</>:<Empty icon="MessagesSquare" title="Select an agent" text="Choose one of your local drafts to preview a conversation." />}</div>
      <form className="play-input" onSubmit={send}><input disabled={!agent} value={input} onChange={e=>setInput(e.target.value)} placeholder={agent?"Type a preview message...":"Select an agent first"} aria-label="Playground prompt"/><button type="submit" disabled={!agent||!input.trim()} aria-label="Send preview"><Icon name="ArrowUp" size={19}/></button></form></Panel>
      <div className="play-preview"><div className="preview-header"><span><Icon name="Smartphone" size={16}/> Widget live preview</span><Pill tone="violet">UI only</Pill></div><WidgetPreview key={agent?.id||"empty"} compact name={agent?.name||"Your Assistant"} welcome={agent?.welcome||"Hello! This is a preview."} accent={agent?.accent} position={agent?.position}/><Panel className="preview-details"><strong>Execution information</strong><div><span>Request ID</span><span>Not available</span></div><div><span>Latency / tokens</span><span>Not measured</span></div><div><span>Source citations</span><span>None · simulated</span></div></Panel></div></div>}
  </>;
}

function PlannedPage({eyebrow,title,description,icon,phase,features,action}) {
  return <><Header eyebrow={eyebrow} title={title} description={description} actions={<PreviewTag/>}/><Panel className="planned-panel"><div className="planned-illustration"><div className="planned-outer"><div className="planned-inner"><Icon name={icon} size={43}/></div></div><div className="planned-spark"><Icon name="Sparkles" size={20}/></div></div><div className="planned-copy"><Pill tone="violet">Coming in {phase}</Pill><h2>Foundation ready. Backend coming next.</h2><p>This screen is a real part of the workspace navigation. The connected feature has not been built, so there are no fabricated records or controls that pretend to work.</p></div>
      <div className="planned-features">{features.map(f=><div key={f}><Icon name="Check" size={16}/>{f}</div>)}</div>{action&&action}</Panel></>;
}

const SNIPPETS={
  curl:["# ILLUSTRATIVE — endpoint is not deployed","curl -X POST https://YOUR-AGENTNEXUS-HOST/v1/agents/AGENT_ID/query \\","  -H 'Authorization: Bearer YOUR_PLATFORM_API_KEY' \\","  -H 'Content-Type: application/json' \\","  -d '{\"message\":\"Hello\"}'"].join("\n"),
  javascript:["// ILLUSTRATIVE — endpoint is not deployed","const response = await fetch(","  'https://YOUR-AGENTNEXUS-HOST/v1/agents/AGENT_ID/query',","  {","    method: 'POST',","    headers: {","      'Authorization': 'Bearer YOUR_PLATFORM_API_KEY',","      'Content-Type': 'application/json'","    },","    body: JSON.stringify({ message: 'Hello' })","  }",");"].join("\n"),
  python:["# ILLUSTRATIVE — endpoint is not deployed","import requests","response = requests.post(","    'https://YOUR-AGENTNEXUS-HOST/v1/agents/AGENT_ID/query',","    headers={'Authorization': 'Bearer YOUR_PLATFORM_API_KEY'},","    json={'message': 'Hello'},","    timeout=30",")"].join("\n"),
  html:["<!-- ILLUSTRATIVE — widget.js is not deployed -->",'<script src="https://YOUR-AGENTNEXUS-HOST/widget.js"','  data-agent-id="PUBLIC_AGENT_ID" defer></script>'].join("\n")
};
function Integrations() {
  const [selected,setSelected]=React.useState("curl");
  return <><Header eyebrow="BUILD & CONNECT / INTEGRATIONS" title="Integration Centre" description="Explore future API and embed contracts. These examples cannot run until the backend is deployed." actions={<Pill tone="amber">Examples only · not live</Pill>}/>
    <div className="integration-layout"><Panel className="integration-main"><SectionHeading title="Integration quickstart" note="Code examples for future API clients and website embedding."/><div className="editor-banner"><Icon name="TriangleAlert" size={17}/><span>These are illustrative snippets with placeholder hosts and credentials. They do not call an existing AgentNexus API.</span></div>
      <div className="code-tabs">{[["curl","REST / cURL"],["javascript","JavaScript"],["python","Python"],["html","HTML widget"]].map(([id,label])=><button key={id} className={selected===id?"active":""} onClick={()=>setSelected(id)}>{label}</button>)}</div>
      <div className="code-card"><div className="code-head"><span><Icon name="Code2" size={16}/>{selected==="html"?"index.html":selected==="python"?"example.py":selected==="javascript"?"example.js":"terminal.sh"}</span><CopyButton text={SNIPPETS[selected]}/></div><pre><code>{SNIPPETS[selected]}</code></pre></div>
      <div className="integration-note"><Icon name="Info" size={17}/> A real platform API key is not available until Phase 2. Never put secret API keys in public embed snippets.</div></Panel>
      <div className="integration-side"><Panel><div className="side-illustration"><Icon name="ShieldCheck" size={24}/></div><h3>Authentication design</h3><p>Server-to-server REST requests will use a revocable platform key. Browser widgets will require restricted sessions rather than exposing credentials.</p><Pill tone="amber">Phase 2–3</Pill></Panel>
      <Panel><div className="side-illustration"><Icon name="Webhook" size={24}/></div><h3>Webhooks & events</h3><p>Signed webhook delivery, retries, and event documentation are planned for future releases.</p><Pill>Planned</Pill></Panel></div></div>
  </>;
}

function Providers() {
  return <><Header eyebrow="BUILD & CONNECT / PROVIDERS" title="Provider Settings" description="Future Bring Your Own Key connections will be secured on the server, never in browser local storage." actions={<Pill tone="amber">Connections unavailable</Pill>}/>
    <div className="local-note"><Icon name="ShieldAlert" size={17}/> Do not enter or paste provider secrets into this frontend. A secure credential vault is not implemented.</div>
    <div className="provider-grid">{PROVIDERS.map((p,i)=><Panel className="provider-card" key={p.id}><div className="provider-logo">{p.name.slice(0,1)}</div><div><h3>{p.name}</h3><p>{p.detail}</p></div><Pill>Not connected</Pill><div className="provider-line"/><span className="provider-caption"><Icon name="Lock" size={16}/> Secure connection & credential validation · Phase 2</span><Button variant="outline" disabled icon="Plus">Connect later</Button></Panel>)}</div>
  </>;
}
function ApiKeys() {
  return <><Header eyebrow="BUILD & CONNECT / API ACCESS" title="API Keys" description="Platform API keys will unlock authenticated execution once the backend is online." actions={<PreviewTag/>}/>
    <Panel className="api-access-panel"><div className="access-icon"><Icon name="KeyRound" size={30}/></div><h2>No API keys created</h2><p>API key generation, hashing, rotation, scopes and revocation are Phase 2 features. No fake keys are displayed and no secrets are accepted by this frontend.</p><Button disabled icon="Plus">Generate key · Phase 2</Button></Panel>
  </>;
}
function Settings({settings,onSave}) {
  const [name,setName]=React.useState(settings.name),[error,setError]=React.useState("");
  return <><Header eyebrow="GENERAL / PREFERENCES" title="Workspace Settings" description="Customize local workspace display preferences. Multi-user settings are not yet available."/>
    <Panel className="settings-panel"><SectionHeading title="General settings" note="Saved only in your current browser."/><form onSubmit={e=>{e.preventDefault();if(!name.trim()){setError("Workspace name is required.");return;}onSave({name:name.trim()});setError("");}}>
      <label className="field"><span className="field-label">Workspace name</span><input className="control" maxLength="40" value={name} onChange={e=>{setName(e.target.value);setError("");}} />{error&&<span className="field-error" role="alert">{error}</span>}</label>
      <div className="setting-info"><Icon name="Info" size={17}/> This does not create an organization, account or tenant. Changes affect only the name shown in this browser.</div>
      <button className="btn btn-primary" type="submit"><Icon name="Save" size={16}/>Save local settings</button></form></Panel>
    <Panel className="settings-panel"><SectionHeading title="Data & privacy" note="Your drafts are stored locally; they are not synchronized."/><p className="settings-text">Local drafts may be lost if browser storage is cleared or you change devices. Never use them to store passwords, API keys or sensitive customer documents.</p></Panel>
  </>;
}

export default function App(){return configured?<ConnectedWorkspace/>:<LocalPreview/>;}
function LocalPreview() {
  const [page,setPageState]=React.useState(getHashPage);
  const [drafts,setDrafts]=React.useState(()=>readDrafts());
  const [settings,setSettings]=React.useState(()=>readSettings());
  const [selectedId,setSelectedId]=React.useState(null);
  const [newType,setNewType]=React.useState("website");
  const [catalogueSearch,setCatalogueSearch]=React.useState("");
  const [toast,setToast]=React.useState("");
  React.useEffect(()=>{
    const onHash=()=>setPageState(getHashPage());
    window.addEventListener("hashchange",onHash);
    return ()=>window.removeEventListener("hashchange",onHash);
  },[]);
  React.useEffect(()=>{if(!toast)return;const timer=window.setTimeout(()=>setToast(""),3300);return()=>window.clearTimeout(timer);},[toast]);
  function setPage(next){setPageState(next);window.location.hash="/"+next;}
  function create(type){setNewType(type||"website");setSelectedId(null);setPage("configure");}
  function edit(id){setSelectedId(id);setPage("configure");}
  function save(fields){
    const now=new Date().toISOString();
    const next=selectedId?drafts.map(d=>d.id===selectedId?{...d,...fields,updatedAt:now,status:"draft"}:d)
      : [...drafts,makeDraft(fields,now)];
    try{persistDrafts(next);setDrafts(next);setToast(selectedId?"Draft updated locally":"Agent draft created locally");setSelectedId(null);setPage("agents");}
    catch{setToast("Unable to save: browser storage is full or unavailable.");}
  }
  function remove(id){
    const next=drafts.filter(d=>d.id!==id);
    try{persistDrafts(next);setDrafts(next);setToast("Local draft deleted");}
    catch{setToast("Unable to delete: browser storage unavailable.");}
  }
  function saveSettings(next){
    try{persistSettings(next);setSettings(next);setToast("Workspace name updated locally");}
    catch{setToast("Could not save preferences.");}
  }
  let content;
  switch(page) {
    case "dashboard": content=<Dashboard drafts={drafts} onCreate={create} setPage={setPage} workspaceName={settings.name}/>;break;
    case "catalogue": content=<Catalogue onCreate={create} search={catalogueSearch} setSearch={setCatalogueSearch}/>;break;
    case "agents": content=<MyAgents drafts={drafts} onCreate={create} onEdit={edit} onDelete={remove}/>;break;
    case "configure": content=<AgentEditor key={selectedId||"new-"+newType} draft={drafts.find(d=>d.id===selectedId)} newType={newType} onSave={save} onCancel={()=>setPage("agents")}/>;break;
    case "playground": content=<Playground drafts={drafts} onCreate={create}/>;break;
    case "knowledge": content=<PlannedPage eyebrow="BUILD & CONNECT / CONTENT" title="Knowledge Sources" icon="BookOpen" phase="Phase 3–4" description="Connect approved websites, documents and text to agent-specific retrieval." features={["Authorized website indexing and refresh","PDF / Word document processing","Metadata and citation-backed retrieval"]}/>;break;
    case "integrations": content=<Integrations/>;break;
    case "keys": content=<ApiKeys/>;break;
    case "providers": content=<Providers/>;break;
    case "logs": content=<PlannedPage eyebrow="OBSERVE / EXECUTIONS" title="Execution Logs" icon="ScrollText" phase="Phase 2" description="Trace real executions, errors and audit activity once the engine is deployed." features={["Request IDs and execution status","Sanitized diagnostics and error details","Workspace-scoped audit events"]}/>;break;
    case "analytics": content=<PlannedPage eyebrow="OBSERVE / METRICS" title="Usage Analytics" icon="ChartColumnIncreasing" phase="Phase 2" description="Monitor actual usage, latency and provider consumption when metering is connected." features={["Actual request and token counts","Error rates and performance trends","Provider-specific usage insights"]}/>;break;
    case "admin": content=<AdminPanel/>;break;
    case "settings": content=<Settings settings={settings} onSave={saveSettings}/>;break;
    default: content=null;
  }
  return <Shell page={page} setPage={setPage} workspaceName={settings.name} searchQuery={catalogueSearch} setSearchQuery={setCatalogueSearch}>
    {content}{toast&&<div className="toast" role="status"><Icon name="Info" size={17}/>{toast}<button aria-label="Dismiss notification" onClick={()=>setToast("")}><Icon name="X" size={15}/></button></div>}
  </Shell>;
}
