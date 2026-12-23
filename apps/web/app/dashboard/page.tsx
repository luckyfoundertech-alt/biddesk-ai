"use client";
import { useEffect,useState } from "react";
type Workspace={id:string;kind:string;name:string;role:string};
export default function Dashboard(){
 const [items,setItems]=useState<Workspace[]>([]);const [error,setError]=useState("");const [loading,setLoading]=useState(true);
 useEffect(()=>{const token=sessionStorage.getItem("biddesk_access_token");if(!token){window.location.href="/login";return;}
 const base=process.env.NEXT_PUBLIC_API_URL||"http://localhost:8000";
 fetch(base+"/v1/workspaces",{headers:{Authorization:"Bearer "+token}}).then(async r=>{if(!r.ok)throw new Error("Session expired or API unavailable");return r.json()}).then(d=>setItems(d.items||[])).catch(e=>setError(e.message)).finally(()=>setLoading(false));
 },[]);
 return <main className="shell"><header className="top"><a href="/" className="brand">◈ BidDesk AI</a><button onClick={()=>{sessionStorage.removeItem("biddesk_access_token");window.location.href="/login"}}>Sign out</button></header><h1>Workspace dashboard</h1><p className="muted">Your personal and company workspaces.</p>{loading?<p>Loading…</p>:error?<p role="alert">{error}</p>:<div className="grid">{items.map(w=><article className="card" key={w.id}><span className="pill">{w.role}</span><h3>{w.name}</h3><p className="muted">{w.kind==="company"?"Company workspace":"Personal workspace"}</p></article>)}</div>}<section className="card"><h2>Tender intelligence</h2><p className="muted">Live tender discovery becomes available when authorized source connectors are configured and real tender records are ingested.</p><a className="btn" href="/login">Account settings</a></section></main>
}
