import React from "react";
import {SERVICES} from "../data/catalog.js";
import {Header,Panel,Button,Field,Pill} from "./Primitives.jsx";
const api=(import.meta.env.VITE_API_URL||"").replace(/\/$/,"");
const initial={enabled:false,provider:"groq",model:"",alternatives:[],rpm:5,daily:50,max_tokens:512,temperature:.2,timeout:20,concurrent:1,instructions:""};
const numbers=[["rpm","Requests per minute",1,60],["daily","Requests per rolling day",1,1000],["max_tokens","Maximum output tokens",1,4096],["temperature","Temperature",0,1,.1],["timeout","Timeout (seconds)",5,60],["concurrent","Concurrent requests",1,3]];
export default function AdminPanel(){
  const [token,setToken]=React.useState(""),[rows,setRows]=React.useState([]),[selected,setSelected]=React.useState("website"),[draft,setDraft]=React.useState(initial),[version,setVersion]=React.useState(0),[message,setMessage]=React.useState(""),[busy,setBusy]=React.useState(false),[audit,setAudit]=React.useState([]);
  const connected=rows.length>0;
  async function request(path,options={}){
    const r=await fetch(api+path,{...options,headers:{"Authorization":"Bearer "+token,"Content-Type":"application/json"},cache:"no-store"});
    if(!r.ok)throw Error("Request failed ("+r.status+"). Check admin authorization or reload policy.");
    return r.json();
  }
  function choose(s,list=rows){setSelected(s);const row=list.find(r=>r.service===s);setDraft(row?row.policy:initial);setVersion(row?row.version:0);setMessage("");}
  async function load(){setBusy(true);try{const list=await request("/v1/admin/services");setRows(list);choose(selected,list);setAudit(await request("/v1/admin/audit"));}catch(e){setRows([]);setMessage(e.message);}finally{setBusy(false);}}
  async function save(e){e.preventDefault();setBusy(true);try{const row=await request("/v1/admin/services/"+selected,{method:"PUT",body:JSON.stringify({expected_version:version,policy:draft})});setRows(old=>old.map(r=>r.service===selected?row:r));setVersion(row.version);setDraft(row.policy);setMessage("Policy saved on server. Applies to subsequent executions.");setAudit(await request("/v1/admin/audit"));}catch(e){setMessage(e.message);}finally{setBusy(false);}}
  const change=(k,v)=>setDraft(old=>({...old,[k]:v}));
  return <><Header eyebrow="PLATFORM / SUPER ADMIN" title="Admin Control Center" description="Manage service policies, approved models and execution limits." actions={<Pill tone={connected?"emerald":"amber"}>{connected?"Server connected":"Locked"}</Pill>}/>
  <Panel className="settings-panel"><p>Only the configured platform administrator can read or save policies. User-owned provider keys are never shared. No automatic fallback.</p>
  {!api?<p className="editor-banner">Backend URL not configured. This route is locked until deployment and authentication setup.</p>:<Field label="Administrator session access token" hint="Temporary in-memory Supabase access token. Never enter a provider API key. Full sign-in UI is pending."><input className="control" type="password" autoComplete="off" value={token} onChange={e=>{setToken(e.target.value);setRows([]);setAudit([]);setDraft(initial);setMessage("");}}/></Field>}
  <Button disabled={!api||!token||busy} onClick={load}>Verify administrator session</Button>{connected&&<Button variant="outline" onClick={()=>{setToken("");setRows([]);setAudit([]);setDraft(initial);setMessage("");}}>Lock panel</Button>}</Panel>
  {connected&&<><Panel className="settings-panel"><Field label="Service"><select className="control" value={selected} onChange={e=>choose(e.target.value)}>{SERVICES.map(s=><option key={s.id} value={s.id}>{s.name}</option>)}</select></Field><form onSubmit={save}>
  <Field label="Enable service"><input type="checkbox" checked={draft.enabled} onChange={e=>change("enabled",e.target.checked)}/></Field>
  <Field label="Default provider"><select className="control" value={draft.provider} onChange={e=>{change("provider",e.target.value);change("model","");}}><option value="groq">Groq</option><option value="gemini">Gemini (adapter pending)</option><option value="openai">OpenAI (adapter pending)</option></select></Field>
  <Field label="Default model ID"><input className="control" value={draft.model} onChange={e=>change("model",e.target.value)} required={draft.enabled}/></Field>
  <div className="admin-fields">{numbers.map(([k,label,min,max,step])=><Field key={k} label={label}><input className="control" type="number" min={min} max={max} step={step||1} required value={draft[k]} onChange={e=>change(k,Number(e.target.value))}/></Field>)}</div>
  <Field label="Service instructions"><textarea className="control" rows={5} value={draft.instructions} onChange={e=>change("instructions",e.target.value)}/></Field>
  <h3>Approved alternatives</h3>{draft.alternatives.map((a,i)=><div className="admin-fields" key={i}><select aria-label={"Alternative provider "+(i+1)} className="control" value={a.provider} onChange={e=>change("alternatives",draft.alternatives.map((x,j)=>i===j?{...x,provider:e.target.value}:x))}>{["groq","gemini","openai"].map(p=><option key={p}>{p}</option>)}</select><input aria-label={"Alternative model "+(i+1)} className="control" required value={a.model} onChange={e=>change("alternatives",draft.alternatives.map((x,j)=>i===j?{...x,model:e.target.value}:x))}/><Button variant="outline" onClick={()=>change("alternatives",draft.alternatives.filter((_,j)=>j!==i))}>Remove</Button></div>)}
  <Button variant="outline" disabled={draft.alternatives.length>=20} onClick={()=>change("alternatives",[...draft.alternatives,{provider:"groq",model:""}])}>Add approved model</Button>
  <p>Policy revision {version} · BYOK only · No fallback</p><Button type="submit" disabled={busy} icon="Save">Save service policy</Button></form></Panel>
  <Panel className="settings-panel"><h2>Policy audit history</h2>{audit.length?audit.map((a,i)=><p key={i}>{a.service} · revision {a.version} · {new Date(a.created_at).toLocaleString()}</p>):<p>No changes recorded.</p>}</Panel></>}
  {message&&<p role="status">{message}</p>}</>;
}
