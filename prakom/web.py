"""Komponen bersama semua halaman: design system (Japanese graphic typography), navigasi, footer, sinkronisasi."""

HEAD = r"""<meta name="theme-color" content="#111111">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23111'/%3E%3Ccircle cx='16' cy='16' r='9' fill='%23E60026'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=JetBrains+Mono:wght@400;600&family=Zen+Kaku+Gothic+New:wght@400;500;700;900&display=swap">"""

BASE_CSS = r"""
.viz-root{color-scheme:light;
 --paper:#F3EFE6;--page:#F3EFE6;--surface-1:#FBF9F4;--surface-2:#EAE5DA;--ink:#111111;--on-ink:#F3EFE6;
 --text-primary:#111111;--text-secondary:#5E5A52;--line:#111111;--grid:#DAD4C7;--axis:#9C968A;--border:rgba(17,17,17,.16);
 --accent:#E60026;--accent-soft:rgba(230,0,38,.10);--series-1:#24519E;--series-2:#E60026;--muted:#CAC3B5;
 --good:#1F8A3A;--warning:#F2B705;--critical:#E60026;--ok-text:#176B2C;--bad-text:#C4001F;--sel:#FBE3E6;
 --gridline:rgba(17,17,17,.045);
 --f-display:"Anton","Zen Kaku Gothic New",Impact,"Arial Narrow",sans-serif;
 --f-body:"Zen Kaku Gothic New",system-ui,-apple-system,"Segoe UI",sans-serif;
 --f-mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
 --nav-h:64px}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;
 --paper:#0D0D0D;--page:#0D0D0D;--surface-1:#161616;--surface-2:#202020;--ink:#000;--on-ink:#F1ECE2;
 --text-primary:#F1ECE2;--text-secondary:#A39E94;--line:#F1ECE2;--grid:#2C2C2C;--axis:#4D4D4D;--border:rgba(241,236,226,.14);
 --accent:#FF2E45;--accent-soft:rgba(255,46,69,.14);--series-1:#6E95F2;--series-2:#FF4D5E;--muted:#3D3D3D;
 --ok-text:#5BD27A;--bad-text:#FF7A8A;--sel:#3A0F16;--gridline:rgba(241,236,226,.035)}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}body{margin:0}
.viz-root{background-color:var(--paper);
 background-image:linear-gradient(var(--gridline) 1px,transparent 1px),linear-gradient(90deg,var(--gridline) 1px,transparent 1px);
 background-size:40px 40px;color:var(--text-primary);font:15px/1.65 var(--f-body);min-height:100vh;
 display:flex;flex-direction:column;-webkit-font-smoothing:antialiased}
.wrap{width:100%;max-width:1180px;margin:0 auto;padding:0 clamp(16px,4vw,36px) 72px;flex:1}
::selection{background:var(--accent);color:#fff}
a{color:inherit;text-decoration-color:var(--accent);text-underline-offset:3px;text-decoration-thickness:1.5px}
a:hover{color:var(--accent)}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px}

/* ---------- typografi ---------- */
h1{font:400 clamp(40px,8vw,92px)/.9 var(--f-display);text-transform:uppercase;letter-spacing:.005em;margin:0 0 16px}
h1 .red,h2 .red,.red{color:var(--accent)}
h2{font:400 clamp(24px,3.6vw,36px)/1 var(--f-display);text-transform:uppercase;letter-spacing:.01em;margin:56px 0 10px}
h3{font-weight:900;font-size:17px;margin:20px 0 8px;letter-spacing:-.005em}
.sec{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;border-top:3px solid var(--line);padding-top:14px}
.sec .no{font:600 13px/1 var(--f-mono);color:var(--accent);letter-spacing:.06em;align-self:flex-start;padding-top:4px}
.sec .jp{margin-left:auto;font:700 14px/1 var(--f-body);color:var(--text-secondary);letter-spacing:.2em}
.eyebrow{font:600 11.5px/1.4 var(--f-mono);text-transform:uppercase;letter-spacing:.14em;color:var(--text-secondary);
 margin:0 0 14px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.eyebrow::before{content:"";width:10px;height:10px;border-radius:50%;background:var(--accent);flex:none}
.sub,.lede{color:var(--text-secondary);margin:0 0 16px;max-width:72ch}
.lede{font-size:clamp(15px,1.6vw,17px);font-weight:500;color:var(--text-primary)}
.small{font-size:12.5px;color:var(--text-secondary);line-height:1.55}
.mono{font-family:var(--f-mono)}
code{font:12.5px var(--f-mono);background:var(--surface-2);padding:1px 6px}

/* ---------- hero ---------- */
.hero{position:relative;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:24px 40px;padding:44px 0 28px;align-items:end}
.hero-side{display:flex;align-items:flex-start;gap:18px}
.tategaki{writing-mode:vertical-rl;font:900 clamp(26px,3.4vw,40px)/1 var(--f-body);letter-spacing:.18em;color:var(--text-primary);
 border-left:3px solid var(--accent);padding-left:10px;user-select:none}
.sun{width:clamp(130px,17vw,200px);aspect-ratio:1;border-radius:50%;background:var(--accent);color:#fff;display:flex;flex-direction:column;
 align-items:center;justify-content:center;text-align:center;box-shadow:10px 10px 0 var(--line);flex:none}
.sun-n{font:400 clamp(56px,8vw,92px)/.9 var(--f-display)}
.sun-l{font:600 10.5px/1.3 var(--f-mono);text-transform:uppercase;letter-spacing:.12em;margin-top:4px}
.kpis{grid-column:1/-1;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border:2px solid var(--line);background:var(--surface-1);margin:8px 0 0}
.kpis>div{padding:14px 16px;border-right:1px solid var(--border);min-width:0}
.kpis>div:last-child{border-right:0}
.kpis dt{font:600 10.5px/1.3 var(--f-mono);text-transform:uppercase;letter-spacing:.1em;color:var(--text-secondary)}
.kpis dd{margin:6px 0 0;font:400 clamp(26px,3.4vw,38px)/1 var(--f-display);overflow-wrap:anywhere}
.kpis dd small{font:500 12px/1.3 var(--f-body);color:var(--text-secondary);display:block;margin-top:6px;letter-spacing:0}
@media(max-width:760px){
 .hero{grid-template-columns:1fr;padding-top:28px}
 .hero-side{order:-1;justify-content:space-between;align-items:center}
 .tategaki{writing-mode:horizontal-tb;border-left:0;border-top:3px solid var(--accent);padding:8px 0 0;font-size:22px}
 .kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
 .kpis>div:nth-child(2){border-right:0}.kpis>div:nth-child(-n+2){border-bottom:1px solid var(--border)}}

/* ---------- komponen ---------- */
.card{position:relative;background:var(--surface-1);border:1px solid var(--border);padding:18px;min-width:0}
.card.pop{border:2px solid var(--line);box-shadow:7px 7px 0 var(--accent)}
.card>b:first-child,.card>h3:first-child{display:block;font-weight:900;font-size:16px;margin:0 0 4px}
.badge{display:inline-flex;align-items:center;gap:5px;font:600 10.5px/1.5 var(--f-mono);text-transform:uppercase;letter-spacing:.08em;
 padding:2px 7px;border:1px solid currentColor;color:var(--text-secondary);white-space:nowrap}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;font:700 14px/1.2 var(--f-body);min-height:44px;padding:10px 18px;
 border:2px solid var(--line);border-radius:0;background:transparent;color:var(--text-primary);cursor:pointer;text-decoration:none;
 transition:transform .12s ease,box-shadow .12s ease,background .12s ease,color .12s ease}
.btn:hover{background:var(--line);color:var(--paper)}
.btn.primary{background:var(--accent);border-color:var(--accent);color:#fff}
.btn.primary:hover{transform:translate(-2px,-2px);box-shadow:4px 4px 0 var(--line);color:#fff}
.btn:disabled{opacity:.4;cursor:not-allowed;transform:none;box-shadow:none;background:transparent;color:var(--text-primary)}
.callout{position:relative;border:2px solid var(--line);background:var(--surface-1);padding:16px 18px 16px 62px;margin:8px 0}
.callout::before{content:"注";position:absolute;left:0;top:0;bottom:0;width:46px;background:var(--accent);color:#fff;
 font:900 20px/1 var(--f-body);display:flex;align-items:center;justify-content:center}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;max-width:100%}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--grid);vertical-align:top}
th{font:600 10.5px/1.4 var(--f-mono);text-transform:uppercase;letter-spacing:.08em;color:var(--text-secondary);border-bottom:2px solid var(--line);white-space:nowrap}
td.n,th.n{text-align:right;font-family:var(--f-mono);font-variant-numeric:tabular-nums;white-space:nowrap}
tr:last-child td{border-bottom:0}
details summary{cursor:pointer;font:600 12px var(--f-mono);text-transform:uppercase;letter-spacing:.08em;color:var(--text-secondary);margin-top:12px;list-style:none}
details summary::before{content:"＋ "}details[open] summary::before{content:"－ "}
details summary::-webkit-details-marker{display:none}
select,input[type=number],input[type=date]{font:500 15px var(--f-body);min-height:44px;padding:8px 10px;border:2px solid var(--line);border-radius:0;
 background:var(--surface-1);color:var(--text-primary)}
input[type=checkbox]{accent-color:var(--accent);width:18px;height:18px;flex:none}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""

NAV_CSS = r"""
.topnav{position:sticky;top:0;z-index:30;background:var(--ink);color:var(--on-ink);border-bottom:3px solid var(--accent)}
.topnav .in{max-width:1180px;margin:0 auto;padding:0 clamp(12px,4vw,36px);display:flex;align-items:stretch;gap:6px;min-height:var(--nav-h)}
.topnav .brand{display:flex;align-items:center;gap:12px;text-decoration:none;color:inherit;margin-right:auto;padding:8px 0}
.topnav .mark{width:38px;height:38px;background:var(--accent);color:#fff;display:flex;align-items:center;justify-content:center;font:900 20px/1 var(--f-body);flex:none}
.topnav .bt{display:flex;flex-direction:column;line-height:1}
.topnav .bt b{font:400 22px/1 var(--f-display);letter-spacing:.04em}
.topnav .bt span{font:600 9.5px/1.4 var(--f-mono);letter-spacing:.14em;text-transform:uppercase;opacity:.7;margin-top:3px}
.topnav .tabs{display:flex;align-items:stretch}
.topnav .tab{display:flex;align-items:center;gap:8px;padding:0 16px;text-decoration:none;color:inherit;font-weight:700;font-size:14px;
 border-left:1px solid rgba(255,255,255,.12);transition:background .12s ease}
.topnav .tab:hover{background:rgba(255,255,255,.08);color:#fff}
.topnav .tab .n{font:600 10.5px var(--f-mono);opacity:.6}
.topnav .tab .j{font-size:11px;opacity:.55;font-weight:500}
.topnav .tab.on{background:var(--accent);color:#fff}.topnav .tab.on .n,.topnav .tab.on .j{opacity:.9}
.syncbar{max-width:1180px;margin:0 auto;padding:6px clamp(16px,4vw,36px) 0;font:600 10.5px/1.5 var(--f-mono);letter-spacing:.06em;
 text-transform:uppercase;color:var(--text-secondary);text-align:right}
.syncbar:empty{display:none}
.ticker{overflow:hidden;background:var(--accent);color:#fff;white-space:nowrap;font:400 13px/1 var(--f-display);letter-spacing:.14em;padding:7px 0}
.ticker>div{display:inline-block;animation:tick 48s linear infinite;padding-left:0}
.ticker span{padding:0 18px}
@keyframes tick{to{transform:translateX(-50%)}}
@media(max-width:760px){
 .topnav .in{flex-wrap:wrap;padding:0;gap:0}
 .topnav .brand{padding:10px 16px;width:100%}
 .topnav .tabs{width:100%;border-top:1px solid rgba(255,255,255,.12)}
 .topnav .tab{flex:1;justify-content:center;flex-direction:column;gap:2px;padding:9px 4px;font-size:13px;border-left:0;border-right:1px solid rgba(255,255,255,.12)}
 .topnav .tab:last-child{border-right:0}.topnav .tab .j{display:none}
 .syncbar{text-align:left}}
.foot{border-top:3px solid var(--line);background:var(--surface-1)}
.foot .in{max-width:1180px;margin:0 auto;padding:22px clamp(16px,4vw,36px) 28px;display:flex;gap:10px 28px;flex-wrap:wrap;align-items:baseline;
 font:600 11px/1.6 var(--f-mono);text-transform:uppercase;letter-spacing:.08em;color:var(--text-secondary)}
.foot b{font:400 20px/1 var(--f-display);color:var(--text-primary);letter-spacing:.04em}
.foot .jp{margin-left:auto;font:900 16px var(--f-body);letter-spacing:.3em;color:var(--accent)}
"""

TICKER = ["PRANATA KOMPUTER AHLI PERTAMA", "統計", "BPS PROVINSI ACEH", "公務員試験", "CPNS 2026",
          "SKD → SKB", "学習", "11 UMUM · 1 DISABILITAS", "模試"]


def nav(active):
    items = [("dashboard.html", "dashboard", "01", "Dashboard", "分析"),
             ("belajar.html", "belajar", "02", "Belajar", "学習"),
             ("tryout.html", "tryout", "03", "Tryout", "模試")]
    links = "".join('<a href="%s" class="tab %s"%s><span class="n">%s</span>%s<span class="j" aria-hidden="true">%s</span></a>'
                    % (h, "on" if k == active else "", ' aria-current="page"' if k == active else "", n, t, j)
                    for h, k, n, t, j in items)
    tick = "".join("<span>%s</span><span>✦</span>" % t for t in TICKER) * 2
    return ('<nav class="topnav" aria-label="Navigasi utama"><div class="in"><a class="brand" href="dashboard.html">'
            '<span class="mark" aria-hidden="true">統</span><span class="bt"><b>PRAKOM ACEH</b><span>BPS · CPNS 2026</span></span></a>'
            '<div class="tabs">%s</div></div></nav><div class="ticker" aria-hidden="true"><div>%s</div></div>'
            '<div class="syncbar" id="syncState" role="status"></div>' % (links, tick))


FOOT = ('<footer class="foot"><div class="in"><b>PRAKOM ACEH</b><span>Riset & belajar pribadi untuk CPNS 2026</span>'
        '<span>Bukan situs resmi BPS / BKN</span><span class="jp" aria-hidden="true">非公式</span></div></footer>')


# Status sinkronisasi: halaman yang dibuka via `run.py serve` menyimpan ke SQLite;
# bila dibuka langsung dari file, data disimpan di browser dan dikirim saat server aktif.
SYNC_JS = r"""
const API = location.protocol.startsWith("http") && ["localhost","127.0.0.1"].includes(location.hostname);
// Pembaruan data otomatis: version.json berubah setiap kali data SSCASN/observasi berubah dan situs dibangun ulang.
let DATA_VERSION="__DATA_VERSION__";
// Halaman yang mendefinisikan window.onNewData (dashboard) memuat data.json & menggambar ulang di tempat;
// halaman lain menampilkan tautan muat ulang.
async function checkData(){
  if(!location.protocol.startsWith("http")) return "static";
  try{const r=await fetch("version.json?t="+Date.now(),{cache:"no-store"}); if(!r.ok) return "error";
    const v=await r.json(); if(!v.data||v.data===DATA_VERSION) return "same";
    const el=document.getElementById("syncState");
    if(typeof window.onNewData==="function"){ const msg=await window.onNewData(v);
      if(msg){ DATA_VERSION=v.data; if(el) el.textContent="● "+msg+" · "+new Date().toLocaleTimeString("id-ID",{hour:"2-digit",minute:"2-digit"}); return "updated" } }
    if(el) el.innerHTML='<a href="" onclick="location.reload();return false">● Data SSCASN baru tersedia · klik untuk memuat ulang</a>';
    return "new";
  }catch(e){return "error"}
}
function watchVersion(){
  if(!location.protocol.startsWith("http")) return;
  setInterval(checkData,5*60*1000); document.addEventListener("visibilitychange",()=>{if(!document.hidden) checkData()});
}
watchVersion();
async function apiGet(p){ if(!API) return null; try{const r=await fetch(p,{cache:"no-store"}); return r.ok? r.json():null}catch(e){return null} }
async function apiPost(p,body){ if(!API) return false; try{const r=await fetch(p,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}); return r.ok}catch(e){return false} }
async function flushPending(){
  const q=JSON.parse(localStorage.getItem("skb_pending")||"[]"); if(!q.length||!API) return 0;
  const left=[]; for(const it of q){ if(!(await apiPost(it.path,it.body))) left.push(it) }
  localStorage.setItem("skb_pending",JSON.stringify(left)); return q.length-left.length;
}
function queuePost(path,body){ if(!API) return; const q=JSON.parse(localStorage.getItem("skb_pending")||"[]"); q.push({path,body}); localStorage.setItem("skb_pending",JSON.stringify(q)); }
async function showSync(){
  const el=document.getElementById("syncState"); if(!el) return;
  if(!API){ el.textContent="● Mode statis · hasil tersimpan di browser ini"; return }
  const n=await flushPending(); const s=await apiGet("/api/state");
  el.textContent = s? ("● Tersinkron ke database"+(n?` (${n} data tertunda terkirim)`:"")) : "Server tidak merespons";
}
"""


def data_version():
    """Sidik data yang tampil di situs: arsip SSCASN terbaru, peristiwa status, dan observasi manual."""
    import glob
    import hashlib
    import json
    from .config import DATA, RAW
    h = hashlib.sha1()
    for pat in ("spf_bps_*.json", "tahapan_bps_*.json"):
        files = sorted(glob.glob(str(RAW / "sscasn" / pat)))
        h.update((files[-1].rsplit("/", 1)[-1] if files else "-").encode())
    st = RAW / "sscasn" / "status.json"
    if st.exists():
        s = json.loads(st.read_text(encoding="utf-8"))
        h.update(json.dumps([s.get("events"), s.get("ok"), s.get("last_change"), s.get("last_check"),
                              s.get("quota_total")]).encode())
    seed = DATA / "seed_observations.csv"
    if seed.exists():
        h.update(seed.read_bytes())
    return h.hexdigest()[:12]


def write_version():
    import json
    from datetime import datetime, timezone
    from .config import OUT
    OUT.mkdir(exist_ok=True)
    (OUT / "version.json").write_text(json.dumps({"data": data_version(), "built_at": datetime.now(timezone.utc)
                                                  .replace(microsecond=0).isoformat().replace("+00:00", "Z")}))


def page(template, active, extra_css=""):
    """Isi placeholder bersama: <!--__HEAD__-->, /*__CSS__*/, <!--__NAV__-->, <!--__FOOT__-->, /*__SYNC__*/."""
    return (template.replace("<!--__HEAD__-->", HEAD, 1)
            .replace("/*__CSS__*/", BASE_CSS + NAV_CSS + extra_css, 1)
            .replace("<!--__NAV__-->", nav(active), 1)
            .replace("<!--__FOOT__-->", FOOT, 1)
            .replace("/*__SYNC__*/", SYNC_JS.replace("__DATA_VERSION__", data_version(), 1), 1))
