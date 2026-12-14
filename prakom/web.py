"""Komponen bersama untuk semua halaman (token warna sama dengan dashboard, navigasi)."""

NAV_CSS = r"""
.topnav{display:flex;gap:4px;align-items:center;max-width:1080px;margin:0 auto 18px;flex-wrap:wrap}
.topnav a{padding:6px 12px;border-radius:99px;text-decoration:none;color:var(--text-secondary);font-size:13.5px;font-weight:600;border:1px solid transparent}
.topnav a:hover{color:var(--text-primary);border-color:var(--border)}
.topnav a.on{color:var(--text-primary);background:var(--surface-1);border-color:var(--border)}
.topnav .brand{font-weight:700;color:var(--text-primary);margin-right:10px;font-size:14px}
.topnav .sync{margin-left:auto;font-size:12px;color:var(--text-secondary)}
"""

BASE_CSS = r"""
.viz-root{color-scheme:light;--page:#f9f9f9;--surface-1:#fff;--surface-2:#f3f3f3;--text-primary:#191919;--text-secondary:#666;
 --grid:#e7e7e7;--axis:#c2c2c2;--border:rgba(11,11,11,.10);--series-1:#257de0;--series-2:#f47230;--muted:#c2c2c2;
 --good:#0aac23;--warning:#fbb315;--critical:#dc3c3d;--ok-text:#006c10;--bad-text:#b42318;--sel:#e8f1fc}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--page:#0b0b0b;
 --surface-1:#191919;--surface-2:#222;--text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#303030;--axis:#474747;
 --border:rgba(255,255,255,.10);--series-1:#338ced;--series-2:#e76624;--muted:#474747;--ok-text:#53c556;--bad-text:#ff8a80;--sel:#10294a}}
*{box-sizing:border-box}body{margin:0}
.viz-root{background:var(--page);color:var(--text-primary);font:14px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif;min-height:100vh;padding:20px 20px 60px}
.wrap{max-width:1080px;margin:0 auto}
h1{font-size:22px;margin:0 0 4px;font-weight:650;letter-spacing:-.01em}
h2{font-size:16px;margin:28px 0 6px;font-weight:650}
h3{font-size:14.5px;margin:20px 0 6px;font-weight:650}
.sub{color:var(--text-secondary);margin:0 0 14px}
.card{background:var(--surface-1);border:1px solid var(--border);border-radius:10px;padding:16px}
.small{font-size:12.5px;color:var(--text-secondary)}
.badge{display:inline-flex;align-items:center;gap:4px;font-size:11px;font-weight:600;padding:1px 8px;border-radius:99px;border:1px solid var(--border);color:var(--text-secondary);white-space:nowrap}
.btn{display:inline-flex;align-items:center;gap:6px;font:inherit;font-weight:600;font-size:13.5px;padding:8px 14px;border-radius:8px;border:1px solid var(--border);background:var(--surface-1);color:var(--text-primary);cursor:pointer;text-decoration:none}
.btn:hover{border-color:var(--axis)}
.btn.primary{background:var(--series-1);border-color:var(--series-1);color:#fff}
.btn:disabled{opacity:.5;cursor:not-allowed}
table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--grid);vertical-align:top}
th{color:var(--text-secondary);font-weight:600}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
a{color:inherit;text-decoration-color:var(--axis)}
code{font-size:12.5px;background:var(--surface-2);padding:1px 5px;border-radius:4px}
"""


def nav(active):
    items = [("dashboard.html", "dashboard", "Dashboard formasi"),
             ("belajar.html", "belajar", "Belajar SKB"),
             ("tryout.html", "tryout", "Tryout SKB")]
    links = "".join('<a href="%s" class="%s">%s</a>' % (h, "on" if k == active else "", t) for h, k, t in items)
    return ('<nav class="topnav"><span class="brand">Prakom BPS Aceh · CPNS 2026</span>%s'
            '<span class="sync" id="syncState"></span></nav>' % links)


# Status sinkronisasi: halaman yang dibuka via `run.py serve` menyimpan ke SQLite;
# bila dibuka langsung dari file, data disimpan di browser dan dikirim saat server aktif.
SYNC_JS = r"""
const API = location.protocol.startsWith("http") && ["localhost","127.0.0.1"].includes(location.hostname);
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
  if(!API){ el.textContent="Mode statis: hasil tersimpan di browser ini"; return }
  const n=await flushPending(); const s=await apiGet("/api/state");
  el.textContent = s? ("● Tersinkron ke database"+(n?` (${n} data tertunda terkirim)`:"")) : "Server tidak merespons";
}
"""
