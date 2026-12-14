"""Bangun out/belajar.html dan out/tryout.html (statis, data tertanam, sinkron opsional via run.py serve)."""
import html
import json

from . import skb
from .config import OUT, PERSONAL
from .web import page


def _embed(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def build():
    bank = skb.load_bank()
    errs, per = skb.validate_bank(bank)
    if errs:
        raise SystemExit("Bank soal tidak valid:\n" + "\n".join(errs))
    materi = skb.load_materi()
    con = skb.connect()
    snap = skb.state(con)
    con.close()
    paket = skb.load_paket()
    common = {"modules": skb.MODULES, "rules": skb.RULES, "personal": PERSONAL, "n_paket": skb.N_PAKET,
              "official": skb.OFFICIAL, "unverified": skb.UNVERIFIED, "per_modul": per, "paket_label": skb.PAKET_LABEL}
    OUT.mkdir(exist_ok=True)
    b = page(BELAJAR, "belajar", BELAJAR_CSS).replace("/*__DATA__*/null", _embed(dict(common, materi=materi)), 1)
    (OUT / "belajar.html").write_text(b, encoding="utf-8")
    t = page(TRYOUT, "tryout", TRYOUT_CSS).replace(
        "/*__DATA__*/null", _embed(dict(common, bank=bank, snapshot=snap, paket=paket)), 1)
    (OUT / "tryout.html").write_text(t, encoding="utf-8")
    from .web import write_version
    write_version()
    return [OUT / "belajar.html", OUT / "tryout.html"], per




BELAJAR_CSS = r"""
.layout{display:grid;grid-template-columns:270px minmax(0,1fr);gap:40px;align-items:start;padding-top:36px}
.side{min-width:0;position:sticky;top:calc(var(--nav-h) + 20px);border-top:3px solid var(--line);max-height:calc(100vh - var(--nav-h) - 40px);overflow:auto}
.side .mod{display:grid;grid-template-columns:34px 1fr;align-items:baseline;padding:12px 4px;text-decoration:none;font-weight:700;font-size:14.5px;
 color:var(--text-secondary);border-bottom:1px solid var(--border);line-height:1.35}
.side .mod .n{font:600 11px var(--f-mono);color:var(--accent)}
.side .mod:hover{color:var(--text-primary)}
.side .mod.on{color:var(--text-primary);background:var(--surface-1);box-shadow:inset 4px 0 0 var(--accent);padding-left:12px}
.side .toc{padding:6px 0 10px 38px;border-bottom:1px solid var(--border)}
.side .toc a{display:block;font-size:13px;color:var(--text-secondary);text-decoration:none;padding:4px 0;line-height:1.4}
.side .toc a:hover{color:var(--accent)}
.side .note{padding:14px 4px}
.doc{max-width:780px;min-width:0}
.doc h1{font-size:clamp(36px,6vw,68px)}
.doc>p:not(.eyebrow),.doc li{font-size:15.5px;line-height:1.85}
.doc h2{font:900 clamp(20px,2.4vw,24px)/1.3 var(--f-body);text-transform:none;letter-spacing:-.005em;border-top:2px solid var(--line);padding-top:18px;margin:44px 0 12px;
 display:flex;gap:12px;align-items:baseline}
.doc h2::before{content:"";width:12px;height:12px;background:var(--accent);flex:none;transform:translateY(-2px)}
.doc h3{font-size:17px}
.doc ul,.doc ol{padding-left:22px}.doc li{margin:4px 0}.doc li::marker{color:var(--accent)}
.doc b{font-weight:900}
.doc .tbl{overflow-x:auto;margin:10px 0 18px;border:1px solid var(--border);background:var(--surface-1)}
.doc .tbl table{font-size:13.5px;min-width:520px}.doc th{background:var(--surface-2)}
.doc h2#jebakan-soal-yang-sering-muncul{color:var(--accent)}
.doc h2#jebakan-soal-yang-sering-muncul::after{content:"罠";margin-left:auto;font-size:28px;line-height:1}
.pill{font:600 10px/1.5 var(--f-mono);letter-spacing:.06em;padding:2px 6px;text-transform:uppercase;white-space:nowrap}
.pill.ok{background:var(--line);color:var(--paper)}.pill.warn{border:1px dashed var(--accent);color:var(--accent)}
.info td:first-child{font-weight:700;width:34%}
.cta{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0 8px}
@media(max-width:880px){
 .layout{grid-template-columns:minmax(0,1fr);gap:20px;padding-top:20px}
 .side{position:static;max-height:none;overflow:visible;border-top:0}
 .side .mods{display:flex;gap:8px;overflow-x:auto;padding:2px 2px 10px;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch}
 .side .mod{flex:none;scroll-snap-align:start;border:2px solid var(--line);padding:9px 12px;grid-template-columns:auto auto;gap:8px;font-size:13.5px;white-space:nowrap}
 .side .mod.on{background:var(--line);color:var(--paper);box-shadow:none;padding-left:12px}.side .mod.on .n{color:var(--accent)}
 .side .toc{display:flex;gap:6px 14px;overflow-x:auto;padding:4px 2px 10px;border-bottom:2px solid var(--line);white-space:nowrap}
 .side .toc a{font-size:12.5px;border-bottom:1px solid var(--accent)}
 .side .note{display:none}}
@media(max-width:600px){.info tr{display:block;border-bottom:1px solid var(--grid);padding:8px 0}.info td{display:block;border:0;padding:2px 0;width:auto!important}}
"""

BELAJAR = r"""<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Belajar SKB · Prakom BPS Aceh</title><!--__HEAD__--><style>/*__CSS__*/</style></head>
<body><div class="viz-root"><!--__NAV__--><div class="wrap"><div class="layout">
<aside class="side" id="side" aria-label="Daftar modul"></aside><main class="doc" id="doc"></main></div></div><!--__FOOT__--></div>
<script>/*__SYNC__*/
const D=/*__DATA__*/null;
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const pad=n=>String(n).padStart(2,"0");
function render(){
  const key=(location.hash.slice(1)||"info");
  const side=document.getElementById("side"), doc=document.getElementById("doc");
  let s=`<div class="mods"><a class="mod ${key==="info"?"on":""}" href="#info"><span class="n">00</span><span>Info SKB 2026</span></a>`;
  D.materi.forEach((m,i)=>{s+=`<a class="mod ${key===m.key?"on":""}" href="#${m.key}"><span class="n">${pad(i+1)}</span><span>${esc(m.judul)}</span></a>`});
  s+=`</div>`;
  const cur=D.materi.find(m=>m.key===key);
  if(cur) s+=`<nav class="toc" aria-label="Isi modul">${cur.toc.map(([a,t])=>`<a href="#${cur.key}" data-anchor="${a}">${esc(t)}</a>`).join("")}</nav>`;
  s+=`<p class="small note">Materi bertanda <b>suplemen</b> (Infrastruktur TI, SI & Multimedia, Regulasi) tidak ada di folder SKB_Materi; disusun dari standar & peraturan umum, jadi verifikasi bila ragu.</p>`;
  side.innerHTML=s;
  side.querySelector(".mod.on")?.scrollIntoView({block:"nearest",inline:"center"});
  side.querySelectorAll("[data-anchor]").forEach(a=>a.onclick=e=>{e.preventDefault();const t=document.getElementById(a.dataset.anchor);
    if(t) window.scrollTo({top:t.getBoundingClientRect().top+scrollY-(innerWidth>760?90:16),behavior:"smooth"})});
  if(key==="info"){
    const R=D.rules;
    doc.innerHTML=`<p class="eyebrow"><span>SKB Pranata Komputer Ahli Pertama</span><span>BPS 2026</span></p>
    <h1>Belajar<br><span class="red">SKB</span></h1>
    <p class="lede">Ringkasan ketentuan terbaru dan cara memakai materi ini. Label <span class="pill ok">Resmi</span> = dari dokumen/API resmi; <span class="pill warn">Belum terverifikasi</span> = dikutip pihak ketiga.</p>
    <div class="card"><table class="info">${D.official.map(([k,v,s])=>`<tr><td>${esc(k)} <span class="pill ok">Resmi</span></td><td>${esc(v)}<div class="small">${esc(s)}</div></td></tr>`).join("")}
    ${D.unverified.map(([k,v,s])=>`<tr><td>${esc(k)} <span class="pill warn">Belum terverifikasi</span></td><td>${esc(v)}<div class="small">${esc(s)}</div></td></tr>`).join("")}</table></div>
    <h2>Cara belajar yang disarankan</h2>
    <ol><li><b>Baca <a href="#FMT">Analisis Bentuk Soal SKB 2026</a></b> dulu, lalu ringkasan per modul (menu modul), terutama bagian <i>Jebakan soal yang sering muncul</i>.</li>
    <li><b>Latihan per modul</b> di halaman Tryout (umpan balik langsung + pembahasan) sampai akurasi ≥ 80%.</li>
    <li><b>Kerjakan Paket 1–${D.n_paket}</b> di halaman Tryout: tiap paket ${R.n_soal} soal / ${R.durasi_menit} menit seperti CAT, tanpa soal yang berulang antarpaket. Satu paket per sesi, beri jeda 1–2 hari untuk membahas soal yang salah sebelum paket berikutnya. Target tempo ±${Math.round(R.durasi_menit*60/R.n_soal)} detik/soal.</li>
    <li><b>Ulangi soal yang salah</b> (mode khusus di Tryout) dan baca ulang halaman modul yang dirujuk.</li>
    <li>Pantau tren skor dan proyeksi nilai akhir di <a href="dashboard.html">Dashboard</a>.</li></ol>
    <h2>Komposisi bank soal & paket</h2><div class="card"><div class="scroll"><table style="min-width:600px"><tr><th>Bidang (uraian tugas SSCASN)</th><th>Materi</th><th class="n">Bank</th><th class="n">Per paket</th><th>Sumber</th></tr>
    ${D.modules.map(m=>`<tr><td>${esc(m.bidang)}</td><td>${esc(m.nama)}</td><td class="n">${D.per_modul[m.key]}</td><td class="n">${m.blueprint}</td><td class="small">${m.sumber==="modul"?"Modul Pusdiklat BPS 2022 (folder Anda)":"Pengetahuan umum TI & regulasi SPBE — verifikasi"}</td></tr>`).join("")}
    <tr><td colspan="2"><b>Total</b></td><td class="n"><b>${Object.values(D.per_modul).reduce((a,b)=>a+b,0)}</b></td><td class="n"><b>${D.modules.reduce((a,m)=>a+m.blueprint,0)}</b></td><td class="small">${D.n_paket} paket tetap, saling lepas</td></tr></table></div>
    <p class="small">${esc(R.status)} ${esc(R.konversi)} Distribusi soal per modul adalah asumsi, bukan kisi-kisi resmi.</p></div>
    <div class="cta"><a class="btn primary" href="#${D.materi[0].key}">Mulai Modul 01 →</a><a class="btn" href="tryout.html">Ke Tryout</a></div>`;
  } else {
    const i=D.materi.findIndex(x=>x.key===key), m=D.materi[i]; if(!m){location.hash="info";return}
    const nx=D.materi[i+1];
    const lat=m.mod?`<a class="btn primary" href="tryout.html#latihan=${m.mod}">Latihan soal modul ini →</a>`:`<a class="btn primary" href="tryout.html">Ke Tryout →</a>`;
    doc.innerHTML=`<p class="eyebrow"><span>Modul ${pad(i+1)} / ${pad(D.materi.length)}${m.suplemen?' · suplemen':''}</span><span>${m.mod?D.per_modul[m.mod]+" soal latihan":"Lintas modul"}</span></p><h1>${esc(m.judul)}</h1>
    <div class="cta">${lat}</div>${m.html}
    <div class="cta" style="margin-top:36px;border-top:3px solid var(--line);padding-top:18px">${lat}${nx?`<a class="btn" href="#${nx.key}">Modul ${pad(i+2)}: ${esc(nx.judul)}</a>`:""}</div>`;
  }
  window.scrollTo(0,0);
}
window.addEventListener("hashchange",render); render(); showSync();
</script></body></html>"""


TRYOUT_CSS = r"""
.home{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:14px;align-items:start}
.home .card h3{margin-top:0;font-size:18px}
.home .card h3 .j{float:right;color:var(--accent);font-size:15px;letter-spacing:.15em}
.paket{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,150px),1fr));gap:14px;margin:12px 0 8px}
.pk{position:relative;display:flex;flex-direction:column;gap:8px;background:var(--surface-1);border:2px solid var(--line);padding:16px;transition:transform .12s ease,box-shadow .12s ease}
.pk:hover{transform:translate(-3px,-3px);box-shadow:6px 6px 0 var(--accent)}
.pk-top{display:flex;align-items:flex-end;gap:10px}
.pk-l{font:600 10.5px var(--f-mono);text-transform:uppercase;letter-spacing:.12em;color:var(--text-secondary);writing-mode:vertical-rl;transform:rotate(180deg)}
.pk-n{font:400 72px/.85 var(--f-display);color:transparent;-webkit-text-stroke:2px var(--text-primary)}
.pk.done .pk-n{color:var(--text-primary);-webkit-text-stroke:0}
.hanko{position:absolute;top:12px;right:12px;width:54px;height:54px;border:3px solid var(--accent);border-radius:50%;color:var(--accent);
 display:flex;align-items:center;justify-content:center;font:900 26px/1 var(--f-body);transform:rotate(-14deg);opacity:.92}
.pk .st{font-size:13px;color:var(--text-secondary);flex:1}
.pk .sc{font:400 30px/1 var(--f-display)}.pk .sc .small{font-family:var(--f-body)}
.pk .btn{width:100%}
.exam{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:20px;align-items:start;padding-top:28px}
.exam .side{position:sticky;top:calc(var(--nav-h) + 16px)}
.qhead{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:14px}
.qno{font:400 54px/.9 var(--f-display);margin:0}.qno span{font:600 13px var(--f-mono);color:var(--text-secondary);margin-left:6px}
.qtext{font-size:17.5px;line-height:1.7;font-weight:500;margin:8px 0 18px}
.opt{display:flex;gap:14px;align-items:flex-start;width:100%;text-align:left;font:inherit;font-size:15.5px;line-height:1.55;padding:12px 14px;margin:8px 0;
 border:2px solid var(--border);background:var(--surface-1);color:var(--text-primary);cursor:pointer;min-height:52px;transition:border-color .1s ease}
.opt:hover:not(:disabled){border-color:var(--line)}
.opt .l{flex:none;width:28px;height:28px;display:flex;align-items:center;justify-content:center;font:600 13px var(--f-mono);border:2px solid var(--line)}
.opt.sel{border-color:var(--line);background:var(--sel)}.opt.sel .l{background:var(--accent);border-color:var(--accent);color:#fff}
.opt.right{border-color:var(--good);background:rgba(31,138,58,.10)}.opt.right .l{background:var(--good);border-color:var(--good);color:#fff}
.opt.wrong{border-color:var(--accent);background:var(--accent-soft)}
.opt:disabled{cursor:default}
.timer{font:400 46px/1 var(--f-display);font-variant-numeric:tabular-nums;letter-spacing:.02em}
.timer.low{color:var(--accent)}
.qgrid{display:grid;grid-template-columns:repeat(10,1fr);gap:4px;margin-top:8px}
.cell{font:600 11.5px var(--f-mono);aspect-ratio:1;padding:0;border:1px solid var(--border);background:var(--surface-1);color:var(--text-secondary);cursor:pointer;min-width:0}
.cell.ans{background:var(--series-1);border-color:var(--series-1);color:var(--paper)}
.cell.flag{background:var(--warning);border-color:var(--warning);color:#111}
.cell.cur{outline:3px solid var(--accent);outline-offset:1px;position:relative;z-index:1}
.legend{display:flex;gap:6px 12px;flex-wrap:wrap;font-size:12px;color:var(--text-secondary);margin:10px 0}
.legend i{display:inline-block;width:12px;height:12px;vertical-align:-2px;margin-right:5px;border:1px solid var(--border)}
.navbtns{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}
.navbtns .btn{flex:1 1 auto}
.expl{margin-top:14px;padding:14px 16px;background:var(--surface-2);border-left:4px solid var(--line);font-size:14.5px}
.expl p{margin:6px 0}
.big{font:400 40px/1 var(--f-display);font-variant-numeric:tabular-nums}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:12px;margin:16px 0}
.bar{height:10px;background:var(--grid);overflow:hidden}.bar>span{display:block;height:100%;background:var(--series-1)}
.modal{position:fixed;inset:0;background:rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;z-index:50;padding:16px}
.modal .card{max-width:460px;width:100%;border:2px solid var(--line);box-shadow:8px 8px 0 var(--accent)}
.ok{color:var(--ok-text);font-weight:700}.bad{color:var(--bad-text);font-weight:700}
label.chk{display:flex;gap:10px;align-items:center;margin:6px 0;min-height:32px;cursor:pointer}
.kbd{font:600 10.5px var(--f-mono);border:1px solid var(--border);padding:1px 5px}
.delta-up{color:var(--ok-text);font-weight:700}.delta-down{color:var(--bad-text);font-weight:700}
.skd-in{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:10px 0}
.skd-in label{font:600 10.5px var(--f-mono);letter-spacing:.08em;color:var(--text-secondary)}.skd-in input{width:100%;margin-top:4px}
.mbar{display:none}
.res-hero{display:grid;grid-template-columns:auto minmax(0,1fr);gap:28px;align-items:center;padding:36px 0 8px}
.res-hero h1{font-size:clamp(30px,5vw,56px)}
.rev .opts>div{padding:3px 0}
@media(max-width:900px){
 .exam{grid-template-columns:1fr;padding-top:0}.exam .side{position:static}
 .mbar{display:flex;position:sticky;top:0;z-index:25;margin:0 calc(-1*clamp(16px,4vw,36px)) 14px;padding:8px clamp(16px,4vw,36px);
  background:var(--ink);color:var(--on-ink);align-items:center;gap:12px;border-bottom:3px solid var(--accent)}
 .mbar .timer{font-size:28px}.mbar .timer.low{color:#FF5468}
 .mbar .meta{font:600 11px var(--f-mono);letter-spacing:.06em;text-transform:uppercase;opacity:.85;flex:1}
 .mbar a{color:inherit;font:700 13px var(--f-body);border:2px solid currentColor;padding:6px 10px;text-decoration:none}
 .side .tbig{display:none}
 .topnav{position:relative}
 .qno{font-size:42px}
 .pk{padding:12px}.pk-n{font-size:56px}.hanko{width:42px;height:42px;font-size:20px;top:8px;right:8px}
 .res-hero{grid-template-columns:1fr;gap:16px;padding-top:24px}}
@media (hover:none){.kbdhint{display:none}}
"""

TRYOUT = r"""<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tryout SKB · Prakom BPS Aceh</title><!--__HEAD__--><style>/*__CSS__*/</style></head>
<body><div class="viz-root"><!--__NAV__--><main class="wrap" id="app"></main><!--__FOOT__--></div>
<script>/*__SYNC__*/
const D=/*__DATA__*/null;
const R=D.rules, MODS=D.modules, MODNAME=Object.fromEntries(MODS.map(m=>[m.key,m.nama]));
const BYID=Object.fromEntries(D.bank.map(q=>[q.id,q]));
const app=document.getElementById("app");
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const pad=n=>String(n).padStart(2,"0");
const sec=(no,title,jp)=>`<h2 class="sec"><span class="no">${no}</span><span>${title}</span><span class="jp" aria-hidden="true">${jp}</span></h2>`;
const LS={get:(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch(e){return d}},set:(k,v)=>localStorage.setItem(k,JSON.stringify(v))};
function shuffle(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
const fmtT=s=>{s=Math.max(0,Math.round(s));const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;return (h?h+":":"")+String(m).padStart(2,"0")+":"+String(x).padStart(2,"0")};
const uid=()=> (crypto.randomUUID?crypto.randomUUID():Date.now()+"-"+Math.random().toString(16).slice(2));

// Pemilihan soal: utamakan soal yang paling jarang dilihat, lalu acak.
function pick(pool,n){const seen=LS.get("skb_seen",{});return shuffle(pool).sort((a,b)=>(seen[a.id]||0)-(seen[b.id]||0)).slice(0,n)}
function makeSession(mode,ids,opts={}){
  const qs=ids.map(id=>({id,perm:shuffle(["A","B","C","D","E"])}));
  const s={id:uid(),mode,qs,ans:{},flag:{},cur:0,started:Date.now(),feedback:!!opts.feedback,
           endAt:opts.minutes?Date.now()+opts.minutes*60000:null,title:opts.title||""};
  LS.set("skb_active",s); return s;
}
const PAKET_OF={}; for(const [k,ids] of Object.entries(D.paket||{})) for(const id of ids) PAKET_OF[id]=+k;
let SNAP=D.snapshot;
function paketStat(k){ // gabungan riwayat perangkat ini + database server (ambil yang lebih lengkap)
  const loc=LS.get("skb_history",[]).filter(h=>h.mode==="tryout"&&+h.paket===k);
  const srv=(SNAP.per_paket||{})[k]||{n:0};
  const n=Math.max(loc.length,srv.n||0);
  const best=Math.max(...loc.map(h=>h.skor),srv.best??-1);
  const last=loc.length?loc[loc.length-1].skor:srv.last;
  return {n,best:best<0?null:best,last:last??null};
}
function donePaket(){return Object.keys(D.paket||{}).map(Number).filter(k=>paketStat(k).n>0)}
function startTryout(k){
  let ids;
  if(k){ ids=shuffle(D.paket[k]); }
  else { ids=[]; for(const m of MODS){ids=ids.concat(pick(D.bank.filter(q=>q.modul===m.key),m.blueprint).map(q=>q.id))} ids=shuffle(ids); }
  S=makeSession("tryout",ids,{minutes:R.durasi_menit,title:k?`Tryout SKB · Paket ${k}`:`Simulasi acak ${ids.length} soal`});
  S.paket=k||null; save(); renderExam(); scrollTo(0,0);
}
function startLatihan(mods,n,timed,fresh){
  let pool=D.bank.filter(q=>mods.includes(q.modul));
  if(fresh){const done=donePaket(); pool=pool.filter(q=>!PAKET_OF[q.id]||done.includes(PAKET_OF[q.id]));
    if(!pool.length){alert("Belum ada paket yang selesai dikerjakan, jadi semua soal masih 'segar' untuk tryout.\n\nKerjakan satu paket dulu, atau hapus centang \"Jaga paket yang belum dikerjakan tetap segar\" untuk latihan dari seluruh bank.");return}}
  const ids=pick(pool,Math.min(n,pool.length)).map(q=>q.id);
  S=makeSession("latihan",ids,{feedback:true,minutes:timed?Math.ceil(ids.length*R.durasi_menit/R.n_soal):null,title:"Latihan: "+mods.map(k=>MODNAME[k]).join(", ")}); renderExam(); scrollTo(0,0);
}
function wrongIds(){ // soal yang pernah salah dan belum dijawab benar sesudahnya
  const h=LS.get("skb_qhist",{}); return Object.keys(h).filter(id=>h[id].last===false && BYID[id]);
}
function startUlang(){const ids=shuffle(wrongIds()).slice(0,40); if(!ids.length){alert("Belum ada soal yang salah. Kerjakan latihan/simulasi dulu.");return}
  S=makeSession("ulang",ids,{feedback:true,title:"Ulangi soal yang salah"}); renderExam(); scrollTo(0,0);}

let S=LS.get("skb_active",null), timerH=null;

// ---------------------------------------------------------------- beranda
function renderHome(){
  clearInterval(timerH);
  const hist=LS.get("skb_history",[]); const tr=hist.filter(h=>h.mode==="tryout");
  const wr=wrongIds().length;
  const modChecks=MODS.map(m=>`<label class="chk"><input type="checkbox" name="m" value="${m.key}"> <span>${esc(m.nama)} <span class="small">(${D.per_modul[m.key]})</span></span></label>`).join("");
  const PK=Object.keys(D.paket||{}).map(Number);
  const pCards=PK.map(k=>{const st=paketStat(k);
    return `<div class="pk ${st.n?"done":""}">${st.n?`<span class="hanko" title="Sudah dikerjakan">済</span>`:""}
      <div class="pk-top"><span class="pk-l">Paket</span><span class="pk-n">${pad(k)}</span></div>
      ${(D.paket_label||{})[k]?`<div class="small"><b>${esc(D.paket_label[k])}</b></div>`:""}<div class="st">${st.n?`Dikerjakan ${st.n}× · terakhir ${st.last}/${R.skor_maks}`:"Belum dikerjakan"}</div>
      <div class="sc">${st.best!=null?st.best:"—"}<span class="small"> ${st.best!=null?"terbaik":""}</span></div>
      <button class="btn ${st.n?"":"primary"}" data-paket="${k}" aria-label="${st.n?"Ulangi":"Kerjakan"} Paket ${k}">${st.n?"Ulangi":"Kerjakan"}</button></div>`}).join("");
  app.innerHTML=`<header class="hero">
   <div class="hero-main"><p class="eyebrow"><span>Simulasi CAT BKN</span><span>SKB Pranata Komputer</span></p>
    <h1>Tryout<br><span class="red">SKB</span></h1>
    <p class="lede">${PK.length} paket berbeda, tanpa soal yang berulang antarpaket. Kerjakan dengan tempo CAT, lalu bahas soal yang salah.</p></div>
   <div class="hero-side"><div class="sun" role="img" aria-label="${PK.length} paket tryout"><span class="sun-n">${PK.length}</span><span class="sun-l">paket<br>tryout</span></div>
    <div class="tategaki" aria-hidden="true">模擬試験</div></div>
   <dl class="kpis"><div><dt>Soal / paket</dt><dd>${R.n_soal}</dd></div><div><dt>Durasi</dt><dd>${R.durasi_menit}<small>menit</small></dd></div>
    <div><dt>Benar</dt><dd>+${R.benar}</dd></div><div><dt>Salah / kosong</dt><dd>${R.salah}</dd></div></dl></header>
  ${sec("01","Paket tryout","試験")}
  <p class="sub">Kisi-kisi sama di tiap paket: ${MODS.map(m=>`${esc(m.nama.replace(" (suplemen)",""))} ${m.blueprint}`).join(" · ")}. Komposisi tetap, sehingga skor ulangan pada paket yang sama dapat dibandingkan. Urutan soal dan opsi diacak setiap percobaan.</p>
  <div class="paket">${pCards}</div>
  ${sec("02","Mode latihan","練習")}
  <div class="home">
   <div class="card"><h3>Latihan per modul <span class="j" aria-hidden="true">練</span></h3>${modChecks}
     <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:10px 0"><label for="nL" class="small">Jumlah soal</label><select id="nL">${[10,20,35,50,85].map(v=>`<option>${v}</option>`).join("")}</select></div>
     <label class="chk"><input type="checkbox" id="tL"> Pakai batas waktu (tempo CAT)</label>
     <label class="chk"><input type="checkbox" id="fL" checked> Jaga paket yang belum dikerjakan tetap segar</label>
     <p class="small" id="fLnote"></p><p class="small">Umpan balik & pembahasan langsung setelah tiap jawaban.</p><button class="btn primary" id="bLat" style="width:100%">Mulai latihan</button></div>
   <div class="card"><h3>Ulangi soal yang salah <span class="j" aria-hidden="true">復</span></h3><p><span class="big">${wr}</span> <span class="small">soal</span></p><p class="small">Soal yang terakhir kali dijawab salah. Hilang dari daftar setelah dijawab benar.</p>
     <button class="btn" id="bUl" ${wr?"":"disabled"} style="width:100%">Mulai ulang</button></div>
   <div class="card"><h3>Simulasi acak <span class="j" aria-hidden="true">乱</span></h3>
     <ul class="small" style="padding-left:18px"><li>Tidak ada umpan balik sampai selesai. Tandai <b>ragu-ragu</b> lalu kembali lewat grid nomor.</li>
     <li>Tidak ada pengurangan nilai → <b>jawab semua soal</b>.</li><li>Waktu habis = otomatis dikumpulkan. Aman bila halaman tertutup/ter-refresh.</li>
     <li>Topik soal disembunyikan selama ujian.</li><li>${esc(R.status)}</li></ul>
     <p class="small">Sudah menyelesaikan semua ${PK.length} paket? Simulasi acak mengambil ${R.n_soal} soal dengan kisi-kisi yang sama dari seluruh bank, mengutamakan soal yang paling jarang Anda lihat.</p>
     <button class="btn" id="bTry" style="width:100%">Simulasi acak</button></div>
   <div class="card"><h3>Catat skor tryout SKD <span class="j" aria-hidden="true">記</span></h3><p class="small">Dipakai untuk proyeksi nilai akhir di dashboard (terbaik saat ini: ${D.snapshot.best_skd}).</p>
     <div class="skd-in"><label>TWK<input type="number" id="twk" min="0" max="150" inputmode="numeric"></label><label>TIU<input type="number" id="tiu" min="0" max="175" inputmode="numeric"></label><label>TKP<input type="number" id="tkp" min="0" max="225" inputmode="numeric"></label></div>
     <button class="btn" id="bSkd" style="width:100%">Simpan skor SKD</button> <p class="small" id="skdMsg" role="status"></p></div>
  </div>
  ${sec("03","Riwayat di perangkat ini","記録")}<div class="card">${hist.length?`<div class="scroll"><table style="min-width:600px"><tr><th>Waktu</th><th>Mode</th><th>Paket</th><th class="n">Benar</th><th class="n">Skor</th><th class="n">Nilai</th><th class="n">Durasi</th></tr>
   ${hist.slice().reverse().slice(0,15).map(h=>`<tr><td class="small">${new Date(h.finished_at).toLocaleString("id-ID")}</td><td>${esc(h.mode)}</td><td>${h.paket?"P"+h.paket:h.mode==="tryout"?"acak":"–"}</td><td class="n">${h.benar}/${h.n_soal}</td><td class="n">${h.skor}/${h.skor_maks}</td><td class="n">${(100*h.skor/h.skor_maks).toFixed(1)}</td><td class="n">${fmtT(h.durasi_detik)}</td></tr>`).join("")}</table></div>`
   :`<p class="small">Belum ada percobaan.</p>`}${tr.length?`<p class="small">Tryout penuh: ${tr.length}× · terbaik ${Math.max(...tr.map(t=>t.skor))}/${R.skor_maks}. Riwayat lengkap & tren ada di <a href="dashboard.html">Dashboard</a>.</p>`:""}</div>`;
  document.getElementById("bTry").onclick=()=>{ if(confirm(`Mulai simulasi acak ${R.n_soal} soal / ${R.durasi_menit} menit? Timer langsung berjalan.`)) startTryout(0) };
  document.getElementById("bLat").onclick=()=>{const mods=[...document.querySelectorAll('input[name=m]:checked')].map(x=>x.value); if(!mods.length){alert("Pilih minimal satu modul");return}
    startLatihan(mods,+document.getElementById("nL").value,document.getElementById("tL").checked,document.getElementById("fL").checked)};
  const dn=donePaket(); document.getElementById("fLnote").textContent=dn.length?`Latihan memakai soal dari paket yang sudah dikerjakan (${dn.map(k=>"P"+k).join(", ")}).`:"Belum ada paket selesai: centang ini membuat latihan baru tersedia setelah Anda mengerjakan satu paket.";
  document.querySelectorAll("[data-paket]").forEach(b=>b.onclick=()=>{const k=+b.dataset.paket; if(confirm(`Mulai Paket ${k}: ${R.n_soal} soal / ${R.durasi_menit} menit? Timer langsung berjalan.`)) startTryout(k)});
  document.getElementById("bUl").onclick=startUlang;
  document.getElementById("bSkd").onclick=async()=>{const v=k=>document.getElementById(k).value; const body={id:uid(),tanggal:new Date().toISOString().slice(0,10),twk:v("twk"),tiu:v("tiu"),tkp:v("tkp"),sumber:"tryout"};
    const tot=[v("twk"),v("tiu"),v("tkp")].reduce((a,b)=>a+(+b||0),0); const msg=document.getElementById("skdMsg");
    if(!(tot>0&&tot<=550)){msg.textContent="Isi nilai TWK/TIU/TKP yang valid.";return}
    const skd=LS.get("skb_skd",[]); skd.push({...body,total:tot}); LS.set("skb_skd",skd);
    if(await apiPost("/api/skd",body)) msg.textContent=`Tersimpan (${tot}).`; else {queuePost("/api/skd",body); msg.textContent=`Disimpan di browser perangkat ini (${tot}).`}};
  const m=location.hash.match(/latihan=(\w+)/); if(m){const cb=document.querySelector(`input[name=m][value=${m[1]}]`); if(cb){cb.checked=true; cb.closest(".card").scrollIntoView({block:"center"})} history.replaceState(null,"",location.pathname)}
}

// ---------------------------------------------------------------- ujian
function q(i){return BYID[S.qs[i].id]}
function save(){LS.set("skb_active",S)}
function renderExam(){
  if(!S){renderHome();return}
  const i=S.cur, item=S.qs[i], Q=q(i), n=S.qs.length, chosen=S.ans[item.id];
  const showFb=S.feedback && chosen;
  const opts=item.perm.map((orig,k)=>{const L="ABCDE"[k]; let cls="opt"+(chosen===orig?" sel":"");
    if(showFb){ if(orig===Q.kunci) cls+=" right"; else if(chosen===orig) cls+=" wrong"; }
    return `<button class="${cls}" data-o="${orig}" ${showFb?"disabled":""}><span class="l">${L}</span><span>${esc(Q.opsi[orig])}</span></button>`}).join("");
  const answered=Object.keys(S.ans).length, flagged=Object.values(S.flag).filter(Boolean).length;
  app.innerHTML=`<div class="mbar"><span class="timer" data-timer></span><span class="meta">Soal ${i+1}/${n} · dijawab ${answered}</span><a href="#qnav">Nomor ↓</a></div>
   <div class="exam"><div class="card pop">
    <div class="qhead"><span class="badge">${esc(S.title)}</span><span class="small">${S.feedback?esc(MODNAME[Q.modul])+(Q.suplemen?" · suplemen":""):"CAT · topik disembunyikan"}</span></div>
    <p class="qno">${pad(i+1)}<span>/ ${n}</span></p><div class="qtext">${esc(Q.soal)}</div>${opts}
    ${showFb?`<div class="expl"><span class="${chosen===Q.kunci?"ok":"bad"}">${chosen===Q.kunci?"✓ Benar":"✕ Salah"}</span> — kunci: ${"ABCDE"[item.perm.indexOf(Q.kunci)]}<p>${esc(Q.pembahasan)}</p><div class="small">Rujukan: ${esc(Q.ref)}</div></div>`:""}
    <div class="navbtns"><button class="btn" id="prev" ${i?"":"disabled"}>← Sebelumnya</button>
      <button class="btn" id="flag">${S.flag[item.id]?"Batal ragu":"Ragu-ragu"}</button>
      ${i<n-1?`<button class="btn primary" id="next">Berikutnya →</button>`:`<button class="btn primary" id="fin">Selesai</button>`}</div>
    <p class="small kbdhint" style="margin-top:12px">Pintasan: <span class="kbd">A</span>–<span class="kbd">E</span> pilih · <span class="kbd">←</span><span class="kbd">→</span> pindah · <span class="kbd">R</span> ragu-ragu</p></div>
   <div class="card side" id="qnav"><div class="tbig"><div class="small">${S.endAt?"Sisa waktu":"Waktu berjalan"}</div><div class="timer" data-timer></div></div>
    <div class="small" id="pace"></div>
    <div class="legend"><span><i style="background:var(--series-1)"></i>Dijawab ${answered}</span><span><i style="background:var(--warning)"></i>Ragu ${flagged}</span><span><i></i>Kosong ${n-answered}</span></div>
    <div class="qgrid">${S.qs.map((x,k)=>`<button class="cell ${S.flag[x.id]?"flag":S.ans[x.id]?"ans":""} ${k===i?"cur":""}" data-k="${k}" aria-label="Soal ${k+1}${S.ans[x.id]?" dijawab":""}${S.flag[x.id]?" ragu":""}">${k+1}</button>`).join("")}</div>
    <div class="navbtns"><button class="btn primary" id="fin2">Kumpulkan</button><button class="btn" id="quit">Batalkan sesi</button></div></div></div>`;
  app.querySelectorAll(".opt").forEach(b=>b.onclick=()=>{S.ans[item.id]=b.dataset.o; save(); renderExam()});
  const top=()=>{const c=app.querySelector(".exam .card");if(c&&c.getBoundingClientRect().top<0)c.scrollIntoView()};
  app.querySelectorAll(".cell").forEach(b=>b.onclick=()=>{S.cur=+b.dataset.k; save(); renderExam(); top()});
  const go=d=>{S.cur=Math.min(n-1,Math.max(0,S.cur+d)); save(); renderExam(); top()};
  document.getElementById("prev").onclick=()=>go(-1);
  const nx=document.getElementById("next"); if(nx) nx.onclick=()=>go(1);
  document.getElementById("flag").onclick=()=>{S.flag[item.id]=!S.flag[item.id]; save(); renderExam()};
  for(const id of ["fin","fin2"]){const b=document.getElementById(id); if(b) b.onclick=confirmFinish}
  document.getElementById("quit").onclick=()=>{ if(confirm("Batalkan sesi ini? Jawaban tidak disimpan.")){S=null; localStorage.removeItem("skb_active"); renderHome(); scrollTo(0,0)} };
  tick(); clearInterval(timerH); timerH=setInterval(tick,1000);
}
function tick(){
  const els=document.querySelectorAll("[data-timer]"); if(!els.length||!S) return;
  const elapsed=(Date.now()-S.started)/1000;
  if(S.endAt){ const left=(S.endAt-Date.now())/1000; els.forEach(el=>{el.textContent=fmtT(left); el.classList.toggle("low",left<300)});
    if(left<=0){ clearInterval(timerH); finish(true); return } }
  else els.forEach(el=>el.textContent=fmtT(elapsed));
  const ans=Object.keys(S.ans).length, target=R.durasi_menit*60/R.n_soal;
  const p=document.getElementById("pace"); if(p) p.textContent=ans?`Tempo rata-rata ${Math.round(elapsed/ans)} dtk/soal (target ±${Math.round(target)})`:"";
}
function confirmFinish(){
  const n=S.qs.length, ans=Object.keys(S.ans).length, fl=Object.values(S.flag).filter(Boolean).length;
  const d=document.createElement("div"); d.className="modal"; d.setAttribute("role","dialog"); d.setAttribute("aria-modal","true");
  d.innerHTML=`<div class="card"><h3 style="margin-top:0;font-size:22px">Kumpulkan jawaban?</h3><p>Dijawab <b>${ans}</b> dari ${n} · ragu-ragu <b>${fl}</b> · kosong <b>${n-ans}</b>.</p>
   ${n-ans?`<p class="small">Soal kosong bernilai 0, sama dengan salah. Sebaiknya isi semua.</p>`:""}<div class="navbtns"><button class="btn" id="mBack">Kembali</button><button class="btn primary" id="mOk">Kumpulkan</button></div></div>`;
  document.body.appendChild(d); d.querySelector("#mOk").focus(); d.querySelector("#mBack").onclick=()=>d.remove(); d.querySelector("#mOk").onclick=()=>{d.remove(); finish(false)};
}
async function finish(auto){
  clearInterval(timerH);
  const per={}, salah=[]; let benar=0,kosong=0;
  const qh=LS.get("skb_qhist",{}), seen=LS.get("skb_seen",{});
  for(const x of S.qs){ const Q=BYID[x.id], a=S.ans[x.id], ok=a===Q.kunci;
    const g=per[Q.modul]||(per[Q.modul]={n:0,benar:0}); g.n++; if(ok){g.benar++;benar++} else if(!a) kosong++; else salah.push(x.id);
    if(!ok&&!a) salah.push(x.id);
    qh[x.id]={last:ok,n:(qh[x.id]?.n||0)+1}; seen[x.id]=(seen[x.id]||0)+1; }
  LS.set("skb_qhist",qh); LS.set("skb_seen",seen);
  const n=S.qs.length, skor=benar*R.benar, maks=n*R.benar;
  const res={id:S.id,mode:S.mode,started_at:new Date(S.started).toISOString(),finished_at:new Date().toISOString(),n_soal:n,
    durasi_detik:Math.round((Date.now()-S.started)/1000),benar,salah:n-benar-kosong,kosong,skor,skor_maks:maks,per_modul:per,salah_ids:[...new Set(salah)],auto,paket:S.paket||null};
  const hist=LS.get("skb_history",[]);
  if(res.paket){const prev=hist.filter(h=>h.mode==="tryout"&&+h.paket===res.paket); res._prev=prev.length?prev[prev.length-1].skor:((SNAP.per_paket||{})[res.paket]||{}).last??null;}
  const {_prev,...store}=res; hist.push(store); LS.set("skb_history",hist);
  const done=S; S=null; localStorage.removeItem("skb_active");
  const saved=await apiPost("/api/attempts",store); if(!saved) queuePost("/api/attempts",store);
  renderResult(done,res,saved); scrollTo(0,0);
}
function renderResult(sess,res,saved){
  const nilai=100*res.skor/res.skor_maks, skd=D.snapshot.best_skd;
  const akhir=t=>(t/5.5*0.4+nilai*0.6).toFixed(2);
  const rows=MODS.filter(m=>res.per_modul[m.key]).map(m=>{const g=res.per_modul[m.key],p=100*g.benar/g.n;
    return `<tr><td>${esc(m.nama)}</td><td class="n">${g.benar}/${g.n}</td><td style="width:40%;min-width:90px"><div class="bar"><span style="width:${p}%"></span></div></td><td class="n">${p.toFixed(0)}%</td></tr>`}).join("");
  app.innerHTML=`<header class="res-hero"><div class="sun"><span class="sun-n">${res.skor}</span><span class="sun-l">dari ${res.skor_maks}</span></div>
   <div><p class="eyebrow"><span>Hasil</span><span>${res.auto?"Waktu habis · dikumpulkan otomatis":"Selesai"}</span></p><h1>${esc(sess.title)}</h1>
   <p class="small">${saved?"Tersimpan ke database dashboard.":"Disimpan di browser perangkat ini."}</p></div></header>
   <div class="tiles"><div class="card"><div class="small">Nilai SKB (skala 100)</div><div class="big">${nilai.toFixed(1)}</div></div>
    <div class="card"><div class="small">Benar · Salah · Kosong</div><div class="big">${res.benar} · ${res.salah} · ${res.kosong}</div></div>
    <div class="card"><div class="small">Durasi</div><div class="big">${fmtT(res.durasi_detik)}</div></div></div>
   ${res.paket?`<div class="callout" style="margin-bottom:12px"><b>Paket ${res.paket}</b> · ${res._prev!=null?`percobaan sebelumnya ${res._prev} → sekarang ${res.skor} <span class="${res.skor>=res._prev?"delta-up":"delta-down"}">(${res.skor>=res._prev?"+":""}${res.skor-res._prev})</span>. Skor ulangan cenderung naik karena soalnya sudah pernah dilihat; ukur kemajuan terutama dari paket yang <b>belum</b> pernah dikerjakan.`:"percobaan pertama pada paket ini, jadi skor ini ukuran kemampuan yang paling jujur."}
     ${(()=>{const nx=Object.keys(D.paket).map(Number).find(k=>k!==res.paket&&paketStat(k).n===0); return nx?`<div class="small" style="margin-top:6px">Saran: bahas soal yang salah di bawah, lalu kerjakan <b>Paket ${nx}</b> pada sesi berikutnya.</div>`:""})()}</div>`:""}
   ${sess.mode==="tryout"?`<div class="card pop"><b>Proyeksi nilai akhir</b> = SKD/5,5×40% + SKB×60%:
     dengan SKD terbaik ${skd} → <b>${akhir(skd)}</b>; dengan target SKD ${D.personal.target_skd} → <b>${akhir(D.personal.target_skd)}</b>.
     <div class="small">Proyeksi kasar dari tryout latihan, bukan prediksi resmi. Peringkat akhir bergantung pada nilai peserta lain.</div></div>`:""}
   ${sec("01","Per modul","科目")}<div class="card"><div class="scroll"><table>${rows}</table></div></div>
   ${sec("02","Pembahasan","解説")}<div class="navbtns"><button class="btn" data-f="all">Semua</button><button class="btn" data-f="wrong">Salah & kosong (${res.salah+res.kosong})</button><button class="btn" data-f="flag">Ragu-ragu</button><a class="btn primary" href="#" id="home">Kembali ke beranda</a></div>
   <div id="rev" class="rev"></div>`;
  const rev=f=>{app.querySelectorAll("[data-f]").forEach(b=>b.classList.toggle("primary",b.dataset.f===f));
    document.getElementById("rev").innerHTML=sess.qs.map((x,k)=>{const Q=BYID[x.id],a=sess.ans[x.id],ok=a===Q.kunci;
     if(f==="wrong"&&ok) return ""; if(f==="flag"&&!sess.flag[x.id]) return "";
     const L=o=>"ABCDE"[x.perm.indexOf(o)];
     return `<div class="card" style="margin-top:12px"><div class="small mono">No. ${k+1} · ${esc(MODNAME[Q.modul])} · ${esc(Q.topik)}</div><p style="font-weight:700;font-size:16px">${esc(Q.soal)}</p>
      <div class="opts">${x.perm.map(o=>`<div class="${o===Q.kunci?"ok":a===o?"bad":""}">${L(o)}. ${esc(Q.opsi[o])}${o===Q.kunci?" ✓":a===o?" ✕ (jawaban Anda)":""}</div>`).join("")}</div>
      ${a?"":`<div class="bad">Tidak dijawab</div>`}<div class="expl">${esc(Q.pembahasan)}<div class="small">Rujukan: ${esc(Q.ref)}</div></div></div>`}).join("")||`<p class="small">Tidak ada.</p>`};
  app.querySelectorAll("[data-f]").forEach(b=>b.onclick=()=>rev(b.dataset.f)); rev("wrong");
  document.getElementById("home").onclick=e=>{e.preventDefault(); renderHome(); scrollTo(0,0)};
}
document.addEventListener("keydown",e=>{ if(!S||e.target.tagName==="INPUT"||e.target.tagName==="SELECT"||document.querySelector(".modal")||e.metaKey||e.ctrlKey||e.altKey) return;
  const k=e.key.toUpperCase(), item=S.qs[S.cur];
  if("ABCDE".includes(k)&&k.length===1){ if(S.feedback&&S.ans[item.id]) return; S.ans[item.id]=item.perm["ABCDE".indexOf(k)]; save(); renderExam() }
  else if(e.key==="ArrowRight"&&S.cur<S.qs.length-1){S.cur++; save(); renderExam()}
  else if(e.key==="ArrowLeft"&&S.cur>0){S.cur--; save(); renderExam()}
  else if(k==="R"){S.flag[item.id]=!S.flag[item.id]; save(); renderExam()} });
// pastikan sesi lama masih valid (bank berubah)
if(S && !S.qs.every(x=>BYID[x.id])){S=null; localStorage.removeItem("skb_active")}
S?renderExam():renderHome();
(async()=>{ await showSync(); const s=await apiGet("/api/state"); if(s){SNAP=s; if(!S) renderHome();} })();
</script></body></html>"""
