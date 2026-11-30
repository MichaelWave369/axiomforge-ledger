import React, {useState} from 'react';
import registry from './frontier.json';
import provenance from './provenance.json';
import './frontier.css';

export default function Frontier() {
  const [query,setQuery] = useState('');
  const [category,setCategory] = useState('All');
  const groups = [...new Set(registry.problems.map(p=>p.category))].sort();
  const needle = query.trim().toLowerCase();
  const matches = registry.problems.filter(p=>(category==='All'||p.category===category) &&
    [p.title,p.id,p.question,p.category,p.record_type].some(s=>s.toLowerCase().includes(needle)));
  return <main className="content frontier">
    <div className="sectionline"><span>04 / MATHEMATICAL FRONTIER</span><span>R0.2 / SOURCE PROVENANCE</span></div>
    <section className="methodhero">
      <p className="eyebrow">CARTOGRAPHY BEFORE CONCLUSIONS</p>
      <h2>Map the questions. Keep the evidence honest.</h2>
      <p>Research inventory dated {registry.snapshot_date}. Not a live status tracker, proof checker, cryptographic audit or claim of mathematical acceptance.</p>
    </section>
    <div className="stats"><div><small>REGISTERED TOPICS</small><strong>{registry.problems.length}</strong></div><div><small>RESEARCH DOMAINS</small><strong>{groups.length}</strong></div><div><small>ADJUDICATED HERE</small><strong>0</strong></div></div>
    <p className="muted">{provenance.sources.length} reviewed page records across {new Set(provenance.sources.map(s=>s.problem_id)).size} topics. No preserved source bytes or proof adjudications in this release.</p>
    <div className="panel frontierfilters">
      <label>Search topics<input className="field" value={query} onChange={e=>setQuery(e.target.value)} placeholder="e.g. Riemann, SHA-3, complexity"/></label>
      <label>Domain<select className="field" value={category} onChange={e=>setCategory(e.target.value)}>{['All',...groups].map(g=><option key={g}>{g}</option>)}</select></label>
    </div>
    <div className="sectionline space" aria-live="polite"><span>TOPIC DOSSIERS</span><span>{matches.length} MATCHES</span></div>
    <div className="frontiergrid">{matches.map(p=><article className="panel frontieritem" key={p.id}>
      <div className="panelhead"><span>{p.category}</span><small>{p.record_type.replaceAll('_',' ')}</small></div>
      <h3>{p.title}</h3><span className="status">NOT REVIEWED HERE</span>
      <p>{p.question}</p>
      <details><summary>Reviewed source records ({provenance.sources.filter(s=>s.problem_id===p.id).length})</summary>
        {provenance.sources.filter(s=>s.problem_id===p.id).map(s=><section key={s.id} className="frontiersource">
          <h4><a href={s.url} target="_blank" rel="noreferrer">{s.title}</a></h4>
          <p className="muted">{s.publisher} · {s.kind.replaceAll('_',' ')} · Version: {s.version_date||'Exact day not recorded'} · Reviewed: {s.reviewed_on}</p>
          <p>{s.observation}</p><p className="muted">Locator: {s.citation_locator}</p>
          <p className="warning">{s.limitation} Artifact not captured.</p>
        </section>)}
        {!provenance.sources.some(s=>s.problem_id===p.id)&&<p className="muted">No reviewed source records here yet.</p>}
      </details>
      <details><summary>Scope and reference leads</summary><p className="warning">{p.boundary}</p>
        <p className="muted">Reference leads only; not verified proof evidence.</p>
        {p.reference_leads.length ? <ul>{p.reference_leads.map((url,i)=><li key={url}><a href={url} target="_blank" rel="noreferrer">Reference {i+1}: {new URL(url).hostname}</a></li>)}</ul> : <p className="muted">Primary-source review pending.</p>}
      </details>
    </article>)}</div>
    {!matches.length&&<p className="muted">No topics match these filters.</p>}
    <p className="warning">A registered question is not a solved problem, and a registered cryptographic primitive is not a broken primitive. The existing proof backend is unchanged.</p>
  </main>;
}
