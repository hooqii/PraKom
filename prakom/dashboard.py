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
    from .web import NAV_CSS, SYNC_JS, nav
    scon = skb.connect()
    payload["skb"] = skb.state(scon)
    scon.close()
    OUT.mkdir(exist_ok=True)
    html = TEMPLATE.replace("/*__DATA__*/null", json.dumps(payload, ensure_ascii=False).replace("</", "<\\/"))
    html = (html.replace("</style>", NAV_CSS + "</style>", 1)
            .replace('<div class="viz-root"><div class="wrap" id="app">', '<div class="viz-root">' + nav("dashboard") + '<div class="wrap" id="app">', 1)
            .replace("<script>\nconst D=", "<script>\n" + SYNC_JS + "\nconst D=", 1))
    (OUT / "dashboard.html").write_text(html, encoding="utf-8")
    return OUT / "dashboard.html"


TEMPLATE = r"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prakom BPS Aceh — Applicant Intelligence</title>
<style>
.viz-root{color-scheme:light;--page:#f9f9f9;--surface-1:#fff;--text-primary:#191919;--text-secondary:#666;
 --grid:#e7e7e7;--axis:#c2c2c2;--border:rgba(11,11,11,.10);--series-1:#257de0;--series-2:#f47230;--muted:#c2c2c2;
 --est-bg:repeating-linear-gradient(135deg,transparent 0 6px,rgba(37,125,224,.07) 6px 8px);
 --good:#0aac23;--warning:#fbb315;--critical:#dc3c3d;--ok-text:#006c10}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--page:#0b0b0b;
 --surface-1:#191919;--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#303030;--axis:#474747;
 --border:rgba(255,255,255,.10);--series-1:#338ced;--series-2:#e76624;--muted:#474747;
 --est-bg:repeating-linear-gradient(135deg,transparent 0 6px,rgba(51,140,237,.12) 6px 8px);--ok-text:#53c556}}
*{box-sizing:border-box}body{margin:0}
.viz-root{background:var(--page);color:var(--text-primary);font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;min-height:100vh;padding:28px 20px 60px}
.wrap{max-width:1080px;margin:0 auto}
h1{font-size:22px;margin:0 0 4px;font-weight:650;letter-spacing:-.01em}
h2{font-size:15px;margin:36px 0 4px;font-weight:650}
.sub{color:var(--text-secondary);margin:0 0 14px}
.card{background:var(--surface-1);border:1px solid var(--border);border-radius:10px;padding:16px}
.grid{display:grid;gap:12px}.g3{grid-template-columns:repeat(auto-fit,minmax(300px,1fr))}.g4{grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}
.badge{display:inline-flex;align-items:center;gap:4px;font-size:11px;font-weight:600;letter-spacing:.02em;padding:1px 7px;border-radius:99px;border:1px solid var(--border);color:var(--text-secondary);white-space:nowrap}
.b-act::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--series-1)}
.b-est{border-style:dashed}.b-est::before{content:"≈";font-weight:700}
.b-rep::before{content:"";width:7px;height:7px;border-radius:50%;border:1.5px solid var(--series-1)}
.label{color:var(--text-secondary);font-size:12.5px}
.val{font-size:26px;font-weight:620;font-variant-numeric:tabular-nums;line-height:1.2;margin:4px 0}
.est .val{font-style:italic;font-weight:500}
.est{background:var(--est-bg),var(--surface-1);border-style:dashed}
.na{color:var(--text-secondary);font-size:13px}
.stage{display:grid;grid-template-columns:170px 1fr 1fr;gap:12px;align-items:stretch;margin-bottom:8px}
.stage>.name{display:flex;flex-direction:column;justify-content:center}
.stage .card{padding:10px 14px}
@media (max-width:720px){.stage{grid-template-columns:1fr}}
table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--grid);vertical-align:top}
th{color:var(--text-secondary);font-weight:600}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
a{color:inherit;text-decoration-color:var(--axis)}a:hover{text-decoration-color:currentColor}
.legend{display:flex;gap:14px;font-size:12.5px;color:var(--text-secondary);margin:2px 0 8px}
.key{display:inline-block;width:14px;height:2px;vertical-align:middle;margin-right:5px}
svg text{fill:var(--text-secondary);font-size:11px}
#tip{position:fixed;pointer-events:none;background:var(--surface-1);border:1px solid var(--border);border-radius:8px;padding:7px 10px;font-size:12.5px;box-shadow:0 4px 14px rgba(0,0,0,.12);display:none;max-width:300px;z-index:9}
.status{display:inline-flex;gap:5px;align-items:center;font-weight:600;font-size:12px}
.callout{border-left:3px solid var(--series-1);padding:10px 14px;background:var(--surface-1);border-radius:0 8px 8px 0;margin:10px 0}
.small{font-size:12px;color:var(--text-secondary)}
details summary{cursor:pointer;color:var(--text-secondary);font-size:13px;margin-top:8px}
</style></head>
<body><div class="viz-root"><div class="wrap" id="app"></div><div id="tip"></div></div>
<script>
const D=/*__DATA__*/null;
const fmt=n=>n==null?"—":Number(n).toLocaleString("id-ID");
const rng=e=>`${fmt(e.p10)} – ${fmt(e.p90)}`;
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const tip=document.getElementById("tip");
function showTip(ev,html){tip.innerHTML=html;tip.style.display="block";const x=Math.min(ev.clientX+14,innerWidth-310);tip.style.left=x+"px";tip.style.top=(ev.clientY+14)+"px"}
function hideTip(){tip.style.display="none"}
const STATUS_LABEL={verified_official:"Resmi terverifikasi",official_aggregate:"Agregat resmi",independently_reported:"Dilaporkan media",community_reported:"Komunitas/pihak ketiga",statistical_estimate:"Estimasi statistik"};
const app=document.getElementById("app");
const E=D.est, M=E.metrics, I=E.inputs;
const nextRelease=D.schedule.find(s=>s[1]>=D.today);

let h=`<h1>Pranata Komputer Ahli Pertama · BPS Provinsi Aceh · CPNS 2026</h1>
<p class="sub">Kebutuhan <b>${D.quota.UMUM} umum + ${D.quota["PENYANDANG DISABILITAS"]} disabilitas</b> (satu formasi di tingkat provinsi) · Kursi SKB umum maks <b>${D.skb_cap}</b> (3× kebutuhan) ·
Diperbarui ${esc(D.generated_at.replace("T"," ").replace("Z"," UTC"))}</p>
<div class="legend"><span class="badge b-act">AKTUAL · resmi</span><span class="badge b-rep">DILAPORKAN · agregat</span><span class="badge b-est">ESTIMASI · rentang P10–P90</span></div>
<div class="callout"><b>Status data:</b> jumlah pelamar <i>per formasi</i> Prakom Aceh <b>tidak dipublikasikan</b> oleh SSCASN/BKN selama pendaftaran
(API publik hanya memuat kuota). Angka aktual pertama yang realistis: <b>pengumuman hasil seleksi administrasi BPS, 5–8 Januari 2027</b>.
${nextRelease?`Tahap jadwal saat ini/berikutnya: <b>${esc(nextRelease[2])}</b> (${esc(nextRelease[0])}${nextRelease[1]!==nextRelease[0]?" s.d. "+esc(nextRelease[1]):""}).`:""}</div>`;

// ---- Applicant intelligence: funnel
h+=`<h2>Applicant intelligence — formasi umum (${D.quota.UMUM} kursi)</h2><p class="sub">Kiri: angka aktual resmi bila sudah ada. Kanan: estimasi model (interval 80%), dibulatkan ke 2 angka penting.</p>`;
for(const s of D.stages){
  const a=s.actual, r=s.reported;
  h+=`<div class="stage"><div class="name"><b>${esc(s.label)}</b><span class="small">Rilis: ${esc(s.release)}</span></div>`;
  h+= a?`<div class="card"><span class="badge b-act">AKTUAL</span><div class="val">${fmt(a.value)}</div><div class="small"><a href="${esc(a.source_url)}" target="_blank" rel="noopener">${esc(a.source)}</a> · ${esc(a.timestamp)}</div></div>`
       : r?`<div class="card"><span class="badge b-rep">DILAPORKAN</span><div class="val">${fmt(r.value)}</div><div class="small">${esc(r.source)} · ${esc(STATUS_LABEL[r.data_status])}</div></div>`
       : `<div class="card"><span class="badge b-act" style="opacity:.55">AKTUAL</span><div class="val na">Belum tersedia</div><div class="small">Tidak ada angka resmi spesifik formasi ini.</div></div>`;
  h+=`<div class="card est"><span class="badge b-est">ESTIMASI</span><div class="val">${rng(s.est)}</div><div class="small">median ≈ ${fmt(s.est.p50)}</div></div></div>`;
}
const aps=M.applicants_per_seat, topShare=M.skb_top_share;
h+=`<div class="grid g4" style="margin-top:12px">
<div class="card est"><span class="badge b-est">ESTIMASI</span><div class="label" style="margin-top:6px">Rasio pelamar submit per kursi umum</div><div class="val">${aps.p10.toLocaleString("id-ID")} – ${aps.p90.toLocaleString("id-ID")}</div><div class="small">median ≈ ${aps.p50.toLocaleString("id-ID")} : 1</div></div>
<div class="card est"><span class="badge b-est">ESTIMASI</span><div class="label" style="margin-top:6px">Agar masuk SKB, perlu berada di</div><div class="val">${Math.round(topShare.p10*100)}–${Math.round(topShare.p90*100)}% teratas</div><div class="small">peserta hadir SKD (peringkat ≤ ${D.skb_cap} & lolos ambang batas)</div></div>
<div class="card"><span class="badge b-act">AKTUAL</span><div class="label" style="margin-top:6px">Kursi SKB formasi umum</div><div class="val">${D.skb_cap}</div><div class="small">Pengumuman BPS B-2/02000/KP.100/2026 bag. VIII.3</div></div>
<div class="card"><span class="badge b-act">AKTUAL</span><div class="label" style="margin-top:6px">Bobot nilai akhir</div><div class="val">40% SKD · 60% SKB</div><div class="small">SKB dengan CAT BKN</div></div></div>`;

// ---- Monitoring: BPS series chart
h+=`<h2>Monitoring — pelamar seluruh BPS (agregat, bukan Prakom Aceh)</h2><p class="sub">Sumber: rekap BKN yang dikutip media. Dipakai hanya sebagai input model, tidak pernah sebagai jumlah Prakom Aceh.</p>
<div class="card"><div class="legend"><span><span class="key" style="background:var(--series-1)"></span>Memilih formasi</span><span><span class="key" style="background:var(--series-2)"></span>Submit</span></div><div id="ch1"></div>
<details><summary>Tabel data & perubahan</summary><div id="t1"></div></details></div>`;

// ---- Competition
h+=`<h2>Competition analysis</h2><div class="grid g3">
<div class="card"><b>Kuota Prakom umum per provinsi</b><p class="small" style="margin:2px 0 8px">Sumber: API SSCASN (${esc(D.prov_file||"")}). Jumlah pelamar per provinsi tidak tersedia.</p><div id="ch2"></div></div>
<div class="card"><b>Benchmark: SKD terendah peserta SKB, BPS 2024</b><p class="small" style="margin:2px 0 8px">Per formasi (n=${D.bench.summary.n_formasi}); median ${D.bench.summary.median}, IQR ${D.bench.summary.p25}–${D.bench.summary.p75}. Bukan formasi Prakom — konteks saja.</p><div id="ch3"></div>
<details><summary>Catatan benchmark</summary><ul class="small">${D.bench.caveats.map(c=>`<li>${esc(c)}</li>`).join("")}</ul><a class="small" href="${esc(D.bench.url)}" target="_blank" rel="noopener">PDF sumber</a></details></div></div>`;

// ---- Kesiapan SKD+SKB (diisi ulang dari /api/state bila disajikan lewat run.py serve)
h+=`<h2>Kesiapan SKD + SKB</h2><p class="sub">Dari tryout SKB di halaman <a href="tryout.html">Tryout</a> dan skor SKD yang dicatat. Proyeksi kasar, bukan prediksi resmi.</p><div id="ready"></div>`;

// ---- Validation & sources
const lvlIcon={ERROR:"✕",CONFLICT:"⇄",WARN:"!",INFO:"i"};
h+=`<h2>Validasi</h2><div class="card">${D.issues.length?`<table><tr><th>Level</th><th>Cakupan</th><th>Temuan</th></tr>${D.issues.map(i=>`<tr><td><span class="status">${lvlIcon[i.level]||""} ${esc(i.level)}</span></td><td>${esc(i.scope)}</td><td>${esc(i.msg)}</td></tr>`).join("")}</table>`:`<span class="status" style="color:var(--ok-text)">✓ Tidak ada temuan</span>`}
<p class="small">Schema drift API SSCASN: ${D.drift.length?D.drift.map(d=>esc(d.detected_at+" "+d.new_keys)).join("; "):"tidak ada field baru sejak baseline (belum ada field jumlah pelamar)."}</p></div>
<h2>Sumber data</h2><div class="card"><table><tr><th>Sumber</th><th>Status</th><th>Kepercayaan</th><th>Waktu data</th><th>Diambil</th></tr>
${D.sources.map(s=>`<tr><td><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.name)}</a></td><td>${esc(STATUS_LABEL[s.status])}</td><td>${esc(s.confidence)}</td><td>${esc(s.timestamp)}</td><td>${esc(s.retrieved_at)}</td></tr>`).join("")}</table></div>
<h2>Asumsi model</h2><div class="card small">Laju nasional terakhir ${fmt(I.nasional_rate_per_day)}/hari · sisa ${I.days_left} hari pendaftaran · pangsa BPS teramati ${(I.bps_share_observed*100).toFixed(2)}% · pangsa kursi Prakom Aceh di BPS ${(I.seat_share*100).toFixed(3)}% ·
estimasi pelamar nasional akhir ${rng(M.nasional_final)} · BPS ${rng(M.bps_final)}. Angka aktual yang dipakai: ${Object.keys(I.actuals_used).length?esc(JSON.stringify(I.actuals_used)):"belum ada"}.
Semua parameter & alasannya: <code>data/model_params.json</code>. Ketidakpastian terbesar: faktor minat Prakom Aceh relatif terhadap rata-rata BPS (k).</div>`;
app.innerHTML=h;

// ---------- charts ----------
const NS="http://www.w3.org/2000/svg";
function el(tag,attrs,parent){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);parent&&parent.appendChild(e);return e}
function niceMax(v){const p=10**Math.floor(Math.log10(v));const m=[1,2,2.5,5,10].find(m=>m*p>=v);return m*p}

(function lineChart(){
  const host=document.getElementById("ch1"), W=host.clientWidth||800, H=240, L=56, R=90, T=12, B=28;
  const A=D.series["BPS_ALL:applicant_count"]||[], S=D.series["BPS_ALL:submitted_count"]||[];
  const all=[...A,...S]; if(!all.length){host.textContent="Belum ada data.";return}
  const ts=all.map(p=>+new Date(p.t)); let t0=Math.min(...ts), t1=Math.max(...ts); if(t0===t1){t0-=864e5;t1+=864e5}
  const close=+new Date(D.schedule[0][1]+"T16:59:00Z"); t1=Math.max(t1,Math.min(close,t1+3*864e5));
  const ymax=niceMax(Math.max(...all.map(p=>p.v))*1.1);
  const x=t=>L+(t-t0)/(t1-t0)*(W-L-R), y=v=>T+(1-v/ymax)*(H-T-B);
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Pelamar dan submit seluruh BPS dari waktu ke waktu"},host);
  for(let i=0;i<=4;i++){const v=ymax*i/4;el("line",{x1:L,x2:W-R,y1:y(v),y2:y(v),stroke:i?"var(--grid)":"var(--axis)"},svg);el("text",{x:L-8,y:y(v)+4,"text-anchor":"end"},svg).textContent=v>=1e4?(v/1e3)+"K":fmt(v)}
  const days=[];for(let t=Math.ceil(t0/864e5)*864e5;t<=t1;t+=864e5)days.push(t);
  const step=Math.ceil(days.length/8);days.forEach((t,i)=>{if(i%step)return;el("text",{x:x(t),y:H-8,"text-anchor":"middle"},svg).textContent=new Date(t).toLocaleDateString("id-ID",{day:"numeric",month:"short"})});
  [[A,"var(--series-1)","Memilih formasi"],[S,"var(--series-2)","Submit"]].forEach(([pts,c,name])=>{
    if(!pts.length)return;
    el("path",{d:pts.map((p,i)=>(i?"L":"M")+x(+new Date(p.t))+","+y(p.v)).join(""),fill:"none",stroke:c,"stroke-width":2,"stroke-linejoin":"round","stroke-linecap":"round"},svg);
    pts.forEach(p=>{const cx=x(+new Date(p.t)),cy=y(p.v);
      el("circle",{cx,cy,r:5,fill:c,stroke:"var(--surface-1)","stroke-width":2},svg);
      const hit=el("circle",{cx,cy,r:14,fill:"transparent"},svg);
      hit.addEventListener("mousemove",ev=>showTip(ev,`<b>${esc(name)}: ${fmt(p.v)}</b><br>${esc(p.t)}<br><span class="small">${esc(p.src)} · ${esc(STATUS_LABEL[p.status])}</span>`));hit.addEventListener("mouseleave",hideTip)});
    const last=pts[pts.length-1];el("text",{x:x(+new Date(last.t))+10,y:y(last.v)+4,style:"fill:var(--text-primary);font-weight:600"},svg).textContent=fmt(last.v);
  });
  // table
  let t=`<table><tr><th>Waktu data</th><th class="n">Memilih formasi</th><th class="n">Δ</th><th class="n">Submit</th><th>Sumber</th></tr>`;
  A.forEach((p,i)=>{const s=S.find(q=>q.t===p.t);const d=i?p.v-A[i-1].v:null;t+=`<tr><td>${esc(p.t)}</td><td class="n">${fmt(p.v)}</td><td class="n">${d==null?"—":"+"+fmt(d)}</td><td class="n">${s?fmt(s.v):"—"}</td><td>${esc(p.src)}</td></tr>`});
  document.getElementById("t1").innerHTML=t+"</table>";
})();

(function barChart(){
  const host=document.getElementById("ch2"), P=D.provinces.slice(0,12), W=host.clientWidth||340, rowH=22, L=140, R=34;
  const H=P.length*rowH+6, max=Math.max(...P.map(p=>p[1]));
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Kuota Prakom umum per provinsi, 12 terbesar"},host);
  P.forEach(([name,v],i)=>{const yy=i*rowH+3, w=(W-L-R)*v/max, isA=name==="Aceh";
    el("text",{x:L-8,y:yy+13,"text-anchor":"end",style:isA?"fill:var(--text-primary);font-weight:650":""},svg).textContent=name;
    el("path",{d:`M${L},${yy+3}h${Math.max(w-4,0)}a4,4 0 0 1 4,4v6a4,4 0 0 1 -4,4h${-Math.max(w-4,0)}z`,fill:isA?"var(--series-1)":"var(--muted)"},svg);
    el("text",{x:L+w+6,y:yy+13,style:isA?"fill:var(--text-primary);font-weight:650":""},svg).textContent=v;
    const hit=el("rect",{x:0,y:yy,width:W,height:rowH,fill:"transparent"},svg);
    hit.addEventListener("mousemove",ev=>showTip(ev,`<b>${esc(name)}</b>: ${v} kursi umum`));hit.addEventListener("mouseleave",hideTip)});
  const rank=D.provinces.findIndex(p=>p[0]==="Aceh")+1;
  host.insertAdjacentHTML("beforeend",`<p class="small">Aceh peringkat ${rank} dari ${D.provinces.length} lokasi (termasuk BPS Pusat). 12 teratas ditampilkan.</p>`);
})();

(function strip(){
  const host=document.getElementById("ch3"), W=host.clientWidth||340, H=150, L=10, R=10, lo=280, hi=470;
  const x=v=>L+(v-lo)/(hi-lo)*(W-L-R);
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Sebaran SKD terendah peserta SKB per formasi BPS 2024"},host);
  const bins={};D.bench.mins.forEach(v=>{const b=Math.floor(v/5)*5;bins[b]=(bins[b]||0)+1});
  const base=H-34;
  Object.entries(bins).forEach(([b,n])=>{for(let k=0;k<n;k++){const c=el("circle",{cx:x(+b+2.5),cy:base-6-k*9,r:4,fill:"var(--series-1)",stroke:"var(--surface-1)","stroke-width":1.5},svg)}
    const hit=el("rect",{x:x(+b),y:0,width:Math.max(x(+b+5)-x(+b),6),height:base,fill:"transparent"},svg);
    hit.addEventListener("mousemove",ev=>showTip(ev,`SKD ${b}–${+b+4}: <b>${n}</b> formasi`));hit.addEventListener("mouseleave",hideTip)});
  el("line",{x1:L,x2:W-R,y1:base,y2:base,stroke:"var(--axis)"},svg);
  for(let v=300;v<=460;v+=40)el("text",{x:x(v),y:base+14,"text-anchor":"middle"},svg).textContent=v;
  [[D.personal.best_tryout,"Tryout "+D.personal.best_tryout],[D.personal.target_skd,"Target "+D.personal.target_skd]].forEach(([v,lab],i)=>{
    el("line",{x1:x(v),x2:x(v),y1:8,y2:base,stroke:"var(--text-primary)","stroke-width":1},svg);
    el("text",{x:x(v)+(i?-4:4),y:16+i*14,"text-anchor":i?"end":"start",style:"fill:var(--text-primary);font-weight:600"},svg).textContent=lab});
  const above=D.bench.mins.filter(v=>v<=D.personal.best_tryout).length;
  host.insertAdjacentHTML("beforeend",`<p class="small">Skor ${D.personal.best_tryout} ≥ cutoff SKB pada ${above} dari ${D.bench.mins.length} formasi BPS 2024 (${Math.round(above/D.bench.mins.length*100)}%).</p>`);
})();

function renderReady(K){
  const host=document.getElementById("ready"); if(!host) return;
  const tr=K.attempts.filter(a=>a.mode==="tryout"), last=tr[tr.length-1], P=K.proyeksi;
  const tile=(lab,val,sub)=>`<div class="card"><div class="label">${lab}</div><div class="val">${val}</div><div class="small">${sub}</div></div>`;
  let x=`<div class="grid g4">
   ${tile("SKD tryout terbaik",K.best_skd,`target ${K.personal.target_skd} · ${K.skd.length} catatan`)}
   ${tile("SKB tryout terakhir",last?`${last.skor}<span class="small"> / ${last.skor_maks}</span>`:"—",last?`${last.paket?"Paket "+last.paket:"simulasi acak"} · nilai ${last.nilai_100.toFixed(1)}/100 · ${new Date(last.finished_at).toLocaleDateString("id-ID")}`:"belum ada tryout penuh")}
   ${tile("Paket selesai",`${Object.values(K.per_paket||{}).filter(p=>p.n).length}<span class="small"> / ${K.n_paket||5}</span>`,`${tr.length} tryout penuh · ${K.attempts.length-tr.length} sesi latihan`)}
   ${tile("Proyeksi nilai akhir",P?P.akhir.toFixed(2):"—",P?`SKD ${P.skd_best}/5,5×40% + SKB ${P.skb_100.toFixed(1)}×60% · bila SKD ${K.personal.target_skd}: ${P.akhir_target.toFixed(2)}`:"butuh 1 simulasi penuh")}</div>
   <div class="grid g3" style="margin-top:12px"><div class="card"><b>Tren skor tryout SKB</b><p class="small" style="margin:2px 0 8px">Skor 0–${K.rules.skor_maks}; tiap titik = satu tryout penuh, label = paket (A = acak).</p><div id="chSkb"></div></div>
   <div class="card"><b>Akurasi per modul</b><p class="small" style="margin:2px 0 8px">Gabungan tryout + latihan. Modul terlemah ditandai.</p><div id="chMod"></div></div>
   <div class="card"><b>Paket tryout</b><p class="small" style="margin:2px 0 8px">Skor terbaik per paket (maks ${K.rules.skor_maks}). <a href="tryout.html">Kerjakan paket →</a></p><div id="chPaket"></div></div></div>`;
  host.innerHTML=x;
  // tren (satu seri → tanpa legend)
  const c=document.getElementById("chSkb"), W=c.clientWidth||460, H=200, L=44, Rr=40, T=10, B=26;
  if(!tr.length){c.innerHTML=`<p class="small">Belum ada simulasi. <a href="tryout.html">Mulai simulasi →</a></p>`}
  else{const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Tren skor simulasi SKB"},c), ymax=K.rules.skor_maks;
    const xs=i=>tr.length===1?L+(W-L-Rr)/2:L+i*(W-L-Rr)/(tr.length-1), ys=v=>T+(1-v/ymax)*(H-T-B);
    for(let v=0;v<=ymax;v+=100){el("line",{x1:L,x2:W-Rr,y1:ys(v),y2:ys(v),stroke:v?"var(--grid)":"var(--axis)"},svg);el("text",{x:L-6,y:ys(v)+4,"text-anchor":"end"},svg).textContent=v}
    if(tr.length>1) el("path",{d:tr.map((a,i)=>(i?"L":"M")+xs(i)+","+ys(a.skor)).join(""),fill:"none",stroke:"var(--series-1)","stroke-width":2,"stroke-linejoin":"round"},svg);
    tr.forEach((a,i)=>{el("circle",{cx:xs(i),cy:ys(a.skor),r:5,fill:"var(--series-1)",stroke:"var(--surface-1)","stroke-width":2},svg);
      const hit=el("circle",{cx:xs(i),cy:ys(a.skor),r:14,fill:"transparent"},svg);
      el("text",{x:xs(i),y:H-8,"text-anchor":"middle"},svg).textContent=a.paket?"P"+a.paket:"A";
      hit.addEventListener("mousemove",ev=>showTip(ev,`<b>${a.skor}/${a.skor_maks}</b> · ${a.paket?"Paket "+a.paket:"simulasi acak"} · ${a.benar} benar<br>${new Date(a.finished_at).toLocaleString("id-ID")}`));hit.addEventListener("mouseleave",hideTip)});
    const la=tr[tr.length-1]; el("text",{x:xs(tr.length-1)+8,y:ys(la.skor)+4,style:"fill:var(--text-primary);font-weight:600"},svg).textContent=la.skor;}
  // akurasi per modul (bar horizontal, terlemah = aksen)
  const m=document.getElementById("chMod"), rows=K.modules.map(md=>[md.nama,K.akurasi_modul[md.key]]).filter(r=>r[1]&&r[1].n);
  if(!rows.length){m.innerHTML=`<p class="small">Belum ada data.</p>`}
  else{const minPct=Math.min(...rows.map(r=>r[1].pct)), W2=m.clientWidth||460, rowH=26, Lb=190, svg=el("svg",{width:W2,height:rows.length*rowH+4,role:"img","aria-label":"Akurasi per modul"},m);
    rows.forEach(([nm,v],i)=>{const y=i*rowH+3, w=(W2-Lb-44)*v.pct/100, weak=v.pct===minPct;
      el("text",{x:Lb-8,y:y+14,"text-anchor":"end",style:weak?"fill:var(--text-primary);font-weight:650":""},svg).textContent=nm.replace(" (suplemen)","*");
      el("rect",{x:Lb,y:y+4,width:W2-Lb-44,height:12,rx:4,fill:"var(--grid)"},svg);
      el("rect",{x:Lb,y:y+4,width:Math.max(w,2),height:12,rx:4,fill:weak?"var(--series-2)":"var(--series-1)"},svg);
      el("text",{x:W2-38,y:y+14},svg).textContent=v.pct.toFixed(0)+"%";
      const hit=el("rect",{x:0,y,width:W2,height:rowH,fill:"transparent"},svg);
      hit.addEventListener("mousemove",ev=>showTip(ev,`<b>${esc(nm)}</b>: ${v.benar}/${v.n} benar (${v.pct}%)`));hit.addEventListener("mouseleave",hideTip)});
    m.insertAdjacentHTML("beforeend",`<p class="small">* suplemen (di luar modul Anda). Oranye = modul terlemah → prioritas belajar.</p>`);}
  // status per paket (bar horizontal: skor terbaik; abu-abu = belum dikerjakan)
  const pk=document.getElementById("chPaket"), PP=K.per_paket||{}, keys=Object.keys(PP);
  if(!keys.length){pk.innerHTML=`<p class="small">Belum ada data paket.</p>`}
  else{const W3=pk.clientWidth||300, rowH=28, Lb=64, Rv=78, svg=el("svg",{width:W3,height:keys.length*rowH+4,role:"img","aria-label":"Skor terbaik per paket tryout"},pk), mx=K.rules.skor_maks;
    keys.forEach((k,i)=>{const p=PP[k], y=i*rowH+3, bw=W3-Lb-Rv;
      el("text",{x:Lb-8,y:y+15,"text-anchor":"end"},svg).textContent="Paket "+k;
      el("rect",{x:Lb,y:y+5,width:bw,height:12,rx:4,fill:"var(--grid)"},svg);
      if(p.n) el("rect",{x:Lb,y:y+5,width:Math.max(2,bw*p.best/mx),height:12,rx:4,fill:"var(--series-1)"},svg);
      el("text",{x:W3-Rv+6,y:y+15,style:p.n?"fill:var(--text-primary);font-weight:600":""},svg).textContent=p.n?`${p.best} · ${p.n}×`:"belum";
      const hit=el("rect",{x:0,y,width:W3,height:rowH,fill:"transparent"},svg);
      hit.addEventListener("mousemove",ev=>showTip(ev,p.n?`<b>Paket ${k}</b>: terbaik ${p.best}, terakhir ${p.last} (${p.n}× dikerjakan)`:`<b>Paket ${k}</b>: belum dikerjakan`));hit.addEventListener("mouseleave",hideTip)});}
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
renderReady(API?D.skb:browserReady(D.skb));
(async()=>{ await showSync(); const s=await apiGet("/api/state"); if(s) renderReady(s); })();
</script></body></html>
"""

if __name__ == "__main__":
    print(build())
