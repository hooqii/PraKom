"""Bangun out/belajar.html dan out/tryout.html (statis, data tertanam, sinkron opsional via run.py serve)."""
import html
import json

from . import skb
from .config import OUT, PERSONAL
from .web import BASE_CSS, NAV_CSS, SYNC_JS, nav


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
              "official": skb.OFFICIAL, "unverified": skb.UNVERIFIED, "per_modul": per}
    OUT.mkdir(exist_ok=True)
    b = (BELAJAR.replace("/*__CSS__*/", BASE_CSS + NAV_CSS).replace("<!--__NAV__-->", nav("belajar"))
         .replace("/*__SYNC__*/", SYNC_JS)
         .replace("/*__DATA__*/null", _embed(dict(common, materi=materi))))
    (OUT / "belajar.html").write_text(b, encoding="utf-8")
    t = (TRYOUT.replace("/*__CSS__*/", BASE_CSS + NAV_CSS).replace("<!--__NAV__-->", nav("tryout"))
         .replace("/*__SYNC__*/", SYNC_JS)
         .replace("/*__DATA__*/null", _embed(dict(common, bank=bank, snapshot=snap, paket=paket))))
    (OUT / "tryout.html").write_text(t, encoding="utf-8")
    return [OUT / "belajar.html", OUT / "tryout.html"], per


BELAJAR = r"""<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Belajar SKB Prakom BPS</title><style>/*__CSS__*/
.layout{display:grid;grid-template-columns:250px 1fr;gap:20px;align-items:start}
@media(max-width:820px){.layout{grid-template-columns:1fr}}
.side{position:sticky;top:12px}
.side .mod{display:block;padding:8px 10px;border-radius:8px;text-decoration:none;font-weight:600;font-size:13.5px;color:var(--text-secondary);border:1px solid transparent}
.side .mod.on{background:var(--surface-1);border-color:var(--border);color:var(--text-primary)}
.side .toc a{display:block;font-size:12.5px;color:var(--text-secondary);text-decoration:none;padding:2px 10px 2px 18px}
.side .toc a:hover{color:var(--text-primary)}
.doc{max-width:760px}.doc p,.doc li{font-size:14.5px}.doc h2{border-top:1px solid var(--grid);padding-top:18px}
.doc .tbl{overflow-x:auto;margin:8px 0 14px}.doc table{font-size:13px}.doc th{background:var(--surface-2)}
.doc h2#jebakan-soal-yang-sering-muncul{color:var(--bad-text)}
.info td:first-child{white-space:nowrap;font-weight:600}
.pill{font-size:11px;padding:1px 7px;border-radius:99px;font-weight:700}
.pill.ok{background:rgba(10,172,35,.14);color:var(--ok-text)}.pill.warn{background:rgba(251,179,21,.2);color:#8a5a00}
</style></head><body><div class="viz-root"><!--__NAV__--><div class="wrap"><div class="layout">
<aside class="side" id="side"></aside><main class="doc" id="doc"></main></div></div></div>
<script>/*__SYNC__*/
const D=/*__DATA__*/null;
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function render(){
  const key=(location.hash.slice(1)||"info");
  const side=document.getElementById("side"), doc=document.getElementById("doc");
  let s=`<a class="mod ${key==="info"?"on":""}" href="#info">Info SKB Prakom BPS 2026</a>`;
  for(const m of D.materi){
    s+=`<a class="mod ${key===m.key?"on":""}" href="#${m.key}">${esc(m.judul)}</a>`;
    if(key===m.key) s+=`<div class="toc">${m.toc.map(([a,t])=>`<a href="#${m.key}" data-anchor="${a}">${esc(t)}</a>`).join("")}</div>`;
  }
  s+=`<p class="small" style="padding:10px">Suplemen Infrastruktur TI dan SI & Multimedia tidak ada di folder SKB_Materi; tersedia hanya sebagai soal latihan berlabel <b>suplemen</b>.</p>`;
  side.innerHTML=s;
  side.querySelectorAll("[data-anchor]").forEach(a=>a.onclick=e=>{e.preventDefault();document.getElementById(a.dataset.anchor)?.scrollIntoView({behavior:"smooth"})});
  if(key==="info"){
    const R=D.rules;
    doc.innerHTML=`<h1>SKB Pranata Komputer Ahli Pertama · BPS 2026</h1>
    <p class="sub">Ringkasan ketentuan terbaru dan cara memakai materi ini. Label <span class="pill ok">RESMI</span> = dari dokumen/API resmi; <span class="pill warn">BELUM TERVERIFIKASI</span> = dikutip pihak ketiga.</p>
    <div class="card"><table class="info">${D.official.map(([k,v,s])=>`<tr><td>${esc(k)} <span class="pill ok">RESMI</span></td><td>${esc(v)}<div class="small">${esc(s)}</div></td></tr>`).join("")}
    ${D.unverified.map(([k,v,s])=>`<tr><td>${esc(k)} <span class="pill warn">BELUM TERVERIFIKASI</span></td><td>${esc(v)}<div class="small">${esc(s)}</div></td></tr>`).join("")}</table></div>
    <h2>Cara belajar yang disarankan</h2>
    <ol><li><b>Baca ringkasan per modul</b> (menu kiri), terutama bagian <i>Jebakan soal yang sering muncul</i>.</li>
    <li><b>Latihan per modul</b> di halaman Tryout (umpan balik langsung + pembahasan) sampai akurasi ≥ 80%.</li>
    <li><b>Kerjakan Paket 1–${D.n_paket}</b> di halaman Tryout: tiap paket ${R.n_soal} soal / ${R.durasi_menit} menit seperti CAT, tanpa soal yang berulang antarpaket. Satu paket per sesi, beri jeda 1–2 hari untuk membahas soal yang salah sebelum paket berikutnya. Target tempo ±${Math.round(R.durasi_menit*60/R.n_soal)} detik/soal.</li>
    <li><b>Ulangi soal yang salah</b> (mode khusus di Tryout) dan baca ulang halaman modul yang dirujuk.</li>
    <li>Pantau tren skor dan proyeksi nilai akhir di <a href="dashboard.html">Dashboard</a>.</li></ol>
    <h2>Komposisi bank soal & paket</h2><div class="card"><table><tr><th>Bidang (uraian tugas SSCASN)</th><th>Materi</th><th class="n">Soal di bank</th><th class="n">Per paket</th><th>Sumber</th></tr>
    ${D.modules.map(m=>`<tr><td>${esc(m.bidang)}</td><td>${esc(m.nama)}</td><td class="n">${D.per_modul[m.key]}</td><td class="n">${m.blueprint}</td><td>${m.sumber==="modul"?"Modul Pusdiklat BPS 2022 (folder Anda)":"Pengetahuan umum TI & regulasi SPBE — verifikasi"}</td></tr>`).join("")}
    <tr><td colspan="2"><b>Total</b></td><td class="n"><b>${Object.values(D.per_modul).reduce((a,b)=>a+b,0)}</b></td><td class="n"><b>${D.modules.reduce((a,m)=>a+m.blueprint,0)}</b></td><td>${D.n_paket} paket tetap, saling lepas</td></tr></table>
    <p class="small">${esc(R.status)} ${esc(R.konversi)} Distribusi soal per modul adalah asumsi, bukan kisi-kisi resmi.</p></div>`;
  } else {
    const m=D.materi.find(x=>x.key===key); if(!m){location.hash="info";return}
    doc.innerHTML=`<h1>${esc(m.judul)}</h1><p><a class="btn primary" href="tryout.html#latihan=${m.key}">Latihan soal modul ini (${D.per_modul[m.key]} soal) →</a></p>${m.html}
    <p style="margin-top:28px"><a class="btn primary" href="tryout.html#latihan=${m.key}">Latihan soal modul ini →</a></p>`;
  }
  window.scrollTo(0,0);
}
window.addEventListener("hashchange",render); render(); showSync();
</script></body></html>"""


TRYOUT = r"""<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tryout SKB Prakom BPS</title><style>/*__CSS__*/
.home{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}
.home .card h3{margin-top:0}
.exam{display:grid;grid-template-columns:1fr 300px;gap:16px;align-items:start}
@media(max-width:860px){.exam{grid-template-columns:1fr}}
.qhead{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px}
.qtext{font-size:16px;line-height:1.6;margin:6px 0 14px}
.opt{display:flex;gap:10px;align-items:flex-start;width:100%;text-align:left;font:inherit;font-size:15px;padding:10px 12px;margin:6px 0;border:1px solid var(--border);border-radius:8px;background:var(--surface-1);color:var(--text-primary);cursor:pointer}
.opt:hover{border-color:var(--axis)}.opt .l{font-weight:700;min-width:22px}
.opt.sel{border-color:var(--series-1);background:var(--sel)}
.opt.right{border-color:var(--good);background:rgba(10,172,35,.10)}.opt.wrong{border-color:var(--critical);background:rgba(220,60,61,.08)}
.timer{font-size:22px;font-weight:700;font-variant-numeric:tabular-nums}
.timer.low{color:var(--critical)}
.grid{display:grid;grid-template-columns:repeat(10,1fr);gap:4px}
.cell{font:inherit;font-size:12px;font-weight:600;padding:6px 0;border-radius:6px;border:1px solid var(--border);background:var(--surface-1);color:var(--text-secondary);cursor:pointer;position:relative}
.cell.ans{background:var(--series-1);border-color:var(--series-1);color:#fff}
.cell.flag{background:var(--warning);border-color:var(--warning);color:#0b0b0b}
.cell.cur{outline:2px solid var(--text-primary);outline-offset:1px}
.legend{display:flex;gap:10px;flex-wrap:wrap;font-size:12px;color:var(--text-secondary);margin:8px 0}
.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;vertical-align:-2px;margin-right:4px;border:1px solid var(--border)}
.navbtns{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.expl{margin-top:12px;padding:12px;border-radius:8px;background:var(--surface-2);font-size:14px}
.big{font-size:34px;font-weight:700;font-variant-numeric:tabular-nums;line-height:1.1}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:12px 0}
.bar{height:8px;border-radius:4px;background:var(--grid);overflow:hidden}.bar>span{display:block;height:100%;background:var(--series-1)}
.modal{position:fixed;inset:0;background:rgba(0,0,0,.45);display:flex;align-items:center;justify-content:center;z-index:10}
.modal .card{max-width:440px;width:92%}
.ok{color:var(--ok-text);font-weight:700}.bad{color:var(--bad-text);font-weight:700}
label.chk{display:flex;gap:8px;align-items:center;margin:4px 0}
select,input[type=number],input[type=date]{font:inherit;padding:6px 8px;border-radius:6px;border:1px solid var(--border);background:var(--surface-1);color:var(--text-primary)}
.kbd{font-size:11px;border:1px solid var(--border);border-radius:4px;padding:0 4px}
.paket{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:8px 0 18px}
.paket .card{display:flex;flex-direction:column;gap:6px}
.paket .card.done{border-color:var(--series-1)}
.paket h3{margin:0;font-size:16px}.paket .st{font-size:12.5px;color:var(--text-secondary);flex:1}
.paket .sc{font-size:22px;font-weight:700;font-variant-numeric:tabular-nums}
.delta-up{color:var(--ok-text);font-weight:700}.delta-down{color:var(--bad-text);font-weight:700}
</style></head><body><div class="viz-root"><!--__NAV__--><div class="wrap" id="app"></div></div>
<script>/*__SYNC__*/
const D=/*__DATA__*/null;
const R=D.rules, MODS=D.modules, MODNAME=Object.fromEntries(MODS.map(m=>[m.key,m.nama]));
const BYID=Object.fromEntries(D.bank.map(q=>[q.id,q]));
const app=document.getElementById("app");
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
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
  S.paket=k||null; save(); renderExam();
}
function startLatihan(mods,n,timed,fresh){
  let pool=D.bank.filter(q=>mods.includes(q.modul));
  if(fresh){const done=donePaket(); pool=pool.filter(q=>!PAKET_OF[q.id]||done.includes(PAKET_OF[q.id]));
    if(!pool.length){alert("Belum ada paket yang selesai dikerjakan, jadi semua soal masih 'segar' untuk tryout.\n\nKerjakan satu paket dulu, atau hapus centang \"Jaga paket yang belum dikerjakan tetap segar\" untuk latihan dari seluruh bank.");return}}
  const ids=pick(pool,Math.min(n,pool.length)).map(q=>q.id);
  S=makeSession("latihan",ids,{feedback:true,minutes:timed?Math.ceil(ids.length*R.durasi_menit/R.n_soal):null,title:"Latihan: "+mods.map(k=>MODNAME[k]).join(", ")}); renderExam();
}
function wrongIds(){ // soal yang pernah salah dan belum dijawab benar sesudahnya
  const h=LS.get("skb_qhist",{}); return Object.keys(h).filter(id=>h[id].last===false && BYID[id]);
}
function startUlang(){const ids=shuffle(wrongIds()).slice(0,40); if(!ids.length){alert("Belum ada soal yang salah. Kerjakan latihan/simulasi dulu.");return}
  S=makeSession("ulang",ids,{feedback:true,title:"Ulangi soal yang salah"}); renderExam();}

let S=LS.get("skb_active",null), timerH=null;

// ---------------------------------------------------------------- beranda
function renderHome(){
  clearInterval(timerH);
  const hist=LS.get("skb_history",[]); const tr=hist.filter(h=>h.mode==="tryout");
  const wr=wrongIds().length;
  const modChecks=MODS.map(m=>`<label class="chk"><input type="checkbox" name="m" value="${m.key}"> ${esc(m.nama)} <span class="small">(${D.per_modul[m.key]})</span></label>`).join("");
  const PK=Object.keys(D.paket||{}).map(Number);
  const pCards=PK.map(k=>{const st=paketStat(k);
    return `<div class="card ${st.n?"done":""}"><h3>Paket ${k}</h3>
      <div class="st">${st.n?`Dikerjakan ${st.n}× · terakhir ${st.last}/${R.skor_maks}`:"Belum dikerjakan"}</div>
      <div class="sc">${st.best!=null?st.best:"—"}<span class="small"> ${st.best!=null?"terbaik":""}</span></div>
      <button class="btn ${st.n?"":"primary"}" data-paket="${k}">${st.n?"Ulangi":"Kerjakan"} Paket ${k}</button></div>`}).join("");
  app.innerHTML=`<h1>Tryout SKB Pranata Komputer</h1><p class="sub">Simulasi gaya CAT BKN · ${PK.length} paket berbeda, masing-masing ${R.n_soal} soal / ${R.durasi_menit} menit · benar +${R.benar}, salah/kosong ${R.salah}.</p>
  <h2>Paket tryout</h2>
  <p class="small">Tiap paket berisi soal yang berbeda (tidak ada soal yang sama antarpaket) dengan kisi-kisi yang sama: ${MODS.map(m=>`${esc(m.nama.replace(" (suplemen)",""))} ${m.blueprint}`).join(" · ")}. Komposisi paket tetap, sehingga skor ulangan pada paket yang sama dapat dibandingkan. Urutan soal dan opsi tetap diacak setiap percobaan.</p>
  <div class="paket">${pCards}</div>
  <div class="home">
   <div class="card"><h3>Aturan simulasi (seperti CAT)</h3>
     <ul class="small"><li>Tidak ada umpan balik sampai selesai. Tandai <b>ragu-ragu</b> lalu kembali lewat grid nomor.</li>
     <li>Tidak ada pengurangan nilai → <b>jawab semua soal</b>.</li><li>Waktu habis = otomatis dikumpulkan. Aman bila halaman tertutup/ter-refresh.</li>
     <li>Topik soal disembunyikan selama ujian.</li><li class="small">${esc(R.status)}</li></ul>
     <p class="small">Sudah menyelesaikan kelima paket? <b>Simulasi acak</b> mengambil ${R.n_soal} soal dengan kisi-kisi yang sama dari seluruh bank, mengutamakan soal yang paling jarang Anda lihat.</p>
     <button class="btn" id="bTry">Simulasi acak</button></div>
   <div class="card"><h3>Latihan per modul</h3>${modChecks}
     <p style="margin:8px 0">Jumlah soal <select id="nL">${[10,20,35,50,85].map(v=>`<option>${v}</option>`).join("")}</select>
     <label class="chk"><input type="checkbox" id="tL"> Pakai batas waktu (tempo CAT)</label></p>
     <p class="small">Umpan balik & pembahasan langsung setelah tiap jawaban.</p><label class="chk"><input type="checkbox" id="fL" checked> Jaga paket yang belum dikerjakan tetap segar</label>
     <p class="small" id="fLnote"></p><button class="btn primary" id="bLat">Mulai latihan</button></div>
   <div class="card"><h3>Ulangi soal yang salah</h3><p><span class="big">${wr}</span> soal</p><p class="small">Soal yang terakhir kali dijawab salah. Hilang dari daftar setelah dijawab benar.</p>
     <button class="btn" id="bUl" ${wr?"":"disabled"}>Mulai ulang</button></div>
   <div class="card"><h3>Catat skor tryout SKD</h3><p class="small">Dipakai untuk proyeksi nilai akhir di dashboard (terbaik saat ini: ${D.snapshot.best_skd}).</p>
     <p>TWK <input type="number" id="twk" min="0" max="150" style="width:70px"> TIU <input type="number" id="tiu" min="0" max="175" style="width:70px"> TKP <input type="number" id="tkp" min="0" max="225" style="width:70px"></p>
     <button class="btn" id="bSkd">Simpan skor SKD</button> <span class="small" id="skdMsg"></span></div>
  </div>
  <h2>Riwayat di perangkat ini</h2><div class="card">${hist.length?`<table><tr><th>Waktu</th><th>Mode</th><th>Paket</th><th class="n">Benar</th><th class="n">Skor</th><th class="n">Nilai /100</th><th class="n">Durasi</th></tr>
   ${hist.slice().reverse().slice(0,15).map(h=>`<tr><td>${new Date(h.finished_at).toLocaleString("id-ID")}</td><td>${esc(h.mode)}</td><td>${h.paket?"P"+h.paket:h.mode==="tryout"?"acak":"–"}</td><td class="n">${h.benar}/${h.n_soal}</td><td class="n">${h.skor}/${h.skor_maks}</td><td class="n">${(100*h.skor/h.skor_maks).toFixed(1)}</td><td class="n">${fmtT(h.durasi_detik)}</td></tr>`).join("")}</table>`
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
  const m=location.hash.match(/latihan=(\w+)/); if(m){const cb=document.querySelector(`input[name=m][value=${m[1]}]`); if(cb){cb.checked=true; cb.closest(".card").scrollIntoView()} history.replaceState(null,"",location.pathname)}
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
    return `<button class="${cls}" data-o="${orig}" ${showFb?"disabled":""}><span class="l">${L}.</span><span>${esc(Q.opsi[orig])}</span></button>`}).join("");
  const answered=Object.keys(S.ans).length, flagged=Object.values(S.flag).filter(Boolean).length;
  app.innerHTML=`<div class="exam"><div class="card">
    <div class="qhead"><span class="badge">${esc(S.title)}</span><span class="small">${S.feedback?esc(MODNAME[Q.modul])+(Q.suplemen?" · suplemen":""):"CAT · topik disembunyikan"}</span></div>
    <div class="small">Soal ${i+1} dari ${n}</div><div class="qtext">${esc(Q.soal)}</div>${opts}
    ${showFb?`<div class="expl"><span class="${chosen===Q.kunci?"ok":"bad"}">${chosen===Q.kunci?"✓ Benar":"✕ Salah"}</span> — kunci: ${"ABCDE"[item.perm.indexOf(Q.kunci)]}<p>${esc(Q.pembahasan)}</p><div class="small">Rujukan: ${esc(Q.ref)}</div></div>`:""}
    <div class="navbtns"><button class="btn" id="prev" ${i?"":"disabled"}>← Sebelumnya</button>
      <button class="btn" id="flag">${S.flag[item.id]?"Batalkan ragu-ragu":"Ragu-ragu"}</button>
      ${i<n-1?`<button class="btn primary" id="next">Berikutnya →</button>`:`<button class="btn primary" id="fin">Selesai</button>`}</div>
    <p class="small" style="margin-top:10px">Pintasan: <span class="kbd">A</span>–<span class="kbd">E</span> pilih · <span class="kbd">←</span><span class="kbd">→</span> pindah · <span class="kbd">R</span> ragu-ragu</p></div>
   <div class="card"><div class="small">${S.endAt?"Sisa waktu":"Waktu berjalan"}</div><div class="timer" id="timer"></div>
    <div class="small" id="pace"></div>
    <div class="legend"><span><i style="background:var(--series-1)"></i>Dijawab ${answered}</span><span><i style="background:var(--warning)"></i>Ragu ${flagged}</span><span><i></i>Kosong ${n-answered}</span></div>
    <div class="grid">${S.qs.map((x,k)=>`<button class="cell ${S.flag[x.id]?"flag":S.ans[x.id]?"ans":""} ${k===i?"cur":""}" data-k="${k}" aria-label="Soal ${k+1}${S.ans[x.id]?" dijawab":""}${S.flag[x.id]?" ragu":""}">${k+1}</button>`).join("")}</div>
    <div class="navbtns"><button class="btn primary" id="fin2">Kumpulkan</button><button class="btn" id="quit">Batalkan sesi</button></div></div></div>`;
  app.querySelectorAll(".opt").forEach(b=>b.onclick=()=>{S.ans[item.id]=b.dataset.o; save(); renderExam()});
  app.querySelectorAll(".cell").forEach(b=>b.onclick=()=>{S.cur=+b.dataset.k; save(); renderExam()});
  const go=d=>{S.cur=Math.min(n-1,Math.max(0,S.cur+d)); save(); renderExam()};
  document.getElementById("prev").onclick=()=>go(-1);
  const nx=document.getElementById("next"); if(nx) nx.onclick=()=>go(1);
  document.getElementById("flag").onclick=()=>{S.flag[item.id]=!S.flag[item.id]; save(); renderExam()};
  for(const id of ["fin","fin2"]){const b=document.getElementById(id); if(b) b.onclick=confirmFinish}
  document.getElementById("quit").onclick=()=>{ if(confirm("Batalkan sesi ini? Jawaban tidak disimpan.")){S=null; localStorage.removeItem("skb_active"); renderHome()} };
  tick(); clearInterval(timerH); timerH=setInterval(tick,1000);
}
function tick(){
  const el=document.getElementById("timer"); if(!el||!S) return;
  const elapsed=(Date.now()-S.started)/1000;
  if(S.endAt){ const left=(S.endAt-Date.now())/1000; el.textContent=fmtT(left); el.classList.toggle("low",left<300);
    if(left<=0){ clearInterval(timerH); finish(true); return } }
  else el.textContent=fmtT(elapsed);
  const ans=Object.keys(S.ans).length, target=R.durasi_menit*60/R.n_soal;
  const p=document.getElementById("pace"); if(p) p.textContent=ans?`Tempo rata-rata ${Math.round(elapsed/ans)} dtk/soal (target ±${Math.round(target)})`:"";
}
function confirmFinish(){
  const n=S.qs.length, ans=Object.keys(S.ans).length, fl=Object.values(S.flag).filter(Boolean).length;
  const d=document.createElement("div"); d.className="modal";
  d.innerHTML=`<div class="card"><h3 style="margin-top:0">Kumpulkan jawaban?</h3><p>Dijawab <b>${ans}</b> dari ${n} · ragu-ragu <b>${fl}</b> · kosong <b>${n-ans}</b>.</p>
   ${n-ans?`<p class="small">Soal kosong bernilai 0, sama dengan salah. Sebaiknya isi semua.</p>`:""}<div class="navbtns"><button class="btn" id="mBack">Kembali</button><button class="btn primary" id="mOk">Kumpulkan</button></div></div>`;
  document.body.appendChild(d); d.querySelector("#mBack").onclick=()=>d.remove(); d.querySelector("#mOk").onclick=()=>{d.remove(); finish(false)};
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
  renderResult(done,res,saved);
}
function renderResult(sess,res,saved){
  const nilai=100*res.skor/res.skor_maks, skd=D.snapshot.best_skd;
  const akhir=t=>(t/5.5*0.4+nilai*0.6).toFixed(2);
  const rows=MODS.filter(m=>res.per_modul[m.key]).map(m=>{const g=res.per_modul[m.key],p=100*g.benar/g.n;
    return `<tr><td>${esc(m.nama)}</td><td class="n">${g.benar}/${g.n}</td><td style="width:40%"><div class="bar"><span style="width:${p}%"></span></div></td><td class="n">${p.toFixed(0)}%</td></tr>`}).join("");
  app.innerHTML=`<h1>Hasil ${esc(sess.title)}</h1><p class="sub">${res.auto?"Waktu habis — dikumpulkan otomatis. ":""}${saved?"Tersimpan ke database dashboard.":"Disimpan di browser perangkat ini."}</p>
   <div class="tiles"><div class="card"><div class="small">Skor</div><div class="big">${res.skor}<span class="small"> / ${res.skor_maks}</span></div></div>
    <div class="card"><div class="small">Nilai SKB (skala 100)</div><div class="big">${nilai.toFixed(1)}</div></div>
    <div class="card"><div class="small">Benar · Salah · Kosong</div><div class="big">${res.benar} · ${res.salah} · ${res.kosong}</div></div>
    <div class="card"><div class="small">Durasi</div><div class="big">${fmtT(res.durasi_detik)}</div></div></div>
   ${res.paket?`<div class="card" style="margin-bottom:10px"><b>Paket ${res.paket}</b> · ${res._prev!=null?`percobaan sebelumnya ${res._prev} → sekarang ${res.skor} <span class="${res.skor>=res._prev?"delta-up":"delta-down"}">(${res.skor>=res._prev?"+":""}${res.skor-res._prev})</span>. Skor ulangan cenderung naik karena soalnya sudah pernah dilihat; ukur kemajuan terutama dari paket yang <b>belum</b> pernah dikerjakan.`:"percobaan pertama pada paket ini, jadi skor ini ukuran kemampuan yang paling jujur."}
     ${(()=>{const nx=Object.keys(D.paket).map(Number).find(k=>k!==res.paket&&paketStat(k).n===0); return nx?`<div class="small" style="margin-top:6px">Saran: bahas soal yang salah di bawah, lalu kerjakan <b>Paket ${nx}</b> pada sesi berikutnya.</div>`:""})()}</div>`:""}
   ${sess.mode==="tryout"?`<div class="card"><b>Proyeksi nilai akhir</b> = SKD/5,5×40% + SKB×60%:
     dengan SKD terbaik ${skd} → <b>${akhir(skd)}</b>; dengan target SKD ${D.personal.target_skd} → <b>${akhir(D.personal.target_skd)}</b>.
     <div class="small">Proyeksi kasar dari tryout latihan, bukan prediksi resmi. Peringkat akhir bergantung pada nilai peserta lain.</div></div>`:""}
   <h2>Per modul</h2><div class="card"><table>${rows}</table></div>
   <h2>Pembahasan</h2><div class="navbtns"><button class="btn" data-f="all">Semua</button><button class="btn" data-f="wrong">Salah & kosong (${res.salah+res.kosong})</button><button class="btn" data-f="flag">Ragu-ragu</button><a class="btn primary" href="#" id="home">Kembali ke beranda</a></div>
   <div id="rev"></div>`;
  const rev=f=>{document.getElementById("rev").innerHTML=sess.qs.map((x,k)=>{const Q=BYID[x.id],a=sess.ans[x.id],ok=a===Q.kunci;
     if(f==="wrong"&&ok) return ""; if(f==="flag"&&!sess.flag[x.id]) return "";
     const L=o=>"ABCDE"[x.perm.indexOf(o)];
     return `<div class="card" style="margin-top:10px"><div class="small">No. ${k+1} · ${esc(MODNAME[Q.modul])} · ${esc(Q.topik)}</div><p><b>${esc(Q.soal)}</b></p>
      ${x.perm.map(o=>`<div class="${o===Q.kunci?"ok":a===o?"bad":""}">${L(o)}. ${esc(Q.opsi[o])}${o===Q.kunci?" ✓":a===o?" ✕ (jawaban Anda)":""}</div>`).join("")}
      ${a?"":`<div class="bad">Tidak dijawab</div>`}<div class="expl">${esc(Q.pembahasan)}<div class="small">Rujukan: ${esc(Q.ref)}</div></div></div>`}).join("")||`<p class="small">Tidak ada.</p>`};
  app.querySelectorAll("[data-f]").forEach(b=>b.onclick=()=>rev(b.dataset.f)); rev("wrong");
  document.getElementById("home").onclick=e=>{e.preventDefault(); renderHome()};
}
document.addEventListener("keydown",e=>{ if(!S||e.target.tagName==="INPUT"||document.querySelector(".modal")) return;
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
