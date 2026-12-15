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


# Label jadwal di config.SCHEDULE -> nama tahapan di API SSCASN /portal/api/tahapan
TAHAPAN_MAP = {
    "Pendaftaran SSCASN": "Pendaftaran",
    "Pengumuman hasil seleksi administrasi": "Pengumuman Hasil Seleksi Administrasi",
    "Pengumuman pasca sanggah administrasi": "Pengumuman Pasca Sanggah Administrasi",
    "Pengumuman daftar peserta SKD": "Pengumuman Jadwal SKD/Selkom",
    "Pelaksanaan SKD": "Pelaksanaan SKD/Selkom",
    "Pengumuman hasil SKD": "Pengumuman Hasil SKD/Selkom",
    "Pelaksanaan SKB CAT": "Pelaksanaan SKB CAT/SKT CAT/SKTT CAT Metode CAT",
    "Pengumuman hasil akhir": "Pengumuman Pra Sanggah Hasil Integrasi Akhir",
}


def _schedule(tahapan):
    """Jadwal dari API tahapan SSCASN bila ada (mengikuti perpanjangan/perubahan), selain itu dari config."""
    if not tahapan:
        return [list(s) for s in SCHEDULE], []
    by = {t["nama"]: t for t in tahapan if t.get("nama")}
    out, diffs = [], []
    for a, b, label in SCHEDULE:
        t = by.get(TAHAPAN_MAP.get(label))
        if t:
            na, nb = t["tanggal_mulai"][:10], t["tanggal_akhir"][:10]
            if label != "Pendaftaran SSCASN" and (na, nb) != (a, b) or label == "Pendaftaran SSCASN" and nb != b:
                diffs.append("%s: %s–%s → %s–%s" % (label, a, b, na, nb))
            a, b = (a if label == "Pendaftaran SSCASN" else na), nb  # mulai pendaftaran = 27 Nov (BPS); API pakai 23.59
        out.append([a, b, label])
    return out, diffs


def build():
    from .collect_sscasn import load_status, load_tahapan
    from .web import write_version
    monitor = load_status()
    tahapan, _ = load_tahapan()
    schedule, sched_diffs = _schedule(tahapan)
    quota = dict(QUOTA)
    for t in monitor.get("target_rows") or []:  # kuota dari API SSCASN terbaru (sumber resmi)
        if t.get("formation_type") in quota and t.get("quota") is not None:
            quota[t["formation_type"]] = int(t["quota"])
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
        "quota": quota, "skb_cap": SKB_MULTIPLIER * quota["UMUM"], "personal": PERSONAL,
        "stages": [{"field": f, "label": l, "release": rel,
                    "actual": actual.get(f) if actual.get(f) and actual[f]["data_status"] == "verified_official" else None,
                    "reported": actual.get(f) if actual.get(f) and actual[f]["data_status"] != "verified_official" else None,
                    "est": est["metrics"][m]} for f, l, rel, m in STAGES],
        "est": est, "series": series, "provinces": provinces, "prov_file": prov_file,
        "bench": {"summary": bench["summary"], "mins": [r["skd_min"] for r in bench["per_formasi"]],
                  "caveats": bench["caveats"], "url": bench["source_url"]},
        "sources": sources, "issues": [{"level": a, "scope": b, "msg": c} for a, b, c in issues],
        "schedule": schedule, "drift": drift,
        "monitor": dict(monitor, sched_diffs=sched_diffs, quota_changed=quota != QUOTA,
                        tahapan=[t for t in tahapan or [] if t.get("nama")]),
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
    public = {k: v for k, v in payload.items() if k != "skb"}
    (OUT / "data.json").write_text(json.dumps(public, ensure_ascii=False), encoding="utf-8")
    write_version()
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
.live .dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:8px;vertical-align:middle;background:var(--text-secondary)}
.live .dot.on{background:var(--accent);animation:pulse 2s ease-in-out infinite}.live .dot.off{background:transparent;border:2px solid var(--accent)}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}
@media (prefers-reduced-motion:reduce){.live .dot.on{animation:none}#app{transition:none}}
.sw{display:inline-block;width:14px;height:10px;vertical-align:middle;margin-right:6px;border-radius:2px}
.sw.hatch{background:repeating-linear-gradient(135deg,var(--surface-1) 0 2px,var(--series-1) 2px 4px);border:1px solid var(--series-1)}
.mk{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--series-1);vertical-align:middle;margin-right:6px}
.mk.sq{border-radius:0}
.linkbtn{font:inherit;background:none;border:0;padding:0 2px;min-height:24px;color:var(--accent);text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.linkbtn:disabled{opacity:.6;cursor:wait}
.livegrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:10px 18px;margin-top:12px}
.livegrid>div{display:flex;flex-direction:column;gap:2px;border-left:2px solid var(--grid);padding-left:10px;min-width:0}
.livegrid b{font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
#app{transition:opacity .2s}#app.stale{opacity:.55}
"""

TEMPLATE = r"""<!doctype html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prakom BPS Aceh · Dashboard Formasi CPNS 2026</title>
<meta name="description" content="Pemantauan pelamar, estimasi persaingan, dan kesiapan SKD/SKB formasi Pranata Komputer Ahli Pertama BPS Provinsi Aceh.">
<!--__HEAD__-->
<style>/*__CSS__*/</style></head>
<body><div class="viz-root"><!--__NAV__--><main class="wrap" id="app"></main><!--__FOOT__--><div id="tip" role="tooltip"></div></div>
<script>/*__SYNC__*/
let D=/*__DATA__*/null;
const fmt=n=>n==null?"—":Number(n).toLocaleString("id-ID");
const f1=n=>n==null?"—":Number(n).toLocaleString("id-ID",{maximumFractionDigits:1});
const rng=e=>`${fmt(e.p10)}–${fmt(e.p90)}`;
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const kfmt=v=>v>=1e6?f1(v/1e6)+" jt":v>=1e4?fmt(Math.round(v/1e3))+" rb":fmt(v);
const pct=v=>v==null?"—":f1(v)+"%";
const tip=document.getElementById("tip");
function showTip(ev,html){tip.innerHTML=html;tip.style.display="block";const r=tip.getBoundingClientRect();
  tip.style.left=Math.max(8,Math.min(ev.clientX+14,innerWidth-r.width-8))+"px";
  tip.style.top=(ev.clientY+r.height+28>innerHeight?ev.clientY-r.height-14:ev.clientY+14)+"px"}
function hideTip(){tip.style.display="none"}
addEventListener("scroll",hideTip,{passive:true});
const STATUS_LABEL={verified_official:"Resmi terverifikasi",official_aggregate:"Agregat resmi",independently_reported:"Dilaporkan media",community_reported:"Komunitas/pihak ketiga",statistical_estimate:"Estimasi statistik"};
const app=document.getElementById("app");
const DAY=864e5, TZ="Asia/Jakarta";
const dShort=s=>new Date(String(s).slice(0,10)+"T00:00:00+07:00").toLocaleDateString("id-ID",{timeZone:TZ,day:"numeric",month:"short"});
// waktu observasi: jam 00:00Z = jam tidak diketahui -> tanggal saja
const tLabel=t=>/T00:00:00Z$/.test(t)?new Date(t).toLocaleDateString("id-ID",{timeZone:"UTC",day:"numeric",month:"short"})
  :new Date(t).toLocaleString("id-ID",{timeZone:TZ,day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"})+" WIB";
const tDay=t=>new Date(t).toLocaleDateString("id-ID",{timeZone:TZ,day:"numeric",month:"short"});
const sec=(no,title,jp)=>`<h2 class="sec"><span class="no">${no}</span><span>${title}</span><span class="jp" aria-hidden="true">${jp}</span></h2>`;
const wib=s=>s?new Date(s).toLocaleString("id-ID",{timeZone:TZ,day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"})+" WIB":"—";
const ago=s=>{if(!s)return "";const m=Math.max(0,Math.round((Date.now()-new Date(s))/6e4));return m<1?"baru saja":m<60?`${m} menit lalu`:m<2880?`${Math.round(m/60)} jam lalu`:`${Math.round(m/1440)} hari lalu`};
const until=s=>{const ms=new Date(s)-Date.now();if(ms<=0)return "sudah lewat";const m=Math.floor(ms/6e4),d=Math.floor(m/1440),h=Math.floor(m%1440/60);
  return d?`${d} hari ${h} jam lagi`:h?`${h} jam ${m%60} menit lagi`:`${m} menit lagi`};
const dayStart=s=>+new Date(s+"T00:00:00+07:00"), dayEnd=s=>+new Date(s+"T23:59:00+07:00");
const tbl=(k,title,head,rows,minw=480)=>`<details data-k="${k}"><summary>${title}</summary><div class="scroll"><table style="min-width:${minw}px"><tr>${head.map(c=>`<th${c[1]?' class="n"':""}>${c[0]}</th>`).join("")}</tr>${rows.map(r=>`<tr>${r.map((v,i)=>`<td${head[i][1]?' class="n"':""}>${v}</td>`).join("")}</tr>`).join("")}</table></div></details>`;

// ---------- data turunan (dihitung ulang setiap render) ----------
let E,M,I,MO,X;
function derive(){
  E=D.est;M=E.metrics;I=E.inputs;MO=D.monitor||{};
  const g=k=>(D.series[k]||[]).slice().sort((a,b)=>a.t<b.t?-1:1);
  const A=g("BPS_ALL:applicant_count"),S=g("BPS_ALL:submitted_count"),NA=g("NASIONAL:applicant_count"),NSb=g("NASIONAL:submitted_count");
  const at=(arr,t)=>{const p=arr.find(p=>p.t===t);return p?p.v:null};
  const qB=MO.bps_quota_sum||(D.quota_bps)||7285, qN=MO.quota_total||null;
  const close=dayEnd(D.schedule[0][1]);
  const both=(a,b)=>a.filter(p=>at(b,p.t)!=null).map(p=>({t:p.t,v:p.v,w:at(b,p.t)}));
  const rateB=both(S,A).map(p=>({t:p.t,v:100*p.v/p.w,s:p.v,a:p.w})), rateN=both(NSb,NA).map(p=>({t:p.t,v:100*p.v/p.w,s:p.v,a:p.w}));
  const share=both(A,NA).map(p=>({t:p.t,v:100*p.v/p.w,b:p.v,n:p.w}));
  const daily=A.slice(1).map((p,i)=>{const q=A[i],days=(new Date(p.t)-new Date(q.t))/DAY;return {from:q.t,to:p.t,dv:p.v-q.v,days,v:(p.v-q.v)/days}});
  const lastA=A[A.length-1], lastNA=NA[NA.length-1];
  const leftDays=lastA?Math.max(0,(close-new Date(lastA.t))/DAY):0;
  const implied=lastA&&leftDays>0?{p10:(M.bps_final.p10-lastA.v)/leftDays,p50:(M.bps_final.p50-lastA.v)/leftDays,p90:(M.bps_final.p90-lastA.v)/leftDays}:null;
  const pair=share[share.length-1];
  X={A,S,NA,NSb,at,qB,qN,close,rateB,rateN,share,daily,lastA,lastNA,leftDays,implied,pair};
}

// ---------- svg helpers ----------
const NS="http://www.w3.org/2000/svg";
function el(tag,attrs,parent){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);parent&&parent.appendChild(e);return e}
function txt(parent,x,y,s,attrs={}){const t=el("text",{x,y,...attrs},parent);t.textContent=s;return t}
function ticks(max,n=4){const raw=max/n,p=10**Math.floor(Math.log10(raw||1));const step=[1,2,2.5,5,10].map(m=>m*p).find(s=>s>=raw);return {step,top:Math.ceil(max/step)*step||step}}
function hover(node,html){node.addEventListener("pointermove",ev=>showTip(ev,html));node.addEventListener("pointerleave",hideTip);node.addEventListener("pointerdown",ev=>showTip(ev,html))}
// batang dengan ujung data membulat 4px, menempel di baseline
function hbar(svg,x,y,w,h,attrs){const r=Math.min(4,w/2,h/2);w=Math.max(w,0);
  return el("path",{d:`M${x},${y}h${w-r}a${r},${r} 0 0 1 ${r},${r}v${h-2*r}a${r},${r} 0 0 1 ${-r},${r}h${-(w-r)}z`,...attrs},svg)}
function vbar(svg,x,yTop,w,base,attrs){const h=Math.max(base-yTop,0),r=Math.min(4,w/2,h/2);
  return el("path",{d:`M${x},${base}v${-(h-r)}a${r},${r} 0 0 1 ${r},${-r}h${w-2*r}a${r},${r} 0 0 1 ${r},${r}v${h-r}z`,...attrs},svg)}
function hatch(svg,id,color){const defs=el("defs",{},svg),p=el("pattern",{id,width:6,height:6,patternUnits:"userSpaceOnUse",patternTransform:"rotate(45)"},defs);
  el("rect",{width:6,height:6,fill:"var(--surface-1)"},p);el("line",{x1:0,y1:0,x2:0,y2:6,stroke:color,"stroke-width":2.4},p);return `url(#${id})`}
function marker(svg,shape,cx,cy,color){return shape==="sq"?el("rect",{x:cx-4.5,y:cy-4.5,width:9,height:9,fill:color,stroke:"var(--surface-1)","stroke-width":2},svg)
  :el("circle",{cx,cy,r:4.5,fill:color,stroke:"var(--surface-1)","stroke-width":2},svg)}
function noData(host,msg){host.innerHTML=`<p class="small">${msg||"Belum ada data."}</p>`}

// grafik deret waktu: satu sumbu y, crosshair + tooltip, label nilai akhir, opsional proyeksi
function timeChart(id,o){
  const host=document.getElementById(id); if(!host) return; host.innerHTML="";
  const pts=o.series.flatMap(s=>s.pts); if(!pts.length) return noData(host);
  const W=host.clientWidth||600, narrow=W<520, H=o.h||(narrow?210:250), L=narrow?42:54, R=o.proj?(narrow?58:84):(narrow?46:60), T=18, B=26;
  const ts=pts.map(p=>+new Date(p.t)); let t0=Math.min(...ts)-DAY/2, t1=Math.max(...ts)+DAY/2;
  if(o.proj) t1=Math.max(t1,o.proj.t+DAY/3);
  const vmax=Math.max(...pts.map(p=>p.v),o.proj?o.proj.p90:0,o.ref?o.ref.v:0)*1.04, tk=ticks(vmax,narrow?3:4);
  const x=t=>L+(t-t0)/(t1-t0)*(W-L-R), y=v=>T+(1-v/tk.top)*(H-T-B);
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":o.aria},host);
  for(let v=0;v<=tk.top+1e-9;v+=tk.step){el("line",{x1:L,x2:W-R,y1:y(v),y2:y(v),stroke:v?"var(--grid)":"var(--axis)","stroke-width":1},svg);txt(svg,L-7,y(v)+4,o.yFmt(v),{"text-anchor":"end"})}
  const nDays=Math.round((t1-t0)/DAY), every=Math.max(1,Math.ceil(nDays/(narrow?4:7)));
  let d0=dayStart(new Date(t0).toLocaleDateString("en-CA",{timeZone:TZ})); while(d0<t0) d0+=DAY;
  for(let d=d0,k=0;d<=t1;d+=DAY,k++){ if(k%every) continue; txt(svg,x(d),H-7,tDay(d),{"text-anchor":"middle"})}
  const now=Date.now();
  if(now>t0&&now<t1){el("line",{x1:x(now),x2:x(now),y1:T-6,y2:H-B,stroke:"var(--accent)","stroke-width":1},svg);
    txt(svg,x(now)+(x(now)>W-R-70?-4:4),T-8,"hari ini",{"text-anchor":x(now)>W-R-70?"end":"start",style:"fill:var(--accent);font-weight:600"})}
  if(o.proj){const p=o.proj,x0=x(+new Date(p.from.t)),y0=y(p.from.v),xc=x(p.t);
    el("line",{x1:xc,x2:xc,y1:T,y2:H-B,stroke:"var(--axis)","stroke-width":1},svg);
    txt(svg,xc-4,T+10,"tutup "+tDay(p.t),{"text-anchor":"end"});
    el("path",{d:`M${x0},${y0}L${xc},${y(p.p90)}L${xc},${y(p.p10)}Z`,fill:p.color,"fill-opacity":.1},svg);
    el("line",{x1:x0,y1:y0,x2:xc,y2:y(p.p50),stroke:p.color,"stroke-width":2,"stroke-dasharray":"5 4","stroke-linecap":"round"},svg);
    el("line",{x1:xc,x2:xc,y1:y(p.p90),y2:y(p.p10),stroke:p.color,"stroke-width":2},svg);
    [p.p10,p.p90].forEach(v=>el("line",{x1:xc-5,x2:xc+5,y1:y(v),y2:y(v),stroke:p.color,"stroke-width":2},svg));
    el("circle",{cx:xc,cy:y(p.p50),r:4.5,fill:"var(--surface-1)",stroke:p.color,"stroke-width":2},svg);
    txt(svg,xc+8,y(p.p50)+4,"≈"+o.yFmt(p.p50),{style:"fill:var(--text-primary);font-weight:600"});
    txt(svg,xc+8,y(p.p50)+17,narrow?"":"P10–P90",{});}
  if(o.ref){const yr=y(o.ref.v);el("line",{x1:L,x2:W-R,y1:yr,y2:yr,stroke:"var(--text-secondary)","stroke-width":1},svg);txt(svg,W-R,yr-5,o.ref.label,{"text-anchor":"end"})}
  const ends=[];
  o.series.forEach(s=>{ if(!s.pts.length) return;
    if(s.pts.length>1) el("path",{d:s.pts.map((p,i)=>(i?"L":"M")+x(+new Date(p.t))+","+y(p.v)).join(""),fill:"none",stroke:s.color,"stroke-width":2,"stroke-linejoin":"round","stroke-linecap":"round"},svg);
    s.pts.forEach(p=>marker(svg,s.shape,x(+new Date(p.t)),y(p.v),s.color));
    const l=s.pts[s.pts.length-1], lab=o.endFmt?o.endFmt(l.v):o.yFmt(l.v), lx=x(+new Date(l.t));
    if(o.proj&&s===o.series[0]) txt(svg,lx-7,y(l.v)-9,lab,{"text-anchor":"end",style:"fill:var(--text-primary);font-weight:600"});
    else ends.push({x:lx+9,y:y(l.v)+4,s:lab})});
  ends.sort((a,b)=>a.y-b.y).forEach((e,i,a)=>{if(i&&e.y-a[i-1].y<13)e.y=a[i-1].y+13;txt(svg,e.x,e.y,e.s,{style:"fill:var(--text-primary);font-weight:600"})});
  // crosshair: menempel ke tanggal observasi terdekat
  const keys=[...new Set(pts.map(p=>p.t))].map(t=>({k:t,x:x(+new Date(t))})); if(o.proj) keys.push({k:"__proj",x:x(o.proj.t)});
  const guide=el("line",{y1:T,y2:H-B,stroke:"var(--text-primary)","stroke-width":1,visibility:"hidden","pointer-events":"none"},svg);
  const ov=el("rect",{x:L,y:T,width:W-L-R+(o.proj?12:0),height:H-T-B,fill:"transparent",style:"cursor:crosshair;touch-action:pan-y"},svg);
  const move=ev=>{const r=svg.getBoundingClientRect(),mx=(ev.clientX-r.left)*W/r.width;
    const b=keys.reduce((a,c)=>Math.abs(c.x-mx)<Math.abs(a.x-mx)?c:a);
    guide.setAttribute("x1",b.x);guide.setAttribute("x2",b.x);guide.setAttribute("visibility","visible");showTip(ev,o.tip(b.k))};
  ov.addEventListener("pointermove",move);ov.addEventListener("pointerdown",move);
  ov.addEventListener("pointerleave",()=>{guide.setAttribute("visibility","hidden");hideTip()});
}

// ---------- render seluruh halaman ----------
function render(){
  derive();
  const openD=new Set([...app.querySelectorAll("details[data-k]")].filter(d=>d.open).map(d=>d.dataset.k)), sy=scrollY;
  const nextRelease=D.schedule.find(s=>s[1]>=D.today);
  const regOpen=Date.now()<X.close;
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
  <div><dt>Formasi umum</dt><dd>${D.quota.UMUM}<small>kursi · disabilitas ${D.quota["PENYANDANG DISABILITAS"]}</small></dd></div>
  <div><dt>Pelamar seluruh BPS</dt><dd>${X.lastA?kfmt(X.lastA.v):"—"}<small>${X.lastA?esc(tLabel(X.lastA.t))+" · "+f1(X.lastA.v/X.qB)+" per kursi":"belum ada data"}</small></dd></div>
  <div><dt>Estimasi pelamar Prakom Aceh</dt><dd>≈${fmt(M.umum_applicants.p50)}<small>P10–P90 ${rng(M.umum_applicants)} · formasi umum</small></dd></div>
  <div>${regOpen?`<dt>Pendaftaran ditutup</dt><dd>${esc(dShort(D.schedule[0][1]))}<small data-until="${new Date(X.close).toISOString()}">${until(X.close)}</small></dd>`
    :!nextRelease?`<dt>Jadwal</dt><dd>—<small>semua tahap selesai</small></dd>`:nextRelease[0]<=D.today?`<dt>Sedang berlangsung</dt><dd>s.d. ${esc(dShort(nextRelease[1]))}<small>${esc(nextRelease[2])}</small></dd>`:`<dt>Tahap berikutnya</dt><dd>${esc(dShort(nextRelease[0]))}<small>${esc(nextRelease[2])} · <span data-until="${new Date(dayStart(nextRelease[0])).toISOString()}">${until(dayStart(nextRelease[0]))}</span></small></dd>`}</div>
 </dl>
</header>
<div class="callout"><b>Status data.</b> Jumlah pelamar <i>per formasi</i> Prakom Aceh <b>tidak dipublikasikan</b> oleh SSCASN/BKN selama pendaftaran
(API publik hanya memuat kuota). Angka aktual pertama yang realistis: <b>pengumuman hasil seleksi administrasi BPS, 5–8 Januari 2027</b>.
Sampai saat itu, angka Prakom Aceh di bawah adalah <b>estimasi</b> dari agregat BPS yang dirilis BKN.
<div class="small" style="margin-top:6px">Halaman dibangun ${esc(wib(D.generated_at))} · grafik digambar ulang otomatis saat data baru masuk.</div></div>`;

  // ---- pemantauan otomatis
  if(MO.last_check){
    const alerts=[...(MO.events||[]),...(MO.sched_diffs||[]).map(d=>"Jadwal di SSCASN berbeda dari pengumuman: "+d),...(MO.quota_changed?["Kuota di API SSCASN berbeda dari pengumuman BPS"]:[])];
    const http=location.protocol.startsWith("http");
    h+=`<div class="card live" style="margin-top:14px"><div class="chart-head"><b><span class="dot ${MO.ok?"on":"off"}"></span>Pemantauan otomatis SSCASN</b>
     <span class="small mono">${esc(MO.interval||"")}${http?` · <button class="linkbtn" id="chk" type="button">cek sekarang</button>`:""}</span></div>
     <div class="livegrid">
      <div><span class="label">Dicek terakhir</span><b>${esc(wib(MO.last_check))}</b><span class="small" data-ago="${esc(MO.last_check)}">${esc(ago(MO.last_check))}</span></div>
      <div><span class="label">Data formasi berubah</span><b>${esc(wib(MO.last_change))}</b><span class="small" data-ago="${esc(MO.last_change)}">${esc(ago(MO.last_change))}</span></div>
      <div><span class="label">Kuota Prakom Aceh (API)</span><b>${(MO.target_rows||[]).map(t=>`${t.quota} ${t.formation_type==="UMUM"?"umum":"disabilitas"}`).join(" + ")||"—"}</b><span class="small">${fmt(MO.rows_bps)} baris formasi BPS · kuota BPS ${fmt(MO.bps_quota_sum)}</span></div>
      <div><span class="label">Kuota nasional (API)</span><b>${fmt(MO.quota_total)}</b><span class="small">${fmt(MO.rows_total)} baris formasi</span></div>
      <div><span class="label">Field jumlah pelamar di API</span><b>${(MO.new_keys||[]).length?esc(MO.new_keys.join(", ")):"belum ada"}</b><span class="small">${MO.ok?"pengambilan terakhir berhasil":`<b class="red">gagal${MO.error?": "+esc(String(MO.error).slice(0,100)):""}</b>`}</span></div>
     </div>
     ${alerts.length?`<div class="callout" style="margin-top:10px"><b>Perubahan terdeteksi${MO.events_at?" ("+esc(wib(MO.events_at))+")":""}:</b><ul class="small">${alerts.map(a=>`<li>${esc(a)}</li>`).join("")}</ul></div>`:""}
     <p class="small" style="margin:8px 0 0">Jumlah pelamar tidak tersedia di API SSCASN. Angka pelamar BPS/nasional diambil otomatis tiap jam dari salinan infografik harian BKN, yang sudah dicocokkan dengan kutipan media (lihat tabel sumber). Setiap data baru membangun ulang situs; halaman yang sedang terbuka memuat <code>data.json</code> dan menggambar ulang grafik tanpa reload.</p></div>`;
  }

  // ---- 01 Prakom Aceh
  h+=sec("01","Corong seleksi Prakom Aceh","応募者")+`<p class="sub">Formasi umum, ${D.quota.UMUM} kursi. Batang arsir = estimasi median dengan garis P10–P90; batang penuh = angka aktual/aturan resmi.</p>
  <div class="card"><div class="chart-head"><b>Dari pelamar ke ${D.quota.UMUM} kursi: perkiraan jumlah orang di tiap tahap</b><span class="small">skala linear</span></div>
   <div class="legend"><span><span class="sw hatch"></span>Estimasi median</span><span><span class="key" style="background:var(--text-primary);height:2px"></span>Rentang P10–P90</span><span><span class="sw" style="background:var(--series-1)"></span>Aktual / aturan</span><span><span class="sw" style="background:var(--accent)"></span>Kursi</span></div>
   <div id="chFunnel"></div>
   ${tbl("tFunnel","Tabel corong",[["Tahap"],["Aktual",1],["P10",1],["Median",1],["P90",1],["Rilis"]],
     D.stages.map(s=>[esc(s.label),s.actual?fmt(s.actual.value):s.reported?fmt(s.reported.value)+"*":"—",fmt(s.est.p10),fmt(s.est.p50),fmt(s.est.p90),esc(s.release)])
     .concat([["Kursi formasi umum",fmt(D.quota.UMUM),"","","","Aktual"]]))}</div>
  <div class="funnel" style="margin-top:14px">`;
  for(const s of D.stages){
    const a=s.actual, r=s.reported;
    h+=`<div class="stage"><div class="name"><b>${esc(s.label)}</b><span class="small">Rilis: ${esc(s.release)}</span></div>`;
    h+= a?`<div class="card"><span class="badge b-act">Aktual</span><div class="val">${fmt(a.value)}</div><div class="small"><a href="${esc(a.source_url)}" target="_blank" rel="noopener">${esc(a.source)}</a> · ${esc(a.timestamp)}</div></div>`
         : r?`<div class="card"><span class="badge b-rep">Dilaporkan</span><div class="val">${fmt(r.value)}</div><div class="small">${esc(r.source)} · ${esc(STATUS_LABEL[r.data_status])}</div></div>`
         : `<div class="card"><span class="badge b-act" style="opacity:.5">Aktual</span><div class="val na">Belum tersedia</div><div class="small">Belum ada angka resmi untuk formasi ini.</div></div>`;
    h+=`<div class="card est"><span class="badge b-est">Estimasi</span><div class="val">${s.est.p10===s.est.p90?"maks "+fmt(s.est.p50):rng(s.est)}</div><div class="small">median ≈ ${fmt(s.est.p50)}</div></div></div>`;
  }
  const aps=M.applicants_per_seat, topShare=M.skb_top_share;
  h+=`</div><div class="grid g4" style="margin-top:18px">
  <div class="card est"><span class="badge b-est">Estimasi</span><div class="label" style="margin-top:8px">Pelamar submit per kursi umum</div><div class="val">${f1(aps.p10)}–${f1(aps.p90)}</div><div class="small">median ≈ ${f1(aps.p50)} : 1</div></div>
  <div class="card est"><span class="badge b-est">Estimasi</span><div class="label" style="margin-top:8px">Agar masuk SKB, perlu di</div><div class="val">${Math.round(topShare.p10*100)}–${Math.round(topShare.p90*100)}%<span class="unit"> teratas</span></div><div class="small">dari peserta hadir SKD (peringkat ≤ ${D.skb_cap} & lolos ambang batas)</div></div>
  <div class="card pop"><span class="badge b-act">Aktual</span><div class="label" style="margin-top:8px">Kursi SKB formasi umum</div><div class="val">${D.skb_cap}</div><div class="small">Pengumuman BPS B-2/02000/KP.100/2026 bag. VIII.3</div></div>
  <div class="card"><span class="badge b-act">Aktual</span><div class="label" style="margin-top:8px">Bobot nilai akhir</div><div class="val">40 / 60</div><div class="small">40% SKD · 60% SKB (CAT BKN)</div></div></div>`;

  // ---- 02 monitoring BPS
  const projOK=X.lastA&&+new Date(X.lastA.t)<X.close;
  h+=sec("02","Monitoring pelamar BPS","監視")+`<p class="sub">Agregat seluruh BPS (${fmt(X.qB)} kursi) dari rekap BKN yang dikutip media, ditambah proyeksi model sampai pendaftaran ditutup. Ini input model, <b>bukan</b> jumlah pelamar Prakom Aceh.</p>
  <div class="card"><div class="chart-head"><b>Pelamar seluruh BPS: memilih formasi dan submit, dengan proyeksi sampai ${esc(dShort(D.schedule[0][1]))}</b><span class="small">orang</span></div>
   <div class="legend"><span><span class="mk"></span>Memilih formasi</span><span><span class="mk sq" style="background:var(--series-2)"></span>Submit</span>${projOK?`<span><span class="sw" style="background:var(--series-1);opacity:.25"></span>Proyeksi memilih formasi (P10–P90, garis putus = median)</span>`:""}</div>
   <div id="chBps"></div>
   ${tbl("tBps","Tabel data & perubahan",[["Waktu data"],["Memilih formasi",1],["Δ",1],["Submit",1],["% submit",1],["Sumber"]],
     X.A.map((p,i)=>{const s=X.at(X.S,p.t);return [esc(tLabel(p.t)),fmt(p.v),i?"+"+fmt(p.v-X.A[i-1].v):"—",fmt(s),s?pct(100*s/p.v):"—",`${esc(p.src)} <span class="small">· ${esc(STATUS_LABEL[p.status])}</span>`]})
     .concat(projOK?[[`Proyeksi ${esc(dShort(D.schedule[0][1]))}`,"≈"+fmt(M.bps_final.p50),"","","",`estimasi model, P10–P90 ${rng(M.bps_final)}`]]:[]),640)}</div>
  <div class="grid g3" style="margin-top:14px">
   <div class="card"><b>Pelamar baru BPS per hari</b><p class="small" style="margin:2px 0 8px">Rata-rata per hari di antara dua rekap BKN.${X.implied?" Garis = laju yang dibutuhkan untuk mencapai proyeksi median.":""}</p><div id="chDaily"></div>
    ${tbl("tDaily","Tabel laju",[["Periode"],["Tambahan",1],["Hari",1],["Per hari",1]],X.daily.map(d=>[esc(tDay(d.from)+" → "+tDay(d.to)),"+"+fmt(d.dv),f1(d.days),fmt(Math.round(d.v))]),360)}</div>
   <div class="card"><b>Persentase pelamar yang sudah submit</b><p class="small" style="margin:2px 0 8px">Submit ÷ memilih formasi. Yang belum submit tidak ikut seleksi administrasi.</p>
    <div class="legend"><span><span class="mk" style="background:var(--series-2)"></span>BPS</span><span><span class="mk sq"></span>Nasional</span></div><div id="chRate"></div>
    ${tbl("tRate","Tabel persentase submit",[["Waktu"],["BPS",1],["Nasional",1]],[...new Set([...X.rateB,...X.rateN].map(p=>p.t))].sort().map(t=>{const b=X.rateB.find(p=>p.t===t),n=X.rateN.find(p=>p.t===t);return [esc(tLabel(t)),b?pct(b.v):"—",n?pct(n.v):"—"]}),360)}</div>
   <div class="card"><b>Pangsa BPS dari seluruh pelamar nasional</b><p class="small" style="margin:2px 0 8px">Pelamar BPS ÷ pelamar nasional. Input utama model estimasi (pangsa kursi BPS: ${X.qN?pct(100*X.qB/X.qN):"—"}).</p><div id="chShare"></div>
    ${tbl("tShare","Tabel pangsa",[["Waktu"],["BPS",1],["Nasional",1],["Pangsa",1]],X.share.map(p=>[esc(tLabel(p.t)),fmt(p.b),fmt(p.n),pct(p.v)]),360)}</div>
  </div>`;

  // ---- 03 persaingan
  h+=sec("03","Peta persaingan","競争")+`<div class="card"><div class="chart-head"><b>Pelamar per kursi: nasional, seluruh BPS, dan Prakom Aceh</b><span class="small">orang per kursi</span></div>
   <div class="legend"><span><span class="sw" style="background:var(--series-1)"></span>Saat ini (rekap BKN ${X.pair?esc(tLabel(X.pair.t)):""})</span><span><span class="sw hatch"></span>Akhir pendaftaran, estimasi median</span><span><span class="key" style="background:var(--text-primary);height:2px"></span>P10–P90</span></div>
   <div id="chTight"></div>
   <p class="small">Kuota: nasional ${fmt(X.qN)} dan BPS ${fmt(X.qB)} dari API SSCASN; Prakom Aceh ${D.quota.UMUM} kursi umum. Jumlah pelamar Prakom Aceh belum dipublikasikan, jadi hanya estimasi.</p></div>
  <div class="grid g3" style="margin-top:14px">
  <div class="card"><b>Kuota Prakom umum per provinsi</b><p class="small" style="margin:2px 0 12px">Sumber: API SSCASN (${esc(D.prov_file||"")}). Jumlah pelamar per provinsi tidak tersedia.</p><div id="ch2"></div>
   ${tbl("tProv","Tabel semua lokasi",[["Lokasi"],["Kursi umum",1]],D.provinces.map(p=>[esc(p[0]),fmt(p[1])]),280)}</div>
  <div class="card"><b>Benchmark: SKD terendah peserta SKB, BPS 2024</b><p class="small" style="margin:2px 0 12px">Per formasi (n=${D.bench.summary.n_formasi}); median ${D.bench.summary.median}, IQR ${D.bench.summary.p25}–${D.bench.summary.p75}. Bukan formasi Prakom, hanya konteks.</p><div id="ch3"></div>
   <details data-k="bench"><summary>Catatan benchmark</summary><ul class="small">${D.bench.caveats.map(c=>`<li>${esc(c)}</li>`).join("")}</ul><a class="small" href="${esc(D.bench.url)}" target="_blank" rel="noopener">PDF sumber</a></details></div></div>`;

  // ---- 04 linimasa
  h+=sec("04","Linimasa seleksi","日程")+`<div class="card"><div class="chart-head"><b>Jadwal seleksi CPNS BPS 2026 dan posisi hari ini</b><span class="small">${(MO.tahapan||[]).length?"tanggal dari API SSCASN":"tanggal dari pengumuman BPS"}</span></div>
   <div class="legend"><span><span class="sw" style="background:var(--muted)"></span>Selesai</span><span><span class="sw" style="background:var(--accent)"></span>Berlangsung</span><span><span class="sw" style="background:var(--series-1)"></span>Akan datang</span></div>
   <div id="chTime"></div>
   ${tbl("tTime","Tabel jadwal",[["Tahap"],["Mulai"],["Selesai"],["Status"]],D.schedule.map(([a,b,l])=>[esc(l),esc(dShort(a)),esc(dShort(b)),b<D.today?"selesai":a<=D.today?"berlangsung":"akan datang"]),420)}
   ${MO.tahapan&&MO.tahapan.length?`<details data-k="tahapan"><summary>Semua tahap BPS di SSCASN (${MO.tahapan.length})</summary><div class="scroll"><table style="min-width:520px"><tr><th>#</th><th>Tahap</th><th>Mulai</th><th>Selesai</th></tr>${MO.tahapan.map(t=>`<tr><td class="mono small">${esc(t.urutan)}</td><td>${t.link?`<a href="${esc(t.link)}" target="_blank" rel="noopener">${esc(t.nama)}</a>`:esc(t.nama)}</td><td class="mono small">${esc(t.tanggal_mulai.slice(0,16))}</td><td class="mono small">${esc(t.tanggal_akhir.slice(0,16))}</td></tr>`).join("")}</table></div></details>`:""}</div>`;

  // ---- 05 kesiapan
  h+=sec("05","Kesiapan SKD + SKB","準備")+`<p class="sub">Dari tryout SKB di halaman <a href="tryout.html">Tryout</a> dan skor SKD yang dicatat. Proyeksi kasar, bukan prediksi resmi.</p><div id="ready"></div>`;

  // ---- 06-08
  const lvlIcon={ERROR:"✕",CONFLICT:"⇄",WARN:"!",INFO:"i"};
  h+=sec("06","Validasi","検証")+`<div class="card">${D.issues.length?`<div class="scroll"><table><tr><th>Level</th><th>Cakupan</th><th>Temuan</th></tr>${D.issues.map(i=>`<tr><td><span class="status">${lvlIcon[i.level]||""} ${esc(i.level)}</span></td><td>${esc(i.scope)}</td><td>${esc(i.msg)}</td></tr>`).join("")}</table></div>`:`<span class="status ok-line">✓ Tidak ada temuan</span>`}
  <p class="small">Schema drift API SSCASN: ${D.drift.length?D.drift.map(d=>esc(d.detected_at+" "+d.new_keys)).join("; "):"tidak ada field baru sejak baseline (belum ada field jumlah pelamar)."}</p></div>
  ${sec("07","Sumber data","出典")}<div class="card"><div class="scroll"><table style="min-width:640px"><tr><th>Sumber</th><th>Status</th><th>Kepercayaan</th><th>Waktu data</th><th>Diambil</th></tr>
  ${D.sources.map(s=>`<tr><td><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.name)}</a></td><td>${esc(STATUS_LABEL[s.status])}</td><td>${esc(s.confidence)}</td><td class="mono small">${esc(s.timestamp)}</td><td class="mono small">${esc(s.retrieved_at)}</td></tr>`).join("")}</table></div></div>
  ${sec("08","Asumsi model","前提")}<div class="card small">Laju nasional terakhir ${fmt(I.nasional_rate_per_day)}/hari · sisa ${I.days_left} hari pendaftaran · pangsa BPS teramati ${(I.bps_share_observed*100).toFixed(2)}% · pangsa kursi Prakom Aceh di BPS ${(I.seat_share*100).toFixed(3)}% ·
  estimasi pelamar nasional akhir ${rng(M.nasional_final)} · BPS ${rng(M.bps_final)}. Angka aktual yang dipakai: ${Object.keys(I.actuals_used).length?esc(JSON.stringify(I.actuals_used)):"belum ada"}.
  Semua parameter & alasannya: <code>data/model_params.json</code>. Ketidakpastian terbesar: faktor minat Prakom Aceh relatif terhadap rata-rata BPS (k).</div>`;
  app.innerHTML=h;
  openD.forEach(k=>{const d=app.querySelector(`details[data-k="${k}"]`);if(d)d.open=true});
  const chk=document.getElementById("chk");
  if(chk) chk.onclick=async()=>{chk.disabled=true;chk.textContent="memeriksa…";const r=await checkData();chk.disabled=false;chk.textContent="cek sekarang";
    const s=document.getElementById("syncState");if(s&&r!=="updated"&&r!=="new")s.textContent=r==="same"?"● Data sudah terbaru · "+new Date().toLocaleTimeString("id-ID",{hour:"2-digit",minute:"2-digit"}):"● Gagal memeriksa pembaruan"};
  drawCharts(); if(lastK) renderReady(lastK);
  scrollTo(0,sy);
}

// ---------- grafik ----------
function chBps(){
  const p=X.lastA&&+new Date(X.lastA.t)<X.close?{from:X.lastA,t:X.close,p10:M.bps_final.p10,p50:M.bps_final.p50,p90:M.bps_final.p90,color:"var(--series-1)"}:null;
  timeChart("chBps",{aria:"Pelamar dan submit seluruh BPS dari waktu ke waktu, dengan proyeksi",yFmt:kfmt,endFmt:fmt,proj:p,
    series:[{name:"Memilih formasi",pts:X.A,color:"var(--series-1)",shape:"ci"},{name:"Submit",pts:X.S,color:"var(--series-2)",shape:"sq"}],
    tip:k=>{if(k==="__proj")return `<b>Proyeksi saat pendaftaran ditutup</b><br>${esc(wib(new Date(X.close).toISOString()))}<br>Memilih formasi ≈ <b>${fmt(M.bps_final.p50)}</b><br>P10–P90: ${rng(M.bps_final)}<br>≈ ${f1(M.bps_final.p50/X.qB)} pelamar per kursi BPS<br><span class="small">estimasi model, bukan data</span>`;
      const a=X.A.find(q=>q.t===k),i=X.A.indexOf(a),s=X.at(X.S,k),src=a||X.S.find(q=>q.t===k);
      return `<b>${esc(tLabel(k))}</b><br>Memilih formasi: <b>${fmt(a&&a.v)}</b>${i>0?` (+${fmt(a.v-X.A[i-1].v)} sejak ${esc(tDay(X.A[i-1].t))})`:""}<br>Submit: <b>${fmt(s)}</b>${a&&s?` (${pct(100*s/a.v)})`:""}${a?`<br>${f1(a.v/X.qB)} pelamar per kursi BPS`:""}<br><span class="small">${esc(src.src)} · ${esc(STATUS_LABEL[src.status])}</span>`}});
}
function chRate(){
  timeChart("chRate",{aria:"Persentase pelamar yang sudah submit, BPS dan nasional",yFmt:v=>Math.round(v)+"%",endFmt:v=>f1(v)+"%",h:200,
    series:[{name:"BPS",pts:X.rateB,color:"var(--series-2)",shape:"ci"},{name:"Nasional",pts:X.rateN,color:"var(--series-1)",shape:"sq"}],
    tip:k=>{const b=X.rateB.find(p=>p.t===k),n=X.rateN.find(p=>p.t===k);return `<b>${esc(tLabel(k))}</b>${b?`<br>BPS: <b>${pct(b.v)}</b> (${fmt(b.s)} dari ${fmt(b.a)})`:""}${n?`<br>Nasional: <b>${pct(n.v)}</b> (${fmt(n.s)} dari ${fmt(n.a)})`:""}`}});
}
function chShare(){
  timeChart("chShare",{aria:"Pangsa pelamar BPS dari pelamar nasional",yFmt:v=>f1(v)+"%",h:200,
    series:[{name:"Pangsa BPS",pts:X.share,color:"var(--series-2)",shape:"ci"}],ref:X.qN?{v:100*X.qB/X.qN,label:"pangsa kursi "+pct(100*X.qB/X.qN)}:null,
    tip:k=>{const p=X.share.find(q=>q.t===k);return `<b>${esc(tLabel(k))}</b><br>Pangsa BPS: <b>${pct(p.v)}</b><br>${fmt(p.b)} dari ${fmt(p.n)} pelamar nasional`}});
}
function chDaily(){
  const host=document.getElementById("chDaily"); if(!host) return; host.innerHTML="";
  const R=X.daily; if(!R.length) return noData(host);
  const W=host.clientWidth||320, H=200, L=44, Rr=8, T=16, B=26, base=H-B;
  const vmax=Math.max(...R.map(d=>d.v),X.implied?X.implied.p50:0)*1.08, tk=ticks(vmax,3), y=v=>T+(1-v/tk.top)*(base-T);
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Pelamar baru seluruh BPS per hari"},host);
  for(let v=0;v<=tk.top+1e-9;v+=tk.step){el("line",{x1:L,x2:W-Rr,y1:y(v),y2:y(v),stroke:v?"var(--grid)":"var(--axis)","stroke-width":1},svg);txt(svg,L-6,y(v)+4,kfmt(v),{"text-anchor":"end"})}
  const slot=(W-L-Rr)/R.length, bw=Math.min(24,slot*.6);
  R.forEach((d,i)=>{const cx=L+slot*(i+.5);
    vbar(svg,cx-bw/2,y(d.v),bw,base,{fill:"var(--series-1)"});
    txt(svg,cx,base+15,tDay(d.to),{"text-anchor":"middle"});
    if(i===R.length-1||slot>60) txt(svg,cx,y(d.v)-5,kfmt(Math.round(d.v)),{"text-anchor":"middle",style:"fill:var(--text-primary);font-weight:600"});
    hover(el("rect",{x:cx-Math.max(slot/2,12),y:T,width:Math.max(slot,24),height:base-T,fill:"transparent"},svg),
      `<b>${esc(tDay(d.from))} → ${esc(tDay(d.to))}</b><br>+${fmt(d.dv)} pelamar dalam ${f1(d.days)} hari<br>≈ <b>${fmt(Math.round(d.v))}</b> per hari`)});
  if(X.implied){const yr=y(X.implied.p50);el("line",{x1:L,x2:W-Rr,y1:yr,y2:yr,stroke:"var(--accent)","stroke-width":1.5},svg);
    txt(svg,L+4,yr-5,`perlu ≈${kfmt(Math.round(X.implied.p50))}/hari s.d. tutup`,{style:"fill:var(--text-primary);font-weight:600"});
    hover(el("rect",{x:L,y:yr-8,width:W-L-Rr,height:16,fill:"transparent"},svg),`<b>Laju tersirat proyeksi</b><br>Dari ${fmt(X.lastA.v)} ke median ${fmt(M.bps_final.p50)} dalam ${f1(X.leftDays)} hari<br>P10–P90: ${fmt(Math.max(0,Math.round(X.implied.p10)))}–${fmt(Math.round(X.implied.p90))} per hari`)}
}
function chTight(){
  const host=document.getElementById("chTight"); if(!host) return; host.innerHTML="";
  const p=X.pair, rows=[];
  if(X.qN) rows.push({n:"Nasional",now:p?p.n/X.qN:null,est:{p10:M.nasional_final.p10/X.qN,p50:M.nasional_final.p50/X.qN,p90:M.nasional_final.p90/X.qN},nowTxt:p?`${fmt(p.n)} pelamar ÷ ${fmt(X.qN)} kursi`:""});
  rows.push({n:"Seluruh BPS",now:p?p.b/X.qB:(X.lastA?X.lastA.v/X.qB:null),est:{p10:M.bps_final.p10/X.qB,p50:M.bps_final.p50/X.qB,p90:M.bps_final.p90/X.qB},nowTxt:p?`${fmt(p.b)} pelamar ÷ ${fmt(X.qB)} kursi`:""});
  const q=D.quota.UMUM, ua=M.umum_applicants;
  rows.push({n:"Prakom Aceh · umum",now:null,est:{p10:ua.p10/q,p50:ua.p50/q,p90:ua.p90/q},nowTxt:"tidak dipublikasikan",focus:true});
  const W=host.clientWidth||700, narrow=W<560, Lb=narrow?0:150, Rv=narrow?84:150, rowH=narrow?66:52, T=4;
  const H=rows.length*rowH+22, vmax=Math.max(...rows.map(r=>r.est.p90))*1.02, tk=ticks(vmax,narrow?3:5), x=v=>Lb+v/tk.top*(W-Lb-Rv);
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Pelamar per kursi: nasional, seluruh BPS, Prakom Aceh"},host), fillH=hatch(svg,"hT","var(--series-1)");
  for(let v=0;v<=tk.top+1e-9;v+=tk.step){el("line",{x1:x(v),x2:x(v),y1:T,y2:H-20,stroke:v?"var(--grid)":"var(--axis)","stroke-width":1},svg);txt(svg,x(v),H-6,fmt(v),{"text-anchor":"middle"})}
  rows.forEach((r,i)=>{const y0=T+i*rowH+(narrow?16:6);
    txt(svg,narrow?0:Lb-10,narrow?y0-4:y0+18,r.n,{"text-anchor":narrow?"start":"end",class:"lbl",style:r.focus?"fill:var(--accent);font-weight:900":"fill:var(--text-primary);font-weight:600"});
    const y1=y0+(narrow?2:4), y2=y1+18;
    if(r.now!=null){hbar(svg,x(0),y1,x(r.now)-x(0),12,{fill:"var(--series-1)"});txt(svg,x(r.now)+6,y1+10,f1(r.now)+" sekarang",{style:"fill:var(--text-primary);font-weight:600"})}
    else txt(svg,x(0)+2,y1+10,"belum ada data",{});
    hbar(svg,x(0),y2,x(r.est.p50)-x(0),12,{fill:fillH,stroke:"var(--series-1)","stroke-width":1});
    el("line",{x1:x(r.est.p10),x2:x(r.est.p90),y1:y2+6,y2:y2+6,stroke:"var(--text-primary)","stroke-width":2},svg);
    [r.est.p10,r.est.p90].forEach(v=>el("line",{x1:x(v),x2:x(v),y1:y2+1,y2:y2+11,stroke:"var(--text-primary)","stroke-width":2},svg));
    txt(svg,x(r.est.p90)+6,y2+10,`≈${f1(r.est.p50)} akhir`,{style:"fill:var(--text-primary);font-weight:600"});
    hover(el("rect",{x:0,y:y0-(narrow?16:6),width:W,height:rowH,fill:"transparent"},svg),
      `<b>${esc(r.n)}</b><br>Sekarang: <b>${r.now!=null?f1(r.now):"—"}</b> per kursi${r.nowTxt?` <span class="small">(${esc(r.nowTxt)})</span>`:""}<br>Akhir pendaftaran (estimasi): ≈<b>${f1(r.est.p50)}</b>, P10–P90 ${f1(r.est.p10)}–${f1(r.est.p90)}`)});
}
function chFunnel(){
  const host=document.getElementById("chFunnel"); if(!host) return; host.innerHTML="";
  const rows=D.stages.map(s=>{const a=s.actual||s.reported;return {n:s.label,a:a?a.value:null,e:s.est,cap:s.field==="skb_count"}}).concat([{n:"Kursi formasi umum",a:D.quota.UMUM,seat:true}]);
  const W=host.clientWidth||700, narrow=W<560, Lb=narrow?0:170, Rv=narrow?70:120, rowH=narrow?40:30, T=4;
  const H=rows.length*rowH+24, vmax=Math.max(...rows.map(r=>r.a!=null&&!r.e?r.a:r.e?r.e.p90:0)), tk=ticks(vmax,narrow?3:5), x=v=>Lb+v/tk.top*(W-Lb-Rv);
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Corong seleksi Prakom Aceh: estimasi jumlah orang per tahap"},host), fillH=hatch(svg,"hF","var(--series-1)");
  for(let v=0;v<=tk.top+1e-9;v+=tk.step){el("line",{x1:x(v),x2:x(v),y1:T,y2:H-20,stroke:v?"var(--grid)":"var(--axis)","stroke-width":1},svg);txt(svg,x(v),H-6,fmt(v),{"text-anchor":"middle"})}
  rows.forEach((r,i)=>{const y0=T+i*rowH, yb=narrow?y0+18:y0+8, bh=14;
    txt(svg,narrow?0:Lb-10,narrow?y0+12:y0+19,r.n,{"text-anchor":narrow?"start":"end",class:"lbl",style:r.seat?"fill:var(--accent);font-weight:900":""});
    let lab,end,tipH;
    if(r.a!=null){hbar(svg,x(0),yb,Math.max(2,x(r.a)-x(0)),bh,{fill:r.seat?"var(--accent)":"var(--series-1)"});end=x(r.a);lab=fmt(r.a)+(r.seat?" kursi":"");
      tipH=`<b>${esc(r.n)}</b><br>${r.seat?"Kebutuhan formasi umum (resmi)":"Angka aktual/dilaporkan"}: <b>${fmt(r.a)}</b>${r.e?`<br>Estimasi sebelumnya: ${rng(r.e)}`:""}`}
    else{const e=r.e;hbar(svg,x(0),yb,Math.max(2,x(e.p50)-x(0)),bh,{fill:fillH,stroke:"var(--series-1)","stroke-width":1});end=x(e.p50);
      if(e.p90>e.p10){el("line",{x1:x(e.p10),x2:x(e.p90),y1:yb+bh/2,y2:yb+bh/2,stroke:"var(--text-primary)","stroke-width":2},svg);
        [e.p10,e.p90].forEach(v=>el("line",{x1:x(v),x2:x(v),y1:yb+2,y2:yb+bh-2,stroke:"var(--text-primary)","stroke-width":2},svg));end=x(e.p90)}
      lab=r.cap?"maks "+fmt(e.p50):"≈"+fmt(e.p50);
      tipH=`<b>${esc(r.n)}</b><br>${r.cap?`Maksimal <b>${fmt(e.p50)}</b> orang (3× kebutuhan, bila cukup yang lolos ambang batas)`:`Estimasi median ≈ <b>${fmt(e.p50)}</b><br>P10–P90: ${rng(e)}`}`}
    txt(svg,end+6,yb+bh-3,lab,{style:"fill:var(--text-primary);font-weight:600"});
    hover(el("rect",{x:0,y:y0,width:W,height:rowH,fill:"transparent"},svg),tipH)});
}
function chQuota(){
  const host=document.getElementById("ch2"); if(!host) return; host.innerHTML="";
  let P=D.provinces.slice(0,12); const ai=D.provinces.findIndex(p=>p[0]==="Aceh"); if(ai>=12) P=P.slice(0,11).concat([D.provinces[ai]]);
  const W=host.clientWidth||340, rowH=26, L=Math.min(150,W*.42), R=34, H=P.length*rowH+6, max=Math.max(...P.map(p=>p[1]));
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Kuota Prakom umum per provinsi, 12 terbesar"},host);
  P.forEach(([name,v],i)=>{const yy=i*rowH+3, w=(W-L-R)*v/max, isA=name==="Aceh";
    txt(svg,L-8,yy+15,name,{"text-anchor":"end",class:"lbl",style:isA?"fill:var(--accent);font-weight:900":""});
    hbar(svg,L,yy+4,Math.max(w,2),14,{fill:isA?"var(--accent)":"var(--series-1)"});
    txt(svg,L+w+6,yy+15,v,{style:"fill:var(--text-primary);font-weight:"+(isA?900:600)});
    hover(el("rect",{x:0,y:yy,width:W,height:rowH,fill:"transparent"},svg),`<b>${esc(name)}</b>: ${v} kursi umum`)});
  host.insertAdjacentHTML("beforeend",`<p class="small">Aceh peringkat <b>${ai+1}</b> dari ${D.provinces.length} lokasi (termasuk BPS Pusat).</p>`);
}
function chBench(){
  const host=document.getElementById("ch3"); if(!host) return; host.innerHTML="";
  const W=host.clientWidth||340, H=160, L=10, R=10, lo=280, hi=470;
  const x=v=>L+(v-lo)/(hi-lo)*(W-L-R);
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Sebaran SKD terendah peserta SKB per formasi BPS 2024"},host);
  const bins={};D.bench.mins.forEach(v=>{const b=Math.floor(v/5)*5;bins[b]=(bins[b]||0)+1});
  const base=H-34, rr=W<420?3:4;
  Object.entries(bins).forEach(([b,n])=>{for(let k=0;k<n;k++){el("circle",{cx:x(+b+2.5),cy:base-6-k*(rr*2+1),r:rr,fill:"var(--series-1)"},svg)}
    hover(el("rect",{x:x(+b),y:0,width:Math.max(x(+b+5)-x(+b),6),height:base,fill:"transparent"},svg),`SKD ${b}–${+b+4}: <b>${n}</b> formasi`)});
  el("line",{x1:L,x2:W-R,y1:base,y2:base,stroke:"var(--axis)","stroke-width":1},svg);
  for(let v=300;v<=460;v+=40)txt(svg,x(v),base+16,v,{"text-anchor":"middle"});
  [[D.personal.best_tryout,"Tryout "+D.personal.best_tryout],[D.personal.target_skd,"Target "+D.personal.target_skd]].forEach(([v,lab],i)=>{
    el("line",{x1:x(v),x2:x(v),y1:8,y2:base,stroke:"var(--accent)","stroke-width":i?1:2},svg);
    txt(svg,x(v)+(i?-5:5),16+i*15,lab,{"text-anchor":i?"end":"start",style:"fill:var(--text-primary);font-weight:600"})});
  const above=D.bench.mins.filter(v=>v<=D.personal.best_tryout).length;
  host.insertAdjacentHTML("beforeend",`<p class="small">Skor ${D.personal.best_tryout} ≥ cutoff SKB pada <b>${above}</b> dari ${D.bench.mins.length} formasi BPS 2024 (${Math.round(above/D.bench.mins.length*100)}%).</p>`);
}
function chTime(){
  const host=document.getElementById("chTime"); if(!host) return; host.innerHTML="";
  const S=D.schedule.map(([a,b,l])=>({a,b,l,t0:dayStart(a),t1:dayEnd(b)}));
  const t0=Math.min(...S.map(s=>s.t0))-4*DAY, t1=Math.max(...S.map(s=>s.t1))+4*DAY, now=Date.now();
  const W=host.clientWidth||700, rowH=36, T=22, H=S.length*rowH+T+22, L=4, R=8, x=t=>L+(t-t0)/(t1-t0)*(W-L-R);
  const svg=el("svg",{width:W,height:H,role:"img","aria-label":"Linimasa jadwal seleksi dan posisi hari ini"},host);
  // garis bulan
  const [y0s,m0s]=new Date(t0).toLocaleDateString("en-CA",{timeZone:TZ}).split("-").map(Number);
  for(let k=0;k<24;k++){const tx=Date.UTC(y0s,m0s-1+k,1)-7*3600e3; if(tx>t1) break; if(tx<t0) continue;
    el("line",{x1:x(tx),x2:x(tx),y1:T-6,y2:H-20,stroke:"var(--grid)","stroke-width":1},svg);
    const md=new Date(tx+DAY/2), mo=md.toLocaleDateString("id-ID",{timeZone:TZ,month:"short"});
    txt(svg,x(tx)+4,H-6,mo+(md.getUTCMonth()===0||k===0?" "+String(md.getUTCFullYear()).slice(2):""),{})}
  S.forEach((s,i)=>{const y0=T+i*rowH, st=s.t1<now?"done":s.t0<=now?"now":"next";
    const xa=x(s.t0), w=Math.max(8,x(s.t1)-xa), dates=`${dShort(s.a)}${s.a!==s.b?"–"+dShort(s.b):""}`;
    // nama tahap di atas batang (dijaga tetap di dalam lebar), tanggal di samping batang
    const nm=txt(svg,xa,y0+10,s.l,{class:"lbl",style:st==="now"?"fill:var(--accent);font-weight:900":st==="done"?"":"fill:var(--text-primary)"});
    nm.setAttribute("x",Math.max(0,Math.min(xa,W-R-nm.getComputedTextLength())));
    el("rect",{x:xa,y:y0+15,width:w,height:12,rx:3,fill:st==="done"?"var(--muted)":st==="now"?"var(--accent)":"var(--series-1)"},svg);
    const dt=txt(svg,xa+w+6,y0+25,dates,{}); if(xa+w+6+dt.getComputedTextLength()>W-R){dt.setAttribute("x",xa-6);dt.setAttribute("text-anchor","end")}
    const rel=st==="done"?"selesai":st==="now"?"berlangsung · berakhir "+until(s.t1):"mulai "+until(s.t0);
    hover(el("rect",{x:0,y:y0,width:W,height:rowH,fill:"transparent"},svg),`<b>${esc(s.l)}</b><br>${esc(dShort(s.a))}${s.a!==s.b?" – "+esc(dShort(s.b)):""}<br>${esc(rel)}`)});
  if(now>t0&&now<t1){el("line",{x1:x(now),x2:x(now),y1:T-14,y2:H-20,stroke:"var(--accent)","stroke-width":1.5},svg);
    txt(svg,x(now)+4,T-12,"hari ini · "+new Date(now).toLocaleDateString("id-ID",{timeZone:TZ,day:"numeric",month:"short"}),{style:"fill:var(--accent);font-weight:600"})}
}
function drawCharts(){chFunnel();chBps();chDaily();chRate();chShare();chTight();chQuota();chBench();chTime()}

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
    for(let v=0;v<=ymax;v+=100){el("line",{x1:L,x2:W-Rr,y1:ys(v),y2:ys(v),stroke:v?"var(--grid)":"var(--axis)","stroke-width":1},svg);txt(svg,L-6,ys(v)+4,v,{"text-anchor":"end"})}
    if(tr.length>1) el("path",{d:tr.map((a,i)=>(i?"L":"M")+xs(i)+","+ys(a.skor)).join(""),fill:"none",stroke:"var(--series-2)","stroke-width":2,"stroke-linejoin":"round"},svg);
    tr.forEach((a,i)=>{marker(svg,"ci",xs(i),ys(a.skor),"var(--series-2)");
      txt(svg,xs(i),H-8,a.paket?"P"+a.paket:"A",{"text-anchor":"middle"});
      hover(el("circle",{cx:xs(i),cy:ys(a.skor),r:16,fill:"transparent"},svg),`<b>${a.skor}/${a.skor_maks}</b> · ${a.paket?"Paket "+a.paket:"simulasi acak"} · ${a.benar} benar<br>${new Date(a.finished_at).toLocaleString("id-ID")}`)});
    const la=tr[tr.length-1]; txt(svg,xs(tr.length-1)+8,ys(la.skor)+4,la.skor,{style:"fill:var(--text-primary);font-weight:600"});}
  // akurasi per modul
  const m=document.getElementById("chMod"), rows=K.modules.map(md=>[md.nama,K.akurasi_modul[md.key]]).filter(r=>r[1]&&r[1].n);
  if(!rows.length){m.innerHTML=`<p class="small">Belum ada data.</p>`}
  else{const minPct=Math.min(...rows.map(r=>r[1].pct)), W2=m.clientWidth||460, rowH=28, Lb=Math.min(190,W2*.46), svg=el("svg",{width:W2,height:rows.length*rowH+4,role:"img","aria-label":"Akurasi per modul"},m);
    rows.forEach(([nm,v],i)=>{const y=i*rowH+3, w=(W2-Lb-44)*v.pct/100, weak=v.pct===minPct;
      txt(svg,Lb-8,y+15,nm.replace(" (suplemen)","*"),{"text-anchor":"end",class:"lbl",style:weak?"fill:var(--accent);font-weight:900":""});
      el("rect",{x:Lb,y:y+5,width:W2-Lb-44,height:12,rx:4,fill:"var(--grid)"},svg);
      hbar(svg,Lb,y+5,Math.max(w,2),12,{fill:weak?"var(--accent)":"var(--series-1)"});
      txt(svg,W2-38,y+15,v.pct.toFixed(0)+"%",{style:"fill:var(--text-primary)"});
      hover(el("rect",{x:0,y,width:W2,height:rowH,fill:"transparent"},svg),`<b>${esc(nm)}</b>: ${v.benar}/${v.n} benar (${v.pct}%)`)});
    m.insertAdjacentHTML("beforeend",`<p class="small">* suplemen (di luar modul Anda). Modul merah = prioritas belajar.</p>`);}
  // per paket
  const pk=document.getElementById("chPaket"), PP=K.per_paket||{}, keys=Object.keys(PP);
  if(!keys.length){pk.innerHTML=`<p class="small">Belum ada data paket.</p>`}
  else{const W3=pk.clientWidth||300, rowH=30, Lb=64, Rv=78, svg=el("svg",{width:W3,height:keys.length*rowH+4,role:"img","aria-label":"Skor terbaik per paket tryout"},pk), mx=K.rules.skor_maks;
    keys.forEach((k,i)=>{const p=PP[k], y=i*rowH+3, bw=W3-Lb-Rv;
      txt(svg,Lb-8,y+16,"P"+String(k).padStart(2,"0"),{"text-anchor":"end"});
      el("rect",{x:Lb,y:y+6,width:bw,height:12,rx:4,fill:"var(--grid)"},svg);
      if(p.n) hbar(svg,Lb,y+6,Math.max(2,bw*p.best/mx),12,{fill:"var(--series-1)"});
      txt(svg,W3-Rv+8,y+16,p.n?`${p.best} · ${p.n}×`:"belum",{style:p.n?"fill:var(--text-primary);font-weight:600":""});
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

// ---------- sinkron data: version.json berubah -> muat data.json -> gambar ulang di tempat ----------
window.onNewData=async()=>{
  app.classList.add("stale");
  try{const r=await fetch("data.json?t="+Date.now(),{cache:"no-store"}); if(!r.ok) return null;
    const nd=await r.json(), prevA=X.lastA;
    D={...nd,skb:D.skb}; render();
    const a=X.lastA;
    return a&&(!prevA||a.t!==prevA.t||a.v!==prevA.v)?`Data baru: pelamar BPS ${fmt(a.v)} (${tLabel(a.t)}), grafik diperbarui`:"Data diperbarui otomatis";
  }catch(e){return null}finally{app.classList.remove("stale")}
};
function tick(){document.querySelectorAll("[data-ago]").forEach(e=>e.textContent=ago(e.dataset.ago));
  document.querySelectorAll("[data-until]").forEach(e=>e.textContent=until(e.dataset.until))}
setInterval(tick,30000);

render();
renderReady(API?D.skb:browserReady(D.skb));
let lastW=innerWidth,rz;addEventListener("resize",()=>{clearTimeout(rz);rz=setTimeout(()=>{if(innerWidth!==lastW){lastW=innerWidth;drawCharts();if(lastK)renderReady(lastK)}},150)});
(async()=>{ await showSync(); const s=await apiGet("/api/state"); if(s) renderReady(s); })();
</script></body></html>
"""

if __name__ == "__main__":
    print(build())
