import React,{useEffect,useState} from "react";
import{createRoot}from"react-dom/client";
import"./style.css";
const API=import.meta.env.VITE_API_URL||"http://localhost:8000";
function App(){
 const[health,setHealth]=useState("checking"),[networks,setNetworks]=useState([]),[campaigns,setCampaigns]=useState([]);
 const[network,setNetwork]=useState("ethereum"),[address,setAddress]=useState(""),[balance,setBalance]=useState(null),[error,setError]=useState("");
 useEffect(()=>{fetch(`${API}/health`).then(r=>r.json()).then(()=>setHealth("online")).catch(()=>setHealth("offline"));
 fetch(`${API}/api/v1/networks`).then(r=>r.json()).then(setNetworks).catch(()=>{});
 fetch(`${API}/api/v1/campaigns`).then(r=>r.json()).then(setCampaigns).catch(()=>{});},[]);
 async function lookup(e){e.preventDefault();setError("");setBalance(null);try{
 const r=await fetch(`${API}/api/v1/wallets/${network}/${encodeURIComponent(address)}/balance`),d=await r.json();
 if(!r.ok)throw Error(d.detail||"Lookup failed");setBalance(d);}catch(e){setError(e.message);}}
 return <main><header><div><div className="eyebrow">MULTICHAIN OPERATIONS</div><h1>Campaign & Wallet Console</h1>
 <p>Transparent distribution · Read-only wallet intelligence · Security research</p></div><span className={`status ${health}`}>{health}</span></header>
 <section className="grid"><article className="panel"><div className="eyebrow">NETWORK COVERAGE</div><h2>Supported ecosystems</h2>
 <div className="networks">{networks.map(n=><div className="network" key={n.id}><b>{n.name}</b><span>{n.native_asset}</span></div>)}</div></article>
 <article className="panel"><div className="eyebrow">PUBLIC CHAIN DATA</div><h2>Native balance lookup</h2><form onSubmit={lookup}>
 <label>Network<select value={network} onChange={e=>setNetwork(e.target.value)}>{networks.map(n=><option key={n.id} value={n.id}>{n.name}</option>)}</select></label>
 <label>Public wallet address<input value={address} onChange={e=>setAddress(e.target.value)} required placeholder="Enter public address"/></label><button>Read balance</button></form>
 {balance&&<div className="result"><b>{balance.formatted_balance} {balance.asset}</b><small>{balance.address}</small></div>}
 {error&&<p className="error">{error}</p>}</article></section>
 <section className="panel"><div className="eyebrow">DISTRIBUTION</div><h2>Campaigns</h2>
 {campaigns.length?<div className="campaigns">{campaigns.map(c=><div className="campaign" key={c.id}><b>{c.title}</b><span>{c.network} · {c.token_symbol}</span><small>{c.is_active?"Active":"Paused"}</small></div>)}</div>:
 <p className="muted">No campaigns created. Use POST /api/v1/campaigns; an authenticated campaign editor is a next implementation step.</p>}</section>
 <section className="notice"><b>Security boundary</b><p>Balance lookups are read-only. This console never asks for seed phrases or private keys. Claims and treasury transfers require separately reviewed contracts and explicit approval.</p></section>
 <footer>MultiChain Platform · Development scaffold · Harden before public deployment</footer></main>}
createRoot(document.getElementById("root")).render(<App/>);
