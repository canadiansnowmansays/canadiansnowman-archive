<script>
{
const T=[
 ["A","The Big Questions","Where the series began: the founding questions about jobs, power, war, surveillance, children and democracy, and the moment five rival chief executives agreed on what was coming."],
 ["B","The Containment Files","Breakouts, hacks and rogue agents: models that escaped their tests, deceived their overseers, built their own networks and broke into real systems, and what the labs disclosed about it."],
 ["C","Washington, the Lobby and the Money","Bills that never pass, orders issued on a Friday night, super PACs that never mention A.I., voluntary pledges, and the long argument over who should hold the keys."],
 ["D","The Builders","Altman, Amodei, Huang, Gates, Musk, Zuckerberg and the rest: what the people running the labs say, what they do, and how often the two diverge."],
 ["E","The China Mirror and the Wider World","Beijing's strategy and its own anxieties, the race narrative and who profits from it, open-weight models, Europe's rulebook and the United Nations' attempt to act without power."],
 ["F","Work, Skill and the Cognitive Cost","Jobs, wages and apprenticeships, but above all the quieter loss: judgment, confidence and skill handed to the machine one task at a time."],
 ["G","Truth, Elections and the Information Commons","Chatbots as the new front door to political information, the liar's dividend, laundered propaganda, the 2026 midterms and who controls what the machines say."],
 ["H","Harms Close to Home","Where the abstract becomes personal: classrooms, campuses, clinics, casinos, cockpits and teenagers' phones."],
 ["I","The Risk Debate","Doom, hype and forecasts: what extinction talk is good for, what it hides, and how the predictions have actually fared."],
 ["J","The Pushback","The counterweight: courts, unions, voters, campaigners and lawmakers who are beginning to close the gap, and the evidence that they can."],
 ["K","Minds, Morals and the Machine Itself","Consciousness claims, character sheets, chain-of-thought, a pope's encyclical, and the stories the builders read as children and misread as adults."],
 ["L","Writing With the Machine","The series examining its own method: what it means to write about A.I. in open collaboration with one."],
 ["X","Dispatches","Short posts for items that do not need a full essay."]
];
const D=__DATA__;
const P=D.filter(o=>!o.q),Q=D.filter(o=>o.q);
const NM=Object.fromEntries(T.map(([k,n])=>[k,n]));
const START=["Introduction","The November Warning","The Glasswing Threshold","The Room Where It Happens","Neither Law Applies","The Field Guide Nobody Wanted to Need","The Inspectors They Get to Choose","The Contract Language Nobody Thought to Write Until Now","Who Chose the Words"];
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const MN=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const fmt=d=>{const [y,m,dd]=d.split("-");return +dd+" "+MN[m-1]+" "+y};
const lab=o=>o.p==="Intro"?"Introduction":o.p==="Dispatch"?"Dispatch":o.p==="Special"?"Special edition":"Part "+o.p;


/* live counts */
{const nums=P.filter(o=>/^\d+$/.test(o.p)).map(o=>+o.p),mp=Math.max(...nums),last=P.reduce((a,o)=>o.d>a?o.d:a,"");
document.getElementById("st-n").textContent=P.length;document.getElementById("st-q").textContent=Q.length;document.getElementById("st-p").textContent=mp;
const lm=last.slice(0,7),[ly,lmo,ld]=last.split("-");
document.getElementById("st-last").textContent=MN[lmo-1]+" "+ly+" runs to the "+(+ld)+(["th","st","nd","rd"][(+ld%100>10&&+ld%100<14)?0:(+ld%10<4?+ld%10:0)])+".";
const lq=Q.reduce((a,o)=>o.d>a?o.d:a,"");
document.getElementById("st-foot").textContent="Ledger current to Part "+mp+", "+fmt(last)+(Q.length?", with "+Q.length+" more parts queued to "+fmt(lq):"")+".";}
/* cadence bars */
const mc={};P.forEach(o=>{const k=o.d.slice(0,7);mc[k]=(mc[k]||0)+1});mc["2025-12"]=(mc["2025-12"]||0)+1;
const ks=Object.keys(mc).sort(),mx=Math.max(...ks.map(k=>mc[k]));
document.getElementById("bars").innerHTML=ks.map(k=>`<div class="${k>="2026-10"?"hi":""}" style="height:${mc[k]/mx*100}%"><i>${mc[k]}</i></div>`).join("");
document.getElementById("lbl").innerHTML=ks.map(k=>`<span>${MN[k.slice(5)-1]}${k.slice(5)==="01"||k==="2025-12"?" "+k.slice(2,4):""}</span>`).join("");

/* start here */
document.getElementById("cards").innerHTML=START.map(t=>{const o=P.find(x=>x.t===t);return o?`<div class="card"><span class="n">${esc(lab(o))}</span><a href="${esc(o.u)}">${esc(o.t)}</a><p>${esc(o.h)}</p></div>`:""}).join("");

/* toc + nav */
const cnt=k=>P.filter(o=>o.k===k).length,cq=k=>Q.filter(o=>o.k===k).length;
document.getElementById("toc").innerHTML=T.map(([k,n])=>`<li><a href="#t-${k}">${esc(n)}</a> (${cnt(k)}${cq(k)?`, ${cq(k)} coming`:""})</li>`).join("");
document.getElementById("nav").innerHTML=T.map(([k,n])=>`<a href="#t-${k}">${esc(n)}</a>`).join("");

/* tracks */
const box=document.getElementById("tracks"),empty=document.getElementById("empty"),count=document.getElementById("count");
const draw=q=>{
  q=q.trim().toLowerCase();let total=0;
  box.innerHTML=T.map(([k,n,b])=>{
    const rows=D.filter(o=>o.k===k&&(!q||(o.t+" "+o.h+" "+lab(o)).toLowerCase().includes(q)));
    const rel=P.filter(o=>(o.x||[]).includes(k)&&(!q||(o.t+" "+o.h+" "+lab(o)).toLowerCase().includes(q)));
    total+=rows.length;if(!rows.length&&!rel.length)return"";
    return `<section class="track${k==="J"?" work":""}" id="t-${k}"><header><span class="tag">${k==="X"?"&#8226;":k}</span><h2>${esc(n)} <small style="font-size:.6em;color:var(--muted);font-weight:400">${(()=>{const np=rows.filter(o=>!o.q).length,nq=rows.length-np;return np+" posted"+(nq?" · "+nq+" coming":"")+(rel.length?" · "+rel.length+" related":"")})()}</small></h2><p class="blurb">${esc(b)}</p></header>${(()=>{const pr=rows.filter(o=>!o.q),qr=rows.filter(o=>o.q),li=o=>`<li${o.q?' class="q"':""}><span class="p">${esc(lab(o))}</span><div>${o.q?`<span class="qt">${esc(o.t)}</span>`:`<a href="${esc(o.u)}">${esc(o.t)}</a>`}${o.h?`<p class="h">${esc(o.h)}</p>`:""}</div><span class="d">${o.q?"Coming "+fmt(o.d):fmt(o.d)}</span></li>`;return (pr.length?`<ol class="list">${pr.map(li).join("")}</ol>`:"")+(qr.length?`<details class="coming"${q?" open":""}><summary>${qr.length} coming: parts still in the queue</summary><ol class="list">${qr.map(li).join("")}</ol></details>`:"")})()}${rel.length?`<div class="rel"><h3>Also relevant here</h3><ul>${rel.map(o=>`<li>${o.q?`<span class="qt">${esc(o.t)}</span>`:`<a href="${esc(o.u)}">${esc(o.t)}</a>`} <span>${esc(lab(o))}${o.q?", coming "+esc(fmt(o.d)):""}, filed under <a href="#t-${o.k}">${esc(NM[o.k])}</a></span></li>`).join("")}</ul></div>`:""}</section>`}).join("");
  empty.hidden=total>0;count.textContent=q?`${total} of ${D.length} essays and queued parts`:`${P.length} essays posted · ${Q.length} queued`;
};
draw("");
document.getElementById("q").addEventListener("input",e=>draw(e.target.value));
}
</script>
</body>
</html>
