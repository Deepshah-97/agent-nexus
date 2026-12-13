import React from "react";
import { Activity, AlertCircle, ArrowLeft, ArrowRight, ArrowUp, ArrowUpRight, AudioLines, Blocks, BookOpen, Bot, Boxes, Braces, Cable, ChartColumnIncreasing, ChartNoAxesColumnIncreasing, Check, CheckCircle2, ChevronDown, ChevronRight, ChevronsUpDown, Circle, CircleHelp, Clock3, Code2, Compass, Copy, Eye, FilePenLine, FileScan, FlaskConical, Globe2, HardDrive, Inbox, Info, KeyRound, Laptop, LayoutDashboard, Lightbulb, Lock, LockKeyhole, Mail, Menu, MessageCircle, MessagesSquare, Mic, Orbit, PanelLeft, PanelRight, Pencil, PhoneCall, Plus, RotateCcw, Save, ScrollText, Search, SearchX, Send, Server, Settings2, Shield, ShieldAlert, ShieldCheck, SlidersHorizontal, Smartphone, Sparkles, Trash2, TriangleAlert, UserRound, Webhook, Workflow, X } from "lucide-react";
const ICONS = { Activity, AlertCircle, ArrowLeft, ArrowRight, ArrowUp, ArrowUpRight, AudioLines, Blocks, BookOpen, Bot, Boxes, Braces, Cable, ChartColumnIncreasing, ChartNoAxesColumnIncreasing, Check, CheckCircle2, ChevronDown, ChevronRight, ChevronsUpDown, Circle, CircleHelp, Clock3, Code2, Compass, Copy, Eye, FilePenLine, FileScan, FlaskConical, Globe2, HardDrive, Inbox, Info, KeyRound, Laptop, LayoutDashboard, Lightbulb, Lock, LockKeyhole, Mail, Menu, MessageCircle, MessagesSquare, Mic, Orbit, PanelLeft, PanelRight, Pencil, PhoneCall, Plus, RotateCcw, Save, ScrollText, Search, SearchX, Send, Server, Settings2, Shield, ShieldAlert, ShieldCheck, SlidersHorizontal, Smartphone, Sparkles, Trash2, TriangleAlert, UserRound, Webhook, Workflow, X };

export function Icon({ name, size = 18, strokeWidth = 1.8, ...props }) {
  const Element = ICONS[name] || Circle;
  return <Element size={size} strokeWidth={strokeWidth} aria-hidden="true" {...props} />;
}

export function Pill({ children, tone = "neutral", className = "" }) {
  return <span className={"pill pill-" + tone + " " + className}>{children}</span>;
}

export function Button({ children, icon, variant = "primary", className = "", ...props }) {
  return <button type="button" className={"btn btn-" + variant + " " + className} {...props}>
    {icon && <Icon name={icon} size={16} />}{children}
  </button>;
}

export function Panel({ children, className = "", ...props }) {
  return <section className={"panel " + className} {...props}>{children}</section>;
}

export function Header({ eyebrow, title, description, actions }) {
  return <div className="page-head">
    <div><span className="eyebrow">{eyebrow}</span><h1>{title}</h1>{description && <p>{description}</p>}</div>
    {actions && <div className="page-actions">{actions}</div>}
  </div>;
}

export function Empty({ icon = "Inbox", title, text, action }) {
  return <div className="empty"><div className="empty-icon"><Icon name={icon} size={26} /></div>
    <h3>{title}</h3><p>{text}</p>{action && <div className="empty-action">{action}</div>}</div>;
}

export function SectionHeading({ title, note, action }) {
  return <div className="section-heading"><div><h2>{title}</h2>{note && <p>{note}</p>}</div>{action}</div>;
}

export function CopyButton({ text, label = "Copy", className = "" }) {
  const [copied, setCopied] = React.useState(false);
  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch { setCopied(false); }
  }
  return <Button variant="outline" className={className} icon={copied ? "Check" : "Copy"} onClick={copy} aria-label={copied ? "Copied" : label}>{copied ? "Copied" : label}</Button>;
}

export function Field({ label, hint, error, children }) {
  return <label className="field"><span className="field-label">{label}</span>{children}
    {hint && <span className="field-hint">{hint}</span>}{error && <span role="alert" className="field-error">{error}</span>}</label>;
}

export function PreviewTag() {
  return <Pill tone="amber"><Icon name="LockKeyhole" size={12} /> Planned backend</Pill>;
}
