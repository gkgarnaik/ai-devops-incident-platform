import React from 'react';
export const date=s=>s?new Date(s).toLocaleString():'—';
export const pretty=s=>String(s||'').replaceAll('_',' ');
export const Status=({value})=><span className={'status '+String(value).toLowerCase()}>{pretty(value)}</span>;
export function Empty({children}){return <div className="empty">{children}</div>}
export function Panel({title,subtitle,action,children}){return <section className="panel"><div className="panel-head"><div><h2>{title}</h2>{subtitle&&<p>{subtitle}</p>}</div>{action}</div>{children}</section>}
export function Stat({label,value,note}){return <div className="stat"><span>{label}</span><strong>{value}</strong><small>{note}</small></div>}
export function Field({label,children}){return <label className="field"><span>{label}</span>{children}</label>}
export function Audit({items=[]}){return <Panel title="Audit trail" subtitle="Latest workspace events"><div className="table-wrap"><table><thead><tr><th>Time</th><th>Actor</th><th>Event</th><th>Detail</th></tr></thead><tbody>{items.map((x,i)=><tr key={i}><td>{date(x.time)}</td><td>{x.actor}</td><td>{pretty(x.action)}</td><td>{x.detail}</td></tr>)}</tbody></table></div>{!items.length&&<Empty>No events yet.</Empty>}</Panel>}
