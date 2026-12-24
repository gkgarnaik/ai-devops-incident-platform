import React,{useEffect,useState,useCallback} from 'react';
import {createRoot} from 'react-dom/client';
import Project,{config} from './Project.jsx';
import './style.css';

import {Field, Audit} from './ui.jsx';
async function request(path,token,body){
  const res=await fetch(path,{method:body===undefined?'GET':'POST',headers:{...(token?{Authorization:'Bearer '+token}:{}),...(body===undefined?{}:{'Content-Type':'application/json'})},...(body===undefined?{}:{body:JSON.stringify(body)})});
  const data=await res.json();if(!res.ok){const e=new Error(data.error||'Request failed');e.status=res.status;throw e;}return data;
}
function App(){
  const [token,setToken]=useState(()=>sessionStorage.getItem(config.key)||'');
  const [user,setUser]=useState(null),[state,setState]=useState(null),[mode,setMode]=useState('demo'),[page,setPage]=useState(config.pages[0]),[error,setError]=useState(''),[busy,setBusy]=useState(false);
  const [username,setUsername]=useState('admin'),[password,setPassword]=useState('');
  const clear=useCallback(()=>{sessionStorage.removeItem(config.key);setToken('');setUser(null);setState(null)},[]);
  const refresh=useCallback(async()=>{
    if(!token)return;
    try{const s=await request('/api/state',token);setState(s.data);setMode(s.aiMode);}
    catch(e){if(e.status===401)clear();else setError(e.message);}
  },[token,clear]);
  useEffect(()=>{if(!token)return;request('/api/session',token).then(setUser).catch(e=>{setError(e.message);clear()});refresh();const id=setInterval(refresh,2500);return()=>clearInterval(id);},[token,refresh,clear]);
  const call=async(path,body)=>{setBusy(true);setError('');try{const result=await request(path,token,body);await refresh();return result;}catch(e){setError(e.message);if(e.status===401)clear();return null;}finally{setBusy(false)}};
  async function login(e){e.preventDefault();setBusy(true);setError('');try{const s=await request('/api/login','',{username,password});sessionStorage.setItem(config.key,s.token);setToken(s.token);setUser(s);setPassword('');}catch(e){setError(e.message)}finally{setBusy(false)}}
  async function logout(){try{await request('/api/logout',token,{})}catch{}clear()}
  if(!token)return <main className="login"><div className="login-brand"><div className="brand-icon">{config.mark}</div><h1>{config.name}</h1><p>{config.description}</p><div className="login-art"><div className="orb a"/><div className="orb b"/><div className="orb c"/><div className="orbit"/><div className="art-label">{config.tagline}</div></div></div><form className="login-form panel" onSubmit={login}><small className="eyebrow">WORKSPACE ACCESS</small><h1>Sign in</h1><p>Use your workspace credentials to continue.</p><Field label="Username"><input value={username} onChange={e=>setUsername(e.target.value)} required/></Field><Field label="Password"><input type="password" value={password} onChange={e=>setPassword(e.target.value)} required/></Field>{error&&<div className="error">{error}</div>}<button disabled={busy} className="primary">{busy?'Signing in…':'Sign in'}</button><div className="demo-hint">Local demo accounts: admin / demo-admin-2026 or viewer / demo-viewer-2026. Change these credentials before deployment.</div></form></main>;
  if(!state||!user)return <div className="loading">Loading workspace… <button onClick={clear}>Sign out</button>{error&&<p>{error}</p>}</div>;
  return <div className="app-shell"><aside className="sidebar"><div className="brand"><div className="brand-icon">{config.mark}</div><div><strong>{config.name}</strong><small>{config.subtitle}</small></div></div><div className="nav-label">WORKSPACE</div><nav>{[...config.pages,'Audit trail'].map((p,i)=><button key={p} className={page===p?'nav active':'nav'} onClick={()=>setPage(p)}><span className="nav-icon">{['◈','▤','⟲','▥','≡','◇'][i%6]}</span>{p}</button>)}</nav><div className="sidebar-bottom"><div className="connection"><i className="dot"/>{mode==='gemini'?'Gemini connected':'Local demo mode'}</div><small>{user.role==='viewer'?'Read-only viewer':'Administrator'}</small><button className="nav" onClick={logout}>↪ Sign out</button></div></aside><main className="main"><header className="topbar"><div><div className="eyebrow">{config.subtitle}</div><h1>{page}</h1></div><div className="header-right"><span className="mode">{mode==='gemini'?'Live Gemini':'Deterministic demo'}</span><div className="avatar">{user.name.slice(0,1).toUpperCase()}</div></div></header>{error&&<div className="error dismiss" role="alert">{error}<button onClick={()=>setError('')}>Dismiss</button></div>}{user.role==='viewer'&&<div className="notice">Read-only session: creation, analysis and approval actions are disabled.</div>}{page==='Audit trail'?<Audit items={state.audit}/>:<Project state={state} page={page} call={call} busy={busy} admin={user.role==='admin'} mode={mode}/>}</main></div>;
}
createRoot(document.getElementById('root')).render(<App/>);
