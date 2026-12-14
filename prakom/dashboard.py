"""Bangun out/dashboard.html (statis, tanpa dependensi) dari database."""
import glob
import json
from collections import defaultdict
from datetime import date

from . import db
from .config import (DATA, OUT, PERSONAL, QUOTA, RAW, SCHEDULE, SKB_MULTIPLIER, TARGET)
from .estimate import run as run_estimate
from .validate import best_values, check

STAGES = [
    ("applicant_count", "Memilih formasi", "Tidak dipublikasikan per formasi", "umum_applicants"),
    ("submitted_count", "Submit", "Tidak dipublikasikan per formasi", "umum_submitted"),
    ("administrative_pass_count", "Lulus administrasi", "5–8 Jan 2027 (pengumuman BPS)", "umum_admin_pass"),
    ("skd_attendance_count", "Hadir SKD", "1–7 Mar 2027 (hasil SKD, kode TH)", "umum_skd_attend"),
    ("skd_pass_count", "Lulus ambang batas SKD", "1–7 Mar 2027 (kode P/L + P)", "umum_skd_pass"),
    ("skb_count", "Peserta SKB", "1–7 Mar 2027 (kode P/L), maks 33", "umum_skb"),
]


def _province_quotas():
    files = sorted(glob.glob(str(RAW / "sscasn" / "spf_bps_*.json")))
    if not files:
        return [], None
    rows = json.load(open(files[-1], encoding="utf-8"))
    agg = defaultdict(int)
    for r in rows:
        if r.get("jabatan_kode") == TARGET["jabatan_kode"] and r.get("jenis_formasi") == "UMUM":
            agg[r["lokasi_formasi"].replace("Provinsi ", "")] += int(r["jumlah"])
    return sorted(([k, v] for k, v in agg.items()), key=lambda kv: -kv[1]), files[-1].rsplit("/", 1)[-1]


def build():
    con = db.connect()
    est = run_estimate(con, save=True)
    actual = best_values(con, "PRAKOM_ACEH_UMUM")
    issues = check(con)
    obs = db.observations(con)
    series = defaultdict(list)
    for o in obs:
        if o["scope"] in ("BPS_ALL", "NASIONAL") and o["data_status"] != "statistical_estimate":
            for f in ("applicant_count", "submitted_count"):
                if o[f] is not None:
                    series["%s:%s" % (o["scope"], f)].append(
                        {"t": o["timestamp"], "v": o[f], "src": o["source_name"], "url": o["source_url"],
                         "status": o["data_status"]})
    # satu titik per timestamp (sumber pertama; konflik tetap terlihat di tabel validasi)
    for k in series:
        seen, pts = set(), []
        for p in sorted(series[k], key=lambda p: p["t"]):
            if p["t"] not in seen:
                seen.add(p["t"])
                pts.append(p)
        series[k] = pts
    provinces, prov_file = _province_quotas()
    bench = json.load(open(DATA / "benchmark_bps2024_skb_cutoff.json", encoding="utf-8"))
    sources = []
    seen = set()
    for o in obs:
        if o["source_url"] not in seen:
            seen.add(o["source_url"])
            sources.append({"name": o["source_name"], "url": o["source_url"], "status": o["data_status"],
                            "confidence": o["confidence_level"], "timestamp": o["timestamp"],
                            "retrieved_at": o["retrieved_at"]})
    sources.append({"name": "Pengumuman BPS 2024: hasil integrasi SKD-SKB (benchmark)", "url": bench["source_url"],
                    "status": "verified_official", "confidence": "medium", "timestamp": "2025-01",
                    "retrieved_at": bench["retrieved_at"]})
    drift = [dict(r) for r in con.execute("SELECT detected_at, new_keys FROM schema_events ORDER BY id DESC")]
    payload = {
        "generated_at": db.utcnow(), "today": date.today().isoformat(),
        "quota": QUOTA, "skb_cap": SKB_MULTIPLIER * QUOTA["UMUM"], "personal": PERSONAL,
        "stages": [{"field": f, "label": l, "release": rel,
                    "actual": actual.get(f) if actual.get(f) and actual[f]["data_status"] == "verified_official" else None,
                    "reported": actual.get(f) if actual.get(f) and actual[f]["data_status"] != "verified_official" else None,
                    "est": est["metrics"][m]} for f, l, rel, m in STAGES],
        "est": est, "series": series, "provinces": provinces, "prov_file": prov_file,
        "bench": {"summary": bench["summary"], "mins": [r["skd_min"] for r in bench["per_formasi"]],
                  "caveats": bench["caveats"], "url": bench["source_url"]},
        "sources": sources, "issues": [{"level": a, "scope": b, "msg": c} for a, b, c in issues],
        "schedule": SCHEDULE, "drift": drift,
    }
    from . import skb
    from .web import page
    scon = skb.connect()
    payload["skb"] = skb.state(scon)
    scon.close()
    OUT.mkdir(exist_ok=True)
    html = page(TEMPLATE, "dashboard", DASH_CSS).replace(
        "/*__DATA__*/null", json.dumps(payload, ensure_ascii=False).replace("</", "<\\/"), 1)
    (OUT / "dashboard.html").write_text(html, encoding="utf-8")
    return OUT / "dashboard.html"


DASH_CSS = r"""
.legend{display:flex;gap:8px 16px;flex-wrap:wrap;font-size:12.5px;color:var(--text-secondary);margin:4px 0 10px;align-items:center}
.key{display:inline-block;width:18px;height:3px;vertical-align:middle;margin-right:6px}
.b-act{color:var(--text-primary)}.b-act::before{content:"";width:7px;height:7px;background:var(--accent)}
.b-est{border-style:dashed}.b-est::before{content:"≈";font-weight:700}
.b-rep::before{content:"";width:7px;height:7px;border:1.5px solid var(--accent)}
.label{color:var(--text-secondary);font-size:13px;font-weight:500}
.val{font:400 clamp(26px,3.2vw,34px)/1.1 var(--f-display);font-variant-numeric:tabular-nums;margin:8px 0 6px;letter-spacing:.01em;overflow-wrap:anywhere}
.val .unit{font:500 13px var(--f-body);color:var(--text-secondary);letter-spacing:0}
.na{font:700 18px/1.3 var(--f-body);color:var(--text-secondary)}
.est{background:repeating-linear-gradient(135deg,transparent 0 7px,var(--accent-soft) 7px 9px),var(--surface-1);border:1px dashed var(--axis)}
.grid{display:grid;gap:14px}.g3{grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr))}
.g4{grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr))}
.funnel{counter-reset:st;border-top:2px solid var(--line)}
.stage{display:grid;grid-template-columns:minmax(0,230px) minmax(0,1fr) minmax(0,1fr);gap:12px;align-items:stretch;padding:12px 0;border-bottom:1px solid var(--border)}
.stage>.name{display:grid;grid-template-columns:auto 1fr;gap:2px 14px;align-content:center}
.stage>.name::before{counter-increment:st;content:counter(st,decimal-leading-zero);grid-row:span 2;font:400 44px/1 var(--f-display);color:transparent;
 -webkit-text-stroke:1.5px var(--text-primary);align-self:center}
.stage>.name b{font-weight:900;font-size:15.5px;line-height:1.3}
.stage .card{padding:12px 16px}
@media (max-width:760px){.stage{grid-template-columns:1fr 1fr}.stage>.name{grid-column:1/-1}.stage>.name::before{font-size:34px}
 .stage .card{padding:10px 12px}}
svg{display:block;max-width:100%;overflow:visible}
svg text{fill:var(--text-secondary);font:500 11px var(--f-mono)}
svg text.lbl{font:500 12px var(--f-body)}
#tip{position:fixed;pointer-events:none;background:var(--ink);color:var(--on-ink);padding:8px 11px;font-size:12.5px;line-height:1.45;
 box-shadow:4px 4px 0 var(--accent);display:none;max-width:290px;z-index:40}
#tip .small{color:inherit;opacity:.75}
.status{display:inline-flex;gap:6px;align-items:center;font:600 11.5px var(--f-mono);letter-spacing:.06em}
.ok-line{color:var(--ok-text)}
.chart-head{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:baseline}
"""

TEMPLATE = r"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prakom BPS Aceh · Dashboard Formasi CPNS 2026</title>
<meta name="description" content="Pemantauan pelamar, estimasi persaingan, dan kesiapan SKD/SKB formasi Pranata Komputer Ahli Pertama BPS Provinsi Aceh.">
<!--__HEAD__-->
<style>/*__CSS__*/</style></head>
<body><div class="viz-root"><!--__NAV__--><main class="wrap" id="app"></main><!--__FOOT__--><div id="tip" role="tooltip"></div></div>
<script>/*__SYNC__*/
const D=/*__DATA__*/null;
const fmt=n=>n==null?"—":Number(n).toLocaleString("id-ID");
const rng=e=>`${fmt(e.p10)}–${fmt(e.p90)}`;
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const tip=document.getElementById("tip");
function showTip(ev,html){tip.innerHTML=html;tip.style.display="block";const r=tip.getBoundingClientRect();
  tip.style.left=Math.max(8,Math.min(ev.clientX+14,innerWidth-r.width-8))+"px";
  tip.style.top=(ev.clientY+r.height+28>innerHeight?ev.clientY-r.height-14:ev.clientY+14)+"px"}
function hideTip(){tip.style.display="none"}
addEventListener("scroll",hideTip,{passive:true});
const STATUS_LABEL={verified_official:"Resmi terverifikasi",official_aggregate:"Agregat resmi",independently_reported:"Dilaporkan media",community_reported:"Komunitas/pihak ketiga",statistical_estimate:"Estimasi statistik"};
const app=document.getElementById("app");
const E=D.est, M=E.metrics, I=E.inputs;
const nextRelease=D.schedule.find(s=>s[1]>=D.today);
const dShort=s=>new Date(s+"T00:00:00").toLocaleDateString("id-ID",{day:"numeric",month:"short"});
const sec=(no,title,jp)=>`<h2 class="sec"><span class="no">${no}</span><span>${title}</span><span class="jp" aria-hidden="true">${jp}</span></h2>`;

let h=`<header class="hero">
 <div class="hero-main">
  <p class="eyebrow"><span>CPNS 2026</span><span>BPS Provinsi Aceh</span><span>Applicant intelligence</span></p>
  <h1>Pranata<br>Komputer<br><span class="red">Ahli Pertama</span></h1>
  <p class="lede">Pantau jumlah pelamar, perkiraan persaingan, dan kesiapan SKD + SKB untuk satu formasi di tingkat provinsi.</p>
  <div class="legend"><span class="badge b-act">Aktual · resmi</span><span class="badge b-rep">Dilaporkan · agregat</span><span class="badge b-est">Estimasi · P10–P90</span></div>
 </div>
 <div class="hero-side"><div class="sun" role="img" aria-label="${D.quota.UMUM} kursi formasi umum"><span class="sun-n">${D.quota.UMUM}</span><span class="sun-l">kursi<br>umum</span></div>
  <div class="tategaki" aria-hidden="true">応募者分析</div></div>
 <dl class="kpis">
  <div><dt>Formasi umum</dt><dd>${D.quota.UMUM}<small>kursi</small></dd></div>
  <div><dt>Disabilitas</dt><dd>${D.quota["PENYANDANG DISABILITAS"]}<small>kursi</small></dd></div>
  <div><dt>Kursi SKB maks</dt><dd>${D.skb_cap}<small>3× kebutuhan umum</small></dd></div>
  <div>${!nextRelease?`<dt>Jadwal</dt><dd>—<small>semua tahap selesai</small></dd>`:nextRelease[0]<=D.today?`<dt>Sedang berlangsung</dt><dd>s.d. ${esc(dShort(nextRelease[1]))}<small>${esc(nextRelease[2])}</small></dd>`:`<dt>Tahap berikutnya</dt><dd>${esc(dShort(nextRelease[0]))}<small>${esc(nextRelease[2])}</small></dd>`}</div>
 </dl>
</header>
<div class="callout"><b>Status data.</b> Jumlah pelamar <i>per formasi</i> Prakom Aceh <b>tidak dipublikasikan</b> oleh SSCASN/BKN selama pendaftaran
(API publik hanya memuat kuota). Angka aktual pertama yang realistis: <b>pengumuman hasil seleksi administrasi BPS, 5–8 Januari 2027</b>.
${nextRelease?`Tahap saat ini/berikutnya: <b>${esc(nextRelease[2])}</b> (${esc(nextRelease[0])}${nextRelease[1]!==nextRelease[0]?" s.d. "+esc(nextRelease[1]):""}).`:""}
<div class="small" style="margin-top:6px">Diperbarui ${esc(D.generated_at.replace("T"," ").replace("Z"," UTC"))}</div></div>`;

// ---- 01 funnel
h+=sec("01",`Applicant intelligence`,"応募者")+`<p class="sub">Formasi umum, ${D.quota.UMUM} kursi. Kolom tengah: angka aktual resmi bila sudah ada. Kolom kanan: estimasi model (interval 80%), dibulatkan ke 2 angka penting.</p><div class="funnel">`;
for(const s of D.stages){
  const a=s.actual, r=s.reported;
  h+=`<div class="stage"><div class="name"><b>${esc(s.label)}</b><span class="small">Rilis: ${esc(s.release)}</span></div>`;
  h+= a?`<div class="card"><span class="badge b-act">Aktual</span><div class="val">${fmt(a.value)}</div><div class="small"><a href="${esc(a.source_url)}" target="_blank" rel="noopener">${esc(a.source)}</a> · ${esc(a.timestamp)}</div></div>`
       : r?`<div class="card"><span class="badge b-rep">Dilaporkan</span><div class="val">${fmt(r.value)}</div><div class="small">${esc(r.source)} · ${esc(STATUS_LABEL[r.data_status])}</div></div>`
       : `<div class="card"><span class="badge b-act" style="opacity:.5">Aktual</span><div class="val na">Belum tersedia</div><div class="small">Belum ada angka resmi untuk formasi ini.</div></div>`;
  h+=`<div class="card est"><span class="badge b-est">Estimasi</span><div class="val">${rng(s.est)}</div><div class="small">median ≈ ${fmt(s.est.p50)}</div></div></div>`;
}
const aps=M.applicants_per_seat, topShare=M.skb_top_share;
h+=`</div><div class="grid g4" style="margin-top:18px">
<div class="card est"><span class="badge b-est">Estimasi</span><div class="label" style="margin-top:8px">Pelamar submit per kursi umum</div><div class="val">${aps.p10.toLocaleString("id-ID")}–${aps.p90.toLocaleString("id-ID")}</div><div class="small">median ≈ ${aps.p50.toLocaleString("id-ID")} : 1</div></div>
<div class="card est"><span class="badge b-est">Estimasi</span><div class="label" style="margin-top:8px">Agar masuk SKB, perlu di</div><div class="val">${Math.round(topShare.p10*100)}–${Math.round(topShare.p90*100)}%<span class="unit"> teratas</span></div><div class="small">dari peserta hadir SKD (peringkat ≤ ${D.skb_cap} & lolos ambang batas)</div></div>
<div class="card pop"><span class="badge b-act">Aktual</span><div class="label" style="margin-top:8px">Kursi SKB formasi umum</div><div class="val">${D.skb_cap}</div><div class="small">Pengumuman BPS B-2/02000/KP.100/2026 bag. VIII.3</div></div>
<div class="card"><span class="badge b-act">Aktual</span><div class="label" style="margin-top:8px">Bobot nilai akhir</div><div class="val">40 / 60</div><div class="small">40% SKD · 60% SKB (CAT BKN)</div></div></div>`;

// ---- 02 monitoring
h+=sec("02","Monitoring pelamar BPS","監視")+`<p class="sub">Agregat seluruh BPS dari rekap BKN yang dikutip media. Dipakai hanya sebagai input model, <b>bukan</b> jumlah pelamar Prakom Aceh.</p>
<div class="card"><div class="legend"><span><span class="key" style="background:var(--series-1)"></span>Memilih formasi</span><span><span class="key" style="background:var(--series-2)"></span>Submit</span></div><div id="ch1"></div>
<details><summary>Tabel data & perubahan</summary><div class="scroll" id="t1"></div></details></div>`;

// ---- 03 competition
h+=sec("03","Peta persaingan","競争")+`<div class="grid g3">
<div class="card"><b>Kuota Prakom umum per provinsi</b><p class="small" style="margin:2px 0 12px">Sumber: API SSCASN (${esc(D.prov_file||"")}). Jumlah pelamar per provinsi tidak tersedia.</p><div id="ch2"></div></div>
<div class="card"><b>Benchmark: SKD terendah peserta SKB, BPS 2024</b><p class="small" style="margin:2px 0 12px">Per formasi (n=${D.bench.summary.n_formasi}); median ${D.bench.summary.median}, IQR ${D.bench.summary.p25}–${D.bench.summary.p75}. Bukan formasi Prakom, hanya konteks.</p><div id="ch3"></div>
<details><summary>Catatan benchmark</summary><ul class="small">${D.bench.caveats.map(c=>`<li>${esc(c)}</li>`).join("")}</ul><a class="small" href="${esc(D.bench.url)}" target="_blank" rel="noopener">PDF sumber</a></details></div></div>`;

// ---- 04 kesiapan
h+=sec("04","Kesiapan SKD + SKB","準備")+`<p class="sub">Dari tryout SKB di halaman <a href="tryout.html">Tryout</a> dan skor SKD yang dicatat. Proyeksi kasar, bukan prediksi resmi.</p><div id="ready"></div>`;

// ---- 05-07
const lvlIcon={ERROR:"✕",CONFLICT:"⇄",WARN:"!",INFO:"i"};
h+=sec("05","Validasi","検証")+`<div class="card">${D.issues.length?`<div class="scroll"><table><tr><th>Level</th><th>Cakupan</th><th>Temuan</th></tr>${D.issues.map(i=>`<tr><td><span class="status">${lvlIcon[i.level]||""} ${esc(i.level)}</span></td><td>${esc(i.scope)}</td><td>${esc(i.msg)}</td></tr>`).join("")}</table></div>`:`<span class="status ok-line">✓ Tidak ada temuan</span>`}
<p class="small">Schema drift API SSCASN: ${D.drift.length?D.drift.map(d=>esc(d.detected_at+" "+d.new_keys)).join("; "):"tidak ada field baru sejak baseline (belum ada field jumlah pelamar)."}</p></div>
${sec("06","Sumber data","出典")}<div class="card"><div class="scroll"><table style="min-width:640px"><tr><th>Sumber</th><th>Status</th><th>Kepercayaan</th><th>Waktu data</th><th>Diambil</th></tr>
${D.sources.map(s=>`<tr><td><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.name)}</a></td><td>${esc(STATUS_LABEL[s.status])}</td><td>${esc(s.confidence)}</td><td class="mono small">${esc(s.timestamp)}</td><td class="mono small">${esc(s.retrieved_at)}</td></tr>`).join("")}</table></div></div>
${sec("07","Asumsi model","前提")}<div class="card small">Laju nasional terakhir ${fmt(I.nasional_rate_per_day)}/hari · sisa ${I.days_left} hari pendaftaran · pangsa BPS teramati ${(I.bps_share_observed*100).toFixed(2)}% · pangsa kursi Prakom Aceh di BPS ${(I.seat_share*100).toFixed(3)}% ·
estimasi pelamar nasional akhir ${rng(M.nasional_final)} · BPS ${rng(M.bps_final)}. Angka aktual yang dipakai: ${Object.keys(I.actuals_used).length?esc(JSON.stringify(I.actuals_used)):"belum ada"}.
Semua parameter & alasannya: <code>data/model_params.json</code>. Ketidakpastian terbesar: faktor minat Prakom Aceh relatif terhadap rata-rata BPS (k).</div>`;
app.innerHTML=h;

// ---------- charts (digambar ulang saat lebar berubah) ----------
const NS="http://www.w3.org/2000/svg";
function el(tag,attrs,parent){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);parent&&parent.appendChild(e);return e}
function niceMax(v){const p=10**Math.floor(Math.log10(v));const m=[1,2,2.5,5,10].find(m=>m*p>=v);return m*p}
function hover(node,html){node.addEventListener("mousemove",ev=>showTip(ev,html));node.addEventListener("mouseleave",hideTip);node.addEventListener("click",ev=>showTip(ev,html))}
const ACCENT="var(--accent)";

function lineChart(){
  const host=document.getElementById("ch1"); host.innerHTML="";
  const W=host.clientWidth||800, narrow=W<520, H=narrow?220:260, L=narrow?40:56, R=narrow?54:90, T=14, B=28;
  const A=D.series["BPS_ALL:applicant_count"]||[], S=D.series["BPS_ALL:submitted_count"]||[];
  const all=[...A,...S]; if(!all.length){host.innerHTML='<p class="small">Belum ada data.</p>';return}
  const ts=all.map(p=>+new Date(p.t)); let t0=Math.min(...ts), t1=Math.max(...ts); if(t0===t1){t0-=864e5;t1+=864e5}
  const close=+new Date(D.schedule[0][1]+"T16:59:00Z"); t1=Math.max(t1,Math.min(close,t1+3*864e5));
  const ymax=niceMax(Math.max(...all.map(p=>p.v))*1.1);
  const x=t=>L+(t-t0)/(t1-t0)*(W-L-R), y=v=>T+(1-v/ymax)*(H-T-B);
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Pelamar dan submit seluruh BPS dari waktu ke waktu"},host);
  for(let i=0;i<=4;i++){const v=ymax*i/4;el("line",{x1:L,x2:W-R,y1:y(v),y2:y(v),stroke:i?"var(--grid)":"var(--line)","stroke-width":i?1:2},svg);el("text",{x:L-8,y:y(v)+4,"text-anchor":"end"},svg).textContent=v>=1e4?(v/1e3)+"K":fmt(v)}
  const days=[];for(let t=Math.ceil(t0/864e5)*864e5;t<=t1;t+=864e5)days.push(t);
  const step=Math.ceil(days.length/(narrow?4:8));days.forEach((t,i)=>{if(i%step)return;el("text",{x:x(t),y:H-8,"text-anchor":"middle"},svg).textContent=new Date(t).toLocaleDateString("id-ID",{day:"numeric",month:"short"})});
  [[A,"var(--series-1)","Memilih formasi"],[S,"var(--series-2)","Submit"]].forEach(([pts,c,name])=>{
    if(!pts.length)return;
    el("path",{d:pts.map((p,i)=>(i?"L":"M")+x(+new Date(p.t))+","+y(p.v)).join(""),fill:"none",stroke:c,"stroke-width":2.5,"stroke-linejoin":"round","stroke-linecap":"round"},svg);
    pts.forEach(p=>{const cx=x(+new Date(p.t)),cy=y(p.v);
      el("rect",{x:cx-4.5,y:cy-4.5,width:9,height:9,fill:c,stroke:"var(--surface-1)","stroke-width":2},svg);
      hover(el("circle",{cx,cy,r:16,fill:"transparent"},svg),`<b>${esc(name)}: ${fmt(p.v)}</b><br>${esc(p.t)}<br><span class="small">${esc(p.src)} · ${esc(STATUS_LABEL[p.status])}</span>`)});
    const last=pts[pts.length-1];el("text",{x:x(+new Date(last.t))+10,y:y(last.v)+4,style:"fill:var(--text-primary);font-weight:600"},svg).textContent=narrow&&last.v>=1e4?Math.round(last.v/1e3)+"K":fmt(last.v);
  });
  let t=`<table style="min-width:520px"><tr><th>Waktu data</th><th class="n">Memilih formasi</th><th class="n">Δ</th><th class="n">Submit</th><th>Sumber</th></tr>`;
  A.forEach((p,i)=>{const s=S.find(q=>q.t===p.t);const d=i?p.v-A[i-1].v:null;t+=`<tr><td class="mono small">${esc(p.t)}</td><td class="n">${fmt(p.v)}</td><td class="n">${d==null?"—":"+"+fmt(d)}</td><td class="n">${s?fmt(s.v):"—"}</td><td>${esc(p.src)}</td></tr>`});
  document.getElementById("t1").innerHTML=t+"</table>";
}

function barChart(){
  const host=document.getElementById("ch2"); host.innerHTML="";
  const P=D.provinces.slice(0,12), W=host.clientWidth||340, rowH=26, L=Math.min(150,W*.42), R=34;
  const H=P.length*rowH+6, max=Math.max(...P.map(p=>p[1]));
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Kuota Prakom umum per provinsi, 12 terbesar"},host);
  P.forEach(([name,v],i)=>{const yy=i*rowH+3, w=(W-L-R)*v/max, isA=name==="Aceh";
    el("text",{x:L-8,y:yy+15,"text-anchor":"end",class:"lbl",style:isA?"fill:var(--accent);font-weight:900":""},svg).textContent=name;
    el("rect",{x:L,y:yy+4,width:Math.max(w,2),height:14,fill:isA?ACCENT:"var(--muted)"},svg);
    el("text",{x:L+w+6,y:yy+15,style:isA?"fill:var(--accent);font-weight:600":""},svg).textContent=v;
    hover(el("rect",{x:0,y:yy,width:W,height:rowH,fill:"transparent"},svg),`<b>${esc(name)}</b>: ${v} kursi umum`)});
  const rank=D.provinces.findIndex(p=>p[0]==="Aceh")+1;
  host.insertAdjacentHTML("beforeend",`<p class="small">Aceh peringkat <b>${rank}</b> dari ${D.provinces.length} lokasi (termasuk BPS Pusat). 12 teratas ditampilkan.</p>`);
}

function strip(){
  const host=document.getElementById("ch3"); host.innerHTML="";
  const W=host.clientWidth||340, H=160, L=10, R=10, lo=280, hi=470;
  const x=v=>L+(v-lo)/(hi-lo)*(W-L-R);
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Sebaran SKD terendah peserta SKB per formasi BPS 2024"},host);
  const bins={};D.bench.mins.forEach(v=>{const b=Math.floor(v/5)*5;bins[b]=(bins[b]||0)+1});
  const base=H-34, rr=W<420?3:4;
  Object.entries(bins).forEach(([b,n])=>{for(let k=0;k<n;k++){el("circle",{cx:x(+b+2.5),cy:base-6-k*(rr*2+1),r:rr,fill:"var(--series-1)"},svg)}
    hover(el("rect",{x:x(+b),y:0,width:Math.max(x(+b+5)-x(+b),6),height:base,fill:"transparent"},svg),`SKD ${b}–${+b+4}: <b>${n}</b> formasi`)});
  el("line",{x1:L,x2:W-R,y1:base,y2:base,stroke:"var(--line)","stroke-width":2},svg);
  for(let v=300;v<=460;v+=40)el("text",{x:x(v),y:base+16,"text-anchor":"middle"},svg).textContent=v;
  [[D.personal.best_tryout,"Tryout "+D.personal.best_tryout],[D.personal.target_skd,"Target "+D.personal.target_skd]].forEach(([v,lab],i)=>{
    el("line",{x1:x(v),x2:x(v),y1:8,y2:base,stroke:ACCENT,"stroke-width":2,"stroke-dasharray":i?"4 3":""},svg);
    el("text",{x:x(v)+(i?-5:5),y:16+i*15,"text-anchor":i?"end":"start",style:"fill:var(--accent);font-weight:600"},svg).textContent=lab});
  const above=D.bench.mins.filter(v=>v<=D.personal.best_tryout).length;
  host.insertAdjacentHTML("beforeend",`<p class="small">Skor ${D.personal.best_tryout} ≥ cutoff SKB pada <b>${above}</b> dari ${D.bench.mins.length} formasi BPS 2024 (${Math.round(above/D.bench.mins.length*100)}%).</p>`);
}

let lastK=null;
function renderReady(K){
  lastK=K;
  const host=document.getElementById("ready"); if(!host) return;
  const tr=K.attempts.filter(a=>a.mode==="tryout"), last=tr[tr.length-1], P=K.proyeksi;
  const tile=(lab,val,sub,cls="")=>`<div class="card ${cls}"><div class="label">${lab}</div><div class="val">${val}</div><div class="small">${sub}</div></div>`;
  host.innerHTML=`<div class="grid g4">
   ${tile("SKD tryout terbaik",K.best_skd,`target ${K.personal.target_skd} · ${K.skd.length} catatan`)}
   ${tile("SKB tryout terakhir",last?`${last.skor}<span class="unit"> / ${last.skor_maks}</span>`:"—",last?`${last.paket?"Paket "+last.paket:"simulasi acak"} · nilai ${last.nilai_100.toFixed(1)}/100 · ${new Date(last.finished_at).toLocaleDateString("id-ID")}`:"belum ada tryout penuh")}
   ${tile("Paket selesai",`${Object.values(K.per_paket||{}).filter(p=>p.n).length}<span class="unit"> / ${K.n_paket||5}</span>`,`${tr.length} tryout penuh · ${K.attempts.length-tr.length} sesi latihan`)}
   ${tile("Proyeksi nilai akhir",P?P.akhir.toFixed(2):"—",P?`SKD ${P.skd_best}/5,5×40% + SKB ${P.skb_100.toFixed(1)}×60% · bila SKD ${K.personal.target_skd}: ${P.akhir_target.toFixed(2)}`:"butuh 1 simulasi penuh","pop")}</div>
   <div class="grid g3" style="margin-top:14px"><div class="card"><b>Tren skor tryout SKB</b><p class="small" style="margin:2px 0 10px">Skor 0–${K.rules.skor_maks}; tiap titik satu tryout penuh, label = paket (A = acak).</p><div id="chSkb"></div></div>
   <div class="card"><b>Akurasi per modul</b><p class="small" style="margin:2px 0 10px">Gabungan tryout + latihan. Merah = modul terlemah.</p><div id="chMod"></div></div>
   <div class="card"><b>Paket tryout</b><p class="small" style="margin:2px 0 10px">Skor terbaik per paket (maks ${K.rules.skor_maks}). <a href="tryout.html">Kerjakan paket →</a></p><div id="chPaket"></div></div></div>`;
  // tren
  const c=document.getElementById("chSkb"), W=c.clientWidth||460, H=200, L=40, Rr=36, T=10, B=26;
  if(!tr.length){c.innerHTML=`<p class="small">Belum ada simulasi. <a href="tryout.html">Mulai simulasi →</a></p>`}
  else{const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Tren skor simulasi SKB"},c), ymax=K.rules.skor_maks;
    const xs=i=>tr.length===1?L+(W-L-Rr)/2:L+i*(W-L-Rr)/(tr.length-1), ys=v=>T+(1-v/ymax)*(H-T-B);
    for(let v=0;v<=ymax;v+=100){el("line",{x1:L,x2:W-Rr,y1:ys(v),y2:ys(v),stroke:v?"var(--grid)":"var(--line)","stroke-width":v?1:2},svg);el("text",{x:L-6,y:ys(v)+4,"text-anchor":"end"},svg).textContent=v}
    if(tr.length>1) el("path",{d:tr.map((a,i)=>(i?"L":"M")+xs(i)+","+ys(a.skor)).join(""),fill:"none",stroke:ACCENT,"stroke-width":2.5,"stroke-linejoin":"round"},svg);
    tr.forEach((a,i)=>{el("rect",{x:xs(i)-4.5,y:ys(a.skor)-4.5,width:9,height:9,fill:ACCENT,stroke:"var(--surface-1)","stroke-width":2},svg);
      el("text",{x:xs(i),y:H-8,"text-anchor":"middle"},svg).textContent=a.paket?"P"+a.paket:"A";
      hover(el("circle",{cx:xs(i),cy:ys(a.skor),r:16,fill:"transparent"},svg),`<b>${a.skor}/${a.skor_maks}</b> · ${a.paket?"Paket "+a.paket:"simulasi acak"} · ${a.benar} benar<br>${new Date(a.finished_at).toLocaleString("id-ID")}`)});
    const la=tr[tr.length-1]; el("text",{x:xs(tr.length-1)+8,y:ys(la.skor)+4,style:"fill:var(--accent);font-weight:600"},svg).textContent=la.skor;}
  // akurasi per modul
  const m=document.getElementById("chMod"), rows=K.modules.map(md=>[md.nama,K.akurasi_modul[md.key]]).filter(r=>r[1]&&r[1].n);
  if(!rows.length){m.innerHTML=`<p class="small">Belum ada data.</p>`}
  else{const minPct=Math.min(...rows.map(r=>r[1].pct)), W2=m.clientWidth||460, rowH=28, Lb=Math.min(190,W2*.46), svg=el("svg",{width:W2,height:rows.length*rowH+4,role:"img","aria-label":"Akurasi per modul"},m);
    rows.forEach(([nm,v],i)=>{const y=i*rowH+3, w=(W2-Lb-44)*v.pct/100, weak=v.pct===minPct;
      el("text",{x:Lb-8,y:y+15,"text-anchor":"end",class:"lbl",style:weak?"fill:var(--accent);font-weight:900":""},svg).textContent=nm.replace(" (suplemen)","*");
      el("rect",{x:Lb,y:y+5,width:W2-Lb-44,height:12,fill:"var(--grid)"},svg);
      el("rect",{x:Lb,y:y+5,width:Math.max(w,2),height:12,fill:weak?ACCENT:"var(--series-1)"},svg);
      el("text",{x:W2-38,y:y+15},svg).textContent=v.pct.toFixed(0)+"%";
      hover(el("rect",{x:0,y,width:W2,height:rowH,fill:"transparent"},svg),`<b>${esc(nm)}</b>: ${v.benar}/${v.n} benar (${v.pct}%)`)});
    m.insertAdjacentHTML("beforeend",`<p class="small">* suplemen (di luar modul Anda). Modul merah = prioritas belajar.</p>`);}
  // per paket
  const pk=document.getElementById("chPaket"), PP=K.per_paket||{}, keys=Object.keys(PP);
  if(!keys.length){pk.innerHTML=`<p class="small">Belum ada data paket.</p>`}
  else{const W3=pk.clientWidth||300, rowH=30, Lb=64, Rv=78, svg=el("svg",{width:W3,height:keys.length*rowH+4,role:"img","aria-label":"Skor terbaik per paket tryout"},pk), mx=K.rules.skor_maks;
    keys.forEach((k,i)=>{const p=PP[k], y=i*rowH+3, bw=W3-Lb-Rv;
      el("text",{x:Lb-8,y:y+16,"text-anchor":"end"},svg).textContent="P"+String(k).padStart(2,"0");
      el("rect",{x:Lb,y:y+6,width:bw,height:12,fill:"var(--grid)"},svg);
      if(p.n) el("rect",{x:Lb,y:y+6,width:Math.max(2,bw*p.best/mx),height:12,fill:"var(--series-1)"},svg);
      el("text",{x:W3-Rv+8,y:y+16,style:p.n?"fill:var(--text-primary);font-weight:600":""},svg).textContent=p.n?`${p.best} · ${p.n}×`:"belum";
      hover(el("rect",{x:0,y,width:W3,height:rowH,fill:"transparent"},svg),p.n?`<b>Paket ${k}</b>: terbaik ${p.best}, terakhir ${p.last} (${p.n}× dikerjakan)`:`<b>Paket ${k}</b>: belum dikerjakan`)});}
}
function browserReady(base){
  const attempts=JSON.parse(localStorage.getItem("skb_history")||"[]").map(a=>({...a,nilai_100:100*a.skor/a.skor_maks}));
  const skd=JSON.parse(localStorage.getItem("skb_skd")||"[]");
  const best_skd=Math.max(...skd.map(s=>+s.total||0),base.personal.best_tryout);
  const tryouts=attempts.filter(a=>a.mode==="tryout"), per_paket={};
  for(let k=1;k<=base.n_paket;k++){
    const xs=tryouts.filter(a=>+a.paket===k);
    per_paket[k]={n:xs.length,best:xs.length?Math.max(...xs.map(a=>a.skor)):null,last:xs.length?xs[xs.length-1].skor:null};
  }
  const agg={};
  for(const a of attempts) for(const [k,v] of Object.entries(a.per_modul||{})){
    const g=agg[k]||(agg[k]={benar:0,n:0,pct:null}); g.benar+=v.benar||0; g.n+=v.n||0;
  }
  for(const g of Object.values(agg)) g.pct=g.n?Math.round(1000*g.benar/g.n)/10:null;
  const last=tryouts[tryouts.length-1], proyeksi=last?{skb_100:last.nilai_100,skd_best:best_skd,
    akhir:Math.round((best_skd/5.5*.4+last.nilai_100*.6)*100)/100,
    akhir_target:Math.round((base.personal.target_skd/5.5*.4+last.nilai_100*.6)*100)/100}:null;
  return {...base,attempts,skd,best_skd,per_paket,akurasi_modul:agg,proyeksi};
}
function drawAll(){lineChart();barChart();strip();if(lastK)renderReady(lastK)}
lineChart();barChart();strip();
renderReady(API?D.skb:browserReady(D.skb));
let lastW=innerWidth,rz;addEventListener("resize",()=>{clearTimeout(rz);rz=setTimeout(()=>{if(innerWidth!==lastW){lastW=innerWidth;drawAll()}},150)});
(async()=>{ await showSync(); const s=await apiGet("/api/state"); if(s) renderReady(s); })();
</script></body></html>
"""

if __name__ == "__main__":
    print(build())
