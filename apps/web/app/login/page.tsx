"use client";
import { FormEvent, useState } from "react";
export default function LoginPage(){
 const [mode,setMode]=useState<"login"|"register">("login");
 const [email,setEmail]=useState(""); const [password,setPassword]=useState(""); const [name,setName]=useState(""); const [message,setMessage]=useState(""); const [busy,setBusy]=useState(false);
 async function submit(e:FormEvent){e.preventDefault();setBusy(true);setMessage("");try{
  const base=process.env.NEXT_PUBLIC_API_URL||"http://localhost:8000";
  const response=await fetch(base+"/v1/auth/"+mode,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(mode==="login"?{email,password}:{email,password,full_name:name})});
  const data=await response.json(); if(!response.ok)throw new Error(data.detail||"Request failed");
  sessionStorage.setItem("biddesk_access_token",data.access_token); window.location.href="/dashboard";
 }catch(err){setMessage(err instanceof Error?err.message:"Unable to connect to API");}finally{setBusy(false)}}
 return <main className="shell" style={{maxWidth:520}}><a href="/" className="brand">◈ BidDesk AI</a><section className="card" style={{marginTop:48}}><h1>{mode==="login"?"Welcome back":"Create your workspace"}</h1><p className="muted">Secure account access for your tender workspace.</p><form onSubmit={submit} style={{display:"grid",gap:14}}>
 {mode==="register"&&<label>Full name<input required minLength={2} value={name} onChange={e=>setName(e.target.value)} /></label>}
 <label>Email<input required type="email" value={email} onChange={e=>setEmail(e.target.value)} /></label>
 <label>Password<input required minLength={10} type="password" value={password} onChange={e=>setPassword(e.target.value)} /></label>
 <button className="btn" disabled={busy}>{busy?"Please wait…":mode==="login"?"Sign in":"Create account"}</button>
 </form>{message&&<p role="alert" style={{color:"#b42318"}}>{message}</p>}<p className="muted">{mode==="login"?"New to BidDesk AI?":"Already registered?"} <button type="button" onClick={()=>setMode(mode==="login"?"register":"login")} style={{border:0,background:"none",color:"#2457b8",fontWeight:700,cursor:"pointer"}}>{mode==="login"?"Create account":"Sign in"}</button></p></section></main>
}
