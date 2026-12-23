const features = [
 ["All-India tender workspace","Keep your company profiles, opportunities and bid preparation in one private owner account."],
 ["AI eligibility review","Extract turnover, experience, EMD, ATC and mandatory requirements with evidence."],
 ["Private document vault","Upload PDF/DOCX records, extract text and track business-document readiness."],
 ["BOQ & bid preparation","Calculate costs and margins, map compliance and prepare a reviewable bid pack."],
 ["Evidence-backed history","Review prior AI analyses, source evidence and token/cost usage."],
 ["Deadline intelligence","Track closing dates, corrigenda and tasks from a single dashboard."]
];
export default function Home(){
 return <main className="shell">
  <header className="top"><div className="brand">◈ BidDesk AI</div><div className="row"><span className="pill">SINGLE-OWNER EDITION</span><a className="btn" href="/login">Sign in</a></div></header>
  <section className="hero"><span className="pill">TENDER INTELLIGENCE FOR INDIA</span><h1>Find the right tenders. Prepare stronger bids.</h1><p className="muted">A private command centre for GeM, CPPP and State Government opportunities — from discovery and eligibility checks to documents, BOQ and bid readiness.</p><div className="row"><a className="btn" href="/login">Open owner workspace</a><span className="muted">Human-reviewed. Seller-controlled submission.</span></div></section>
  <section className="grid">{[["3","Tender source groups"],["All India","Geographic scope"],["1 owner","Private account model"]].map(([n,l])=><div className="card" key={l}><div className="stat">{n}</div><div className="muted">{l}</div></div>)}</section>
  <section className="section" id="features"><h2>Everything around your next bid</h2><div className="grid">{features.map(([t,d])=><article className="card" key={t}><h3>{t}</h3><p className="muted">{d}</p></article>)}</div></section>
  <section className="card"><h2>Built for independent bidders and business owners</h2><p className="muted">Maintain multiple companies under one owner login, discover relevant opportunities, review tender requirements and prepare your documents. You complete final submission on the official procurement portal.</p><p className="muted">Live portal feeds and production billing are not active until authorized access and provider accounts are configured.</p></section>
  <footer className="section muted">© {new Date().getFullYear()} BidDesk AI · Independent tender preparation software. Not affiliated with GeM or any government portal.</footer>
 </main>;
}
