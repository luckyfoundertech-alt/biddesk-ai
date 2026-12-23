const features = [
 ["All-India discovery","GeM, CPPP and State Government tender coverage in one workspace."],
 ["AI eligibility review","Extract turnover, experience, EMD, ATC and mandatory requirements with evidence."],
 ["Document readiness","Organize business documents and track expiry dates before bid deadlines."],
 ["BOQ & bid preparation","Calculate costs and margins, map compliance and prepare a reviewable bid pack."],
 ["Team workspaces","Manage multiple companies, members, roles and bid responsibilities."],
 ["Deadline intelligence","Track closing dates, corrigenda and tasks from a single dashboard."]
];
export default function Home(){
 return <main className="shell">
  <header className="top"><div className="brand">◈ BidDesk AI</div><span className="pill">EARLY ACCESS FOUNDATION</span></header>
  <section className="hero"><span className="pill">TENDER INTELLIGENCE FOR INDIA</span><h1>Find the right tenders. Prepare stronger bids.</h1><p className="muted">One workspace for GeM, CPPP and State Government opportunities — from discovery and eligibility checks to documents, BOQ and bid readiness.</p><div className="row"><a className="btn" href="#features">Explore platform</a><span className="muted">Human-reviewed. Seller-controlled submission.</span></div></section>
  <section className="grid">{[["3","Tender source groups"],["All India","Geographic coverage"],["Multi-company","Workspace model"]].map(([n,l])=><div className="card" key={l}><div className="stat">{n}</div><div className="muted">{l}</div></div>)}</section>
  <section className="section" id="features"><h2>Everything around your next bid</h2><div className="grid">{features.map(([t,d])=><article className="card" key={t}><h3>{t}</h3><p className="muted">{d}</p></article>)}</div></section>
  <section className="card"><h2>Built for serious tender teams</h2><p className="muted">Start with your business profile, discover relevant opportunities, review tender requirements and prepare your documents. The authorized seller completes final submission on the official procurement portal.</p><p className="muted">Tender feeds, sign-in, billing and AI analysis are not activated in this foundation build.</p></section>
  <footer className="section muted">© {new Date().getFullYear()} BidDesk AI · Independent tender preparation software. Not affiliated with GeM or any government portal.</footer>
 </main>;
}
