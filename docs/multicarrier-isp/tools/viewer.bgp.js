/* ---------- BGP-LU view of SAPPHIRE. Facts come from tools/bgp_lu.json ---------- */
const X = s => 'ISP1-'+s, short = id => id.replace('ISP1-','');
/* Boundary routers sit on the border between the two IGP domains they join. */
const HOME = {PE1:[430,1010],PE2:[430,1960],P1:[1010,1010],P3:[1010,1960],P5:[1440,1485],P2:[1870,1010],P4:[1870,1960],RR1:[1200,330],RR2:[1680,330],ASBR1:[2450,1010],ASBR2:[2450,1960]};
const BPOS = {};
const placeHome = () => { for (const k in HOME) BPOS[X(k)] = HOME[k].slice(); };
placeHome();
const EV = {captured:'Captured',notes:'My notes, no capture',derived:'Derived',none:'Not captured'};
const BL = { /* color, dash, width, name */
  phy:['#56687a','',3.4,'Physical links'], isis:['#0f766e','18 7',4,'IS-IS adjacencies'], ldp:['#92400e','4 9',5,'LDP sessions'],
  e1:['#be185d','20 11',5,'EDGE-1 BGP-LU'], e2:['#a16207','20 11',5,'EDGE-2 BGP-LU'], r1:['#6d28d9','2 11',6,'RR1 sessions'], r2:['#0369a1','2 11',6,'RR2 sessions'],
  ppx:['#c2410c','',7,'Prefix propagation'], mlb:['#111827','',0,'MPLS labels'], fwd:['#15803d','',11,'Data plane path'], dom:['#7fa3dc','',0,'IGP domains']
};
const BGPK = ['e1','e2','r1','r2'], GROUPK = {'EDGE-1':'e1','EDGE-2':'e2',RR1:'r1',RR2:'r2'};
const SESS = [];
for (const [g,list] of Object.entries(B.sessions)) for (const [a,b] of list) SESS.push({id:`B:${a}:${b}`,k:GROUPK[g],a:X(a),b:X(b),bgp:true});
const IGPROLE = {ACCESS:'EDGE-1',CORE:'BACKBONE',RR:'BACKBONE',EDGE:'EDGE-2'};
const igpLink = l => l.role in IGPROLE && l.a in BPOS && l.b in BPOS;
for (const l of L.filter(igpLink)){
  SESS.push({id:'I:'+l.id,k:'isis',a:l.a,b:l.b,link:l.id,inst:IGPROLE[l.role]});
  if (l.role!=='RR') SESS.push({id:'D:'+l.id,k:'ldp',a:l.a,b:l.b,link:l.id,ev:B.ldp.captured.includes(l.id)?'captured':B.ldp.notes.includes(l.id)?'notes':'none'});
}
const sess = id => SESS.find(s => s.id===id);
const bgpSess = (a,b) => SESS.find(s => s.bgp && (s.a===X(a)&&s.b===X(b) || s.a===X(b)&&s.b===X(a)));
const LU = {pfx:'ASBR1',obs:'PE1',via:'P1'};
const lay = {phy:true,dom:true,e1:true,e2:true,r1:true,r2:true,ppx:true,mlb:true,isis:false,ldp:false,fwd:false};
const luPath = () => B.prefixes[LU.pfx].seen[LU.obs].find(p => p.via===LU.via);
function setLu(o){
  Object.assign(LU,o); const seen=B.prefixes[LU.pfx].seen;
  if(!seen[LU.obs]) LU.obs=Object.keys(seen)[0];
  if(!seen[LU.obs].some(p=>p.via===LU.via)) LU.via=seen[LU.obs][0].via;
  luPanel(); render(); if(pick?.t==='sess') info();
}
const isRR = s => s.startsWith('RR');
const forwarding = () => isRR(LU.obs) && B.prefixes[LU.pfx].seen.PE1 ? null : B.prefixes[LU.pfx].fwd[LU.via];
const real = s => s==='PE' ? LU.obs : s;
/* A hop is highlighted when it lies between the origin and the selected router through the selected path. */
function onPath([step,from,to]){
  const {pfx,obs,via}=LU;
  const src=luPath().from; /* PE prefix seen from an ASBR: PE, src, RR1, via, ASBR */
  if (src) return step===1 ? to===src : step===2 ? from===src&&to==='RR1' : step===3 ? from==='RR1'&&to===via : from===via&&to===obs;
  if (!pfx.startsWith('ASBR')) return step===1 ? to===via : step===2 && from===via && to===obs;
  if (isRR(obs)) return step===1 || step===2 && to===obs;
  return step<3 || step===3 && to===via || step===4 && from===via && to===obs;
}

/* ---------- geometry ---------- */
const lerp = (a,b,k) => [a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k];
const dOf = pts => 'M'+pts.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join('L');
const linkOf = (a,b) => L.find(l => l.a===X(a)&&l.b===X(b) || l.a===X(b)&&l.b===X(a));
function shifted(pts,d){ const [a,b]=pts, n=dist(a,b)||1, o=[-(b[1]-a[1])/n*d,(b[0]-a[0])/n*d]; return pts.map(p=>[p[0]+o[0],p[1]+o[1]]); }
/* One curve per BGP session. It avoids the other routers and the curves already drawn. */
let curveKey='', CURVES={};
function curves(){
  const key=Object.values(BPOS).join('|'); if(key===curveKey) return CURVES;
  curveKey=key; CURVES={}; const done=[];
  for (const s of SESS.filter(x=>x.bgp)){
    const a=P(s.a), b=P(s.b), n=dist(a,b)||1, nx=-(b[1]-a[1])/n, ny=(b[0]-a[0])/n, others=Object.keys(BPOS).filter(id=>id!==s.a&&id!==s.b).map(P);
    let best, cost=1e18;
    for (const m of [80,-80,120,-120,175,-175,240,-240,310,-310,390,-390]){
      const o=[nx*m,ny*m], c1=lerp(a,b,.3), c2=lerp(a,b,.7), pts=[];
      for (let i=0;i<=32;i++){ const t=i/32,u=1-t; pts.push([0,1].map(k=>u*u*u*a[k]+3*u*u*t*(c1[k]+o[k])+3*u*t*t*(c2[k]+o[k])+t*t*t*b[k])); }
      let c=Math.abs(m);
      for (const q of pts) for (const w of others) if(Math.abs(q[0]-w[0])<135&&q[1]-w[1]>-70&&q[1]-w[1]<135) c+=900;
      for (let i=6;i<27;i++) for (const q of done) if(Math.abs(q[0]-pts[i][0])<22&&Math.abs(q[1]-pts[i][1])<22) c+=70;
      if(c<cost){ cost=c; best=pts; }
    }
    CURVES[s.id]=best; done.push(...best.slice(6,27));
  }
  return CURVES;
}
const curveFrom = (s,from) => s.a===X(from) ? curves()[s.id] : [...curves()[s.id]].reverse();

/* ---------- drawing ---------- */
function domainAreas(){
  const q=n=>BPOS[X(n)], box=(name,sub,x1,y1,x2,y2,fill,end)=>`<rect class="bx" data-dom="${name}" x="${x1}" y="${y1}" width="${x2-x1}" height="${y2-y1}" rx="6" fill="${fill}" stroke="#7fa3dc"/><text x="${end?x2-28:x1+28}" y="${y1+58}" font-size="42" font-weight="700" text-anchor="${end?'end':'start'}" style="fill:#1e3a8a">${name}</text><text x="${end?x2-28:x1+28}" y="${y1+96}" font-size="27" text-anchor="${end?'end':'start'}" style="fill:#1e3a8a">${sub}</text>`;
  const min=Math.min, max=Math.max, w=(...n)=>n.map(q);
  const lx=(q('P1')[0]+q('P3')[0])/2, rx=(q('P2')[0]+q('P4')[0])/2;
  const e1=w('PE1','PE2','P1','P3'), bb=w('P1','P2','P3','P4','P5','RR1','RR2');
  const ys=p=>p.map(v=>v[1]), xs=p=>p.map(v=>v[0]);
  const bTop=min(...ys(bb))-190, bBot=max(...ys(bb))+190;
  let h=box('EDGE-1','IS-IS L2 + LDP',min(...xs(e1))-240,min(...ys(e1))-260,lx,max(...ys(e1))+190,'#EFF6FF');
  h+=box('BACKBONE','IS-IS L2 + LDP',lx,bTop,rx,bBot,'#DBEAFE');
  for (const [p,a] of [['P2','ASBR1'],['P4','ASBR2']]){ const e=w(p,a); h+=box('EDGE-2',`${p} and ${a}`,rx,min(...ys(e))-260,max(...xs(e))+240,max(...ys(e))+190,'#EFF6FF',true); }
  return h;
}
function bgpLayers(rel){
  const dim=s=>rel&&(pick.t==='sess'?s.id!==pick.id:!(pick.t==='node'&&(s.a===pick.id||s.b===pick.id)))?' dim':'';
  let h=''; const f=lay.fwd&&forwarding();
  if(f) for (const seg of f.segments){ const [a,b]=seg.map(real), l=linkOf(a,b);
    h+=`<path data-fwd="${a}:${b}" d="${dOf([P(X(a)),P(X(b))])}" fill="none" stroke="${BL.fwd[0]}" stroke-width="${BL.fwd[2]}" stroke-opacity=".7"${l?'':' stroke-dasharray="26 16"'} pointer-events="none"/>`; }
  for (const s of SESS.filter(s=>lay[s.k])){
    const pts=s.bgp?curves()[s.id]:shifted([P(s.a),P(s.b)],s.k==='isis'?12:-12), [c,dash,w0]=BL[s.k], w=w0+(pick?.id===s.id?4:0), d=dOf(pts);
    h+=`<g class="ses${dim(s)}" data-sess="${s.id}"><path d="${d}" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="${w+4}"/><path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-dasharray="${dash}" stroke-linecap="round"/><path class="hitl" d="${d}"/></g>`;
  }
  if(lay.ppx) for (const x of B.prefixes[LU.pfx].hops){
    const s=bgpSess(x[1],x[2]), on=onPath(x), pts=curveFrom(s,x[1]), n=length(pts); if(!lay[s.k]) continue;
    h+=`<g data-hop="${x[1]}:${x[2]}" data-on="${+on}" opacity="${on?1:.2}" pointer-events="none"><path d="${dOf(pts)}" fill="none" stroke="${BL.ppx[0]}" stroke-width="${on?7:4}"${x[4]==='none'?' stroke-dasharray="10 9"':''}/>`;
    for (const k of [.3,.72]){ const {p,u}=along(pts,n*k); h+=`<path d="M-13 -14L15 0L-13 14Z" fill="${BL.ppx[0]}" stroke="#fff" stroke-width="2" transform="translate(${p[0].toFixed(1)} ${p[1].toFixed(1)}) rotate(${(Math.atan2(u[1],u[0])*180/Math.PI).toFixed(1)})"/>`; }
    h+='</g>';
  }
  return h;
}
/* Label values go above routers and links, where they cover the least. */
function bgpTop(){
  const boxes=Object.keys(BPOS).map(nodeBox); LABELS.forEach(b=>boxes.push([b.x-b.w/2,b.y-LH()/2,b.w,LH()]));
  const H=46, wide=t=>t.length*18+18, put=c=>{ let best,m=1e18; c.forEach((b,i)=>{ const q=boxes.reduce((s,o)=>s+hit(b,o),0)+i*30; if(q<m){ m=q; best=b; } }); boxes.push(best); return best; };
  const tag=(b,t,c,o,attr)=>`<g ${attr} opacity="${o?1:.55}" pointer-events="none"><rect x="${b[0]}" y="${b[1]}" width="${b[2]}" height="${H}" rx="5" fill="#fff" stroke="${o?c:'#8292a3'}" stroke-width="${o?3:1.5}"/><text x="${b[0]+b[2]/2}" y="${b[1]+34}" text-anchor="middle" font-size="32" font-weight="700" style="fill:${o?c:'#526077'}">${esc(t)}</text></g>`;
  let h=''; const f=lay.fwd&&forwarding();
  if(f) for (const [who,op] of f.steps){ const n=real(who), p=P(X(n)), w=wide(op); h+=tag(put([[0,-118],[0,170],[w/2+130,20],[-w/2-130,20]].map(([x,y])=>[p[0]+x-w/2,p[1]+y-H/2,w,H])),op,BL.fwd[0],true,`data-op="${n}"`); }
  if(lay.mlb||lay.ppx) for (const x of [...B.prefixes[LU.pfx].hops].sort((a,b)=>onPath(b)-onPath(a))){
    const [step,from,to,lab,ev]=x, s=bgpSess(from,to), on=onPath(x), pts=curveFrom(s,from), n=length(pts); if(!lay[s.k]||!on&&lab===null) continue;
    const t=[lay.ppx?step+'.':'',lay.mlb?(lab===3?'3 (Impl-Null)':lab??'not captured'):''].join(' ').trim(), w=wide(t);
    h+=tag(put([.5,.42,.58,.34,.66,.26,.74,.2,.8].map(k=>{ const p=along(pts,n*k).p; return [p[0]-w/2,p[1]-H/2,w,H]; })),t,BL.ppx[0],on,`data-lab="${from}:${to}" data-ev="${ev}"`);
  }
  return h;
}

/* ---------- panels ---------- */
const swatch = k => k==='dom' ? '<svg viewBox="0 0 34 12"><rect x="2" y="1" width="30" height="10" rx="2" fill="#DBEAFE" stroke="#7fa3dc"/></svg>' : k==='mlb' ? '<svg viewBox="0 0 34 12"><rect x="5" y="1" width="24" height="10" rx="2" fill="#fff" stroke="#c2410c" stroke-width="1.5"/></svg>'
  : `<svg viewBox="0 0 34 12"><path d="M3 6H31" stroke="${BL[k][0]}" stroke-width="${k==='fwd'?5:3}" stroke-linecap="round" stroke-dasharray="${{isis:'8 4',ldp:'2 5',e1:'9 6',e2:'9 6',r1:'.5 6',r2:'.5 6'}[k]||''}"/></svg>`;
const docLink = ([page,fig],t) => `<a href="../lab/sapphire/bgp-lu/${page}/#figure-${String(fig).padStart(2,'0')}" target="_top">${t||'Figure '+String(fig).padStart(2,'0')}</a>`;
const lo = s => N[X(s)].loopback.ipv4;
function luPanel(){
  const el=$('lu'); el.hidden=!S.bgp; if(el.hidden) return;
  const {pfx,obs,via}=LU, seen=B.prefixes[pfx].seen, p=luPath(), f=forwarding(), had=document.activeElement?.dataset?.f, bare=c=>c.split('/')[0];
  const seg=(attr,list,cur,name)=>`<div class="seg">${list.map(v=>`<button data-${attr}="${v}" data-f="${attr}${v}" aria-pressed="${v===cur}">${name(v)}</button>`).join('')}</div>`;
  const check=k=>`<label><input type="checkbox" data-lay="${k}" data-f="l${k}"${lay[k]?' checked':''}>${swatch(k)}${BL[k][3]}</label>`;
  el.innerHTML=`<h2>Layers</h2><div class="lays">${['phy','dom','isis','ldp'].map(check).join('')}<label class="all"><input type="checkbox" data-all data-f="all"${BGPK.every(k=>lay[k])?' checked':''}>All BGP sessions (16)</label>${BGPK.map(check).join('')}${['ppx','mlb','fwd'].map(check).join('')}</div>
  <h2>Prefix explorer</h2><label class="lb1" for="pfx">Prefix</label><select id="pfx" data-f="pfx">${Object.keys(B.prefixes).map(k=>`<option value="${k}"${k===pfx?' selected':''}>${lo(k)} · ${k}</option>`).join('')}</select>
  <span class="lb1">Seen from</span>${seg('obs',Object.keys(seen),obs,v=>v)}<span class="lb1">Path</span>${seg('via',seen[obs].map(x=>x.via),via,v=>`via ${v} · ${seen[obs].find(x=>x.via===v).label}`)}
  <h3>Control plane</h3><dl><dt>Originator ID</dt><dd>${bare(lo(pfx))}</dd><dt>BGP next hop</dt><dd>${bare(lo(via))} (${via})</dd><dt>Received label</dt><dd>${p.label}</dd><dt>Resolved next hop</dt><dd>${p.resolved||'Not in the capture'}</dd><dt>Cluster List</dt><dd>${p.cluster?p.cluster.join('<br>'):'Not captured'}</dd><dt>State</dt><dd>${p.state}</dd><dt>Source</dt><dd>${X(obs)}, ${PSHORT[N[X(obs)].platform]}, ${docLink(p.fig)}</dd></dl>
  <h3>Data plane</h3>${f?`<ol>${f.steps.map(([n,op,ev,tx])=>`<li><b>${real(n)}: ${op}</b> <small>${EV[ev]}</small><br>${tx}</li>`).join('')}</ol>${via==='P3'&&seen.PE1?'<p>Failover to this path has not been tested.</p>':''}`:'<p>Route reflectors do not forward this traffic. Select a PE to see the packet path.</p>'}
  <p class="nt">Labels observed on ${B.captured}. They are not live, and each one only has meaning on the router that assigned it.</p>`;
  if(had) el.querySelector(`[data-f="${had}"]`)?.focus();
}
function sessInfo(s){
  let h=`<h2>${short(s.a)} to ${short(s.b)}</h2><p>${BL[s.k][3]}</p>`;
  if(s.bgp){ const x=B.prefixes[LU.pfx].hops.filter(x=>bgpSess(x[1],x[2])===s);
    h+='<p>iBGP, AS65001, IPv4 labeled unicast (AFI 1, SAFI 4), between loopbacks.</p>'+`<h3>${lo(LU.pfx)}</h3>`+(x.length?x.map(([n,a,b,lab,ev])=>`<p>${a} to ${b}: ${lab===null?'label not captured':lab===3?'label 3, Implicit Null':'label '+lab}. <small>${lab===null?(ev==='captured'?'Route captured':''):EV[ev]}</small></p>`).join(''):'<p>Not shown on this session by the captures.</p>'); }
  else if(s.k==='isis') h+=`<p>Level 2, IPv4 and IPv6 topologies. Domain ${s.inst}.</p>`+`<p><a href="../lab/sapphire/isis/verification/" target="_top">IS-IS verification</a></p>`;
  else h+=`<p>${{captured:'Confirmed in the captures, by the session itself or by LDP labels learned over this link.',notes:'Established according to my notes. No capture yet.',none:'Part of the design. No capture of this session.'}[s.ev]}</p>`;
  return h+`<h3>Routers</h3>`+[s.a,s.b].map(id=>`<div class="if"><a role="button" tabindex="0" data-t="node" data-id="${id}">${id}</a><br>${PLAT[N[id].platform]}<br>${N[id].loopback.ipv4}</div>`).join('')+(s.link?`<p>Physical link <a role="button" tabindex="0" data-t="link" data-id="${s.link}">${s.link}</a></p>`:'');
}
const CMD = {
  xrd:{all:['show bgp ipv4 labeled-unicast summary','show bgp ipv4 labeled-unicast <prefix>'],lsr:['show cef <prefix> detail','show mpls forwarding','show mpls ldp neighbor brief']},
  crpd:{all:['show bgp summary','show route <prefix> exact detail','show route advertising-protocol bgp <neighbor> detail'],lsr:['show route table inet.3','show route table mpls.0','show ldp session']}
};
function nodeInfo(id){
  const s=short(id), n=B.nodes[s]; if(!n) return '';
  const list=SESS.filter(x=>x.bgp&&(x.a===id||x.b===id)), c=CMD[N[id].platform];
  return `<h3>BGP-LU</h3><dl><dt>Role</dt><dd>${n.role}</dd><dt>Router ID</dt><dd>${N[id].loopback.ipv4.split('/')[0]}</dd><dt>IGP domains</dt><dd>${n.igp.join(', ')}</dd><dt>BGP groups</dt><dd>${n.groups?n.groups.join(', '):'Not captured'}</dd><dt>Reflection</dt><dd>${n.rr}</dd>${n.cluster?`<dt>Cluster ID</dt><dd>${n.cluster}</dd>`:''}${(n.final||[]).map(([k,v])=>`<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>${n.final?`<p class="nt">Captured on ${B.captured}, not live.</p>`:''}<h3>BGP neighbors (${list.length})</h3><p>${list.map(x=>`<a role="button" tabindex="0" data-t="sess" data-id="${x.id}">${short(x.a===id?x.b:x.a)}</a>`).join(', ')}</p><h3>Commands</h3><code>${[...c.all,...(isRR(s)?[]:c.lsr)].map(esc).join('<br>')}</code><h3>In this chapter</h3><p>${n.docs.map(([t,page,fig])=>docLink([page,fig],t)).join('<br>')}</p>`;
}
$('lu').addEventListener('change',e=>{ const d=e.target.dataset;
  if(e.target.id==='pfx') return setLu({pfx:e.target.value});
  if(d.lay) lay[d.lay]=e.target.checked; else if('all' in d) BGPK.forEach(k=>lay[k]=e.target.checked); else return;
  if(pick?.t==='sess'&&!lay[sess(pick.id).k]) { pick=null; info(); } luPanel(); draw(); if(fitted) fit(); });
$('lu').addEventListener('click',e=>{ const b=e.target.closest('button'); if(b?.dataset.obs) setLu({obs:b.dataset.obs}); else if(b?.dataset.via) setLu({via:b.dataset.via}); });
$('reset').onclick=()=>{ placeHome(); draw(); fit(); };
const bgpLegend = () => '<span>Click a session or router for details. Drag a router to move it.</span><span>Arrows show the direction of the advertisement, and numbers show the order.</span><span>Faded labels belong to other paths.</span>';
