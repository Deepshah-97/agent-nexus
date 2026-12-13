import React from "react";
import { Icon } from "./Primitives.jsx";

export default function WidgetPreview({ name = "Your Assistant", welcome, accent, position = "right", compact = false }) {
  const [open, setOpen] = React.useState(true);
  const [message, setMessage] = React.useState("");
  const [sent, setSent] = React.useState([]);
  function send(e) {
    e.preventDefault();
    if (!message.trim()) return;
    setSent(s => [...s, message.trim()]); setMessage("");
  }
  return <div className={"widget-stage " + (compact ? "widget-compact" : "")} style={{ "--widget-accent": accent || "#8b5cf6" }}>
    <div className="stage-grid" />
    <div className="stage-top"><span className="stage-site-mark"><Icon name="Globe2" size={13} /> sample-website.com</span><span className="stage-dots">•••</span></div>
    <div className="stage-placeholder"><div/><div/><div/></div>
    <div className={"floating-widget " + (position==="left" ? "widget-left" : "widget-right")}>
      {open && <div className="widget-box">
        <div className="widget-header" style={{ backgroundColor: accent || "#8b5cf6" }}><span className="widget-logo"><Icon name="Sparkles" size={18}/></span><span><strong>{name || "Your Assistant"}</strong><small>Interface preview</small></span><button aria-label="Close widget preview" onClick={()=>setOpen(false)}><Icon name="X" size={17}/></button></div>
        <div className="widget-conversation"><p className="widget-bubble">{welcome || "Hi! How can I help?"}</p>{sent.map((m,i)=><React.Fragment key={i}><p className="widget-bubble widget-user-bubble">{m}</p><p className="widget-bubble">This is a visual simulation. Real AI replies require the execution backend.</p></React.Fragment>)}</div>
        <form className="widget-compose" onSubmit={send}><input aria-label="Preview chat message" value={message} onChange={e=>setMessage(e.target.value)} placeholder="Type a message..." /><button type="submit" aria-label="Send preview message" style={{backgroundColor:accent || "#8b5cf6"}}><Icon name="ArrowUp" size={16}/></button></form>
        <div className="widget-credit">Powered by AgentNexus · Simulated</div>
      </div>}
      <button aria-label={open ? "Hide widget preview" : "Open widget preview"} className="widget-fab" style={{ backgroundColor: accent || "#8b5cf6" }} onClick={()=>setOpen(!open)}><Icon name={open?"ChevronDown":"MessageCircle"} size={23}/></button>
    </div>
  </div>;
}
