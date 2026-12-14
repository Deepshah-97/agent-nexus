import React from "react";
import { NAV_GROUPS } from "../data/catalog.js";
import { Icon, Pill } from "./Primitives.jsx";

export default function Shell({ page, setPage, workspaceName, searchQuery, setSearchQuery, children, connected=false, showAdmin=true, onLogout }) {
  const [mobileOpen, setMobileOpen] = React.useState(false);
  
  function navigate(next) { setPage(next); setMobileOpen(false); }
  return <div className="app-shell">
    {mobileOpen && <button className="nav-scrim" aria-label="Close navigation" onClick={() => setMobileOpen(false)} />}
    <aside className={"sidebar " + (mobileOpen ? "sidebar-open" : "")}>
      <button className="brand" onClick={() => navigate("dashboard")} aria-label="AgentNexus home">
        <span className="brand-mark"><Icon name="Orbit" size={25} strokeWidth={2.3} /></span>
        <span className="brand-text"><strong>agent<span>nexus</span></strong><small>DEVELOPER PLATFORM</small></span>
      </button>
      <div className="workspace-switch"><span className="workspace-monogram">{workspaceName.slice(0,1).toUpperCase()}</span>
        <span className="workspace-copy"><strong>{workspaceName}</strong><small>{connected?"Server workspace":"Local workspace"}</small></span><Icon name="ChevronsUpDown" size={15} /></div>
      <nav aria-label="Main navigation" className="nav-groups">
        {NAV_GROUPS.map(group => <div className="nav-group" key={group.title}>
          <div className="nav-label">{group.title}</div>
          {group.items.filter(([id])=>id!=="admin"||showAdmin).map(([id,label,icon]) => <button key={id} className={"nav-link " + (page===id || (id==="agents" && page==="configure") ? "active" : "")}
            aria-current={page===id ? "page" : undefined} onClick={() => navigate(id)}><Icon name={icon} size={18}/><span>{label}</span>{page===id && <span className="nav-active-dot" />}</button>)}
        </div>)}
      </nav>
      <div className="sidebar-footer">
        <div className="beta-note"><span className="beta-orb"/><div><strong>{connected?"Connected workspace":"Phase 1 Preview"}</strong><small>{connected?"Authenticated session":"Frontend only · No live APIs"}</small></div></div>
        <button className="footer-help" onClick={() => navigate("integrations")}><Icon name="CircleHelp" size={16}/> Developer resources <Icon name="ArrowUpRight" size={15}/></button>
      </div>
    </aside>
    <div className="main-column">
      <header className="topbar">
        <div className="topbar-left"><button className="mobile-menu icon-btn" aria-label="Open navigation" onClick={() => setMobileOpen(true)}><Icon name="Menu" size={21}/></button>
          <span className="topbar-location"><span className="muted">Workspace</span><Icon name="ChevronRight" size={14} /><strong>{page==="configure" ? "Agent Configuration" : NAV_GROUPS.flatMap(g=>g.items).find(a=>a[0]===page)?.[1] || "Overview"}</strong></span>
        </div>
        <div className="topbar-right"><form className="global-search" onSubmit={e => {e.preventDefault(); navigate("catalogue");}}>
          <Icon name="Search" size={16}/><input value={searchQuery} onChange={e=>{setSearchQuery(e.target.value);navigate("catalogue");}} onFocus={()=>{}} placeholder="Explore agent services..." aria-label="Search services"/>
          <button type="submit" title="Search catalogue"><Icon name="ArrowRight" size={15}/></button>
        </form><Pill tone="violet">{connected?"Connected":"Preview"}</Pill>{connected?<button className="btn btn-outline" onClick={onLogout}>Sign out</button>:<span className="profile-avatar" title="Local user">D</span>}</div>
      </header>
      <main className="main-content">{children}</main>
      <footer className="main-footer"><span>© 2026 AgentNexus · Build once. Integrate anywhere.</span><span>{connected?"Server-backed workspace":"Frontend preview • Data stored in this browser"}</span></footer>
    </div>
  </div>;
}
